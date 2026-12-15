"""Train-only current-MiniLM hard-negative mining. No review text in output."""
import hashlib
import json
import os
import sys
import time
from pathlib import Path
import argparse
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
REVISION = '233902d25c440f23af6f7d6e94d2946bac0bee0a'
MODEL = 'cross-encoder/ms-marco-MiniLM-L6-v2'
N1_SHA = '692510b89974cb974be2f5f629a8f38ec32d0a56e9d16ee112970403572392b3'
FUSION_SHA = '802012a2ad53dd11756312a4d761c442835c347dadfcc28d3d5b9e39f51e5baa'


def sha256(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(4*1024**2), b''):
            h.update(b)
    return h.hexdigest()


def save_npz(p, **kwargs):
    p = Path(p)
    assert not p.exists(), p
    tmp = p.with_name(p.name + '.tmp')
    with tmp.open('xb') as f:
        np.savez_compressed(f, **kwargs)
    os.replace(tmp, p)


def select_pools(cand, scores, fusion, diverse, rng):
    # Reserve at least four of the original ten E31 negatives.
    # First ten entries are the E31 pool, next ten fusion, last eight other.
    from src.rerank_utils import zscore_rows
    hard_score = zscore_rows(scores) + zscore_rows(fusion)
    n = len(cand)
    hard = np.empty((n, 8), dtype=np.int32)
    e31 = np.empty((n, 4), dtype=np.int32)
    other = np.empty((n, 3), dtype=np.int32)
    for i, order in enumerate(np.argsort(-hard_score, axis=1, kind='stable')):
        sel = []
        e_count = 0
        for j in order:
            if j < 10 and e_count == 6:
                continue
            sel.append(int(cand[i, j]))
            e_count += int(j < 10)
            if len(sel) == 8:
                break
        assert len(sel) == 8
        e = [int(x) for x in cand[i, :10] if x not in sel][:4]
        assert len(e) == 4
        used = set(sel + e)
        d = [int(x) for x in diverse[i] if x >= 0 and x not in used]
        assert len(d) >= 3
        o = rng.choice(d, 3, replace=False)
        assert len(set(sel + e + o.tolist())) == 15
        hard[i], e31[i], other[i] = sel, e, o
    return hard, e31, other


def main():
    import torch
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    from scripts.evaluate_validation import load_protocol
    from src.config import DATA_DIR, set_seed
    from src.crossencoder import make_ce, score_candidates_per_review
    from src.data import load_all
    from src.dense import doc_texts, norm_space
    from src.evaluate import load_run

    ap = argparse.ArgumentParser()
    ap.add_argument('--ckpt-dir', required=True)
    ap.add_argument('--bs', type=int, default=128)
    ap.add_argument('--amp', choices=['bf16','fp16'], default='bf16')
    a = ap.parse_args()
    assert torch.cuda.is_available()
    if a.amp == 'bf16':
        assert torch.cuda.is_bf16_supported()
    set_seed(42)
    inputs = json.loads((ROOT/'configs/fhl_inputs_v1.json').read_text())
    for name, meta in json.loads((ROOT/'configs/drr_data_fingerprints_v1.json').read_text()).items():
        p = DATA_DIR/name
        assert p.stat().st_size == meta['size_bytes'] and sha256(p) == meta['sha256'], name
    protocol, meta = load_protocol()
    train_ids = set(protocol.loc[protocol['subset']=='train','query_id'])
    n1_path = ROOT/'data/cache/hardneg/n1_e16_e31.npz'
    f_path = ROOT/'experiments/E16_fusion/run_train.npz'
    ckpt = Path(a.ckpt_dir)/'R1_ft_minilm/best.pt'
    assert sha256(n1_path) == N1_SHA
    assert sha256(f_path) == FUSION_SHA
    assert sha256(ckpt) == inputs['r1_checkpoint_sha256']
    for rel, digest in inputs['reference_files'].items():
        assert sha256(ROOT/rel) == digest, rel
    out = ROOT/'data/cache/hardneg/n1_fhl_v1.npz'
    exp = ROOT/'experiments/FHL_mining_v1'
    assert not out.exists() and not (exp/'summary.json').exists()
    exp.mkdir(parents=True, exist_ok=True)
    parts = exp/'parts'
    parts.mkdir(exist_ok=True)
    run_meta = {'seed':42,'model':MODEL,'revision':REVISION,'amp':a.amp,'batch_size':a.bs,
                'checkpoint_sha256':sha256(ckpt),'n1_sha256':N1_SHA,'fusion_sha256':FUSION_SHA,
                'split_sha256':meta['split_sha256'],'mining_candidates':28,'mining_reviews':3,
                'chunk_queries':512,'torch':str(torch.__version__),'miner_sha256':sha256(Path(__file__))}
    meta_file = exp/'mining_config.json'
    if meta_file.exists():
        assert json.loads(meta_file.read_text()) == run_meta
    else:
        with meta_file.open('x') as f: json.dump(run_meta,f,indent=2)
    catalog, train, _, _ = load_all()
    by = {str(t['query_id']):t for t in train if str(t['query_id']) in train_ids}
    id2row = {c['item_id']:i for i,c in enumerate(catalog)}
    F = load_run('E16_fusion','train')
    qids = F['qids'].astype(str)
    assert len(qids)==len(set(qids))==18005 and set(qids)==train_ids==set(by)
    assert F['top_idx'].shape==F['top_scores'].shape==(18005,200)
    assert np.isfinite(F['top_scores']).all()
    with np.load(n1_path,allow_pickle=False) as z:
        nq=z['qids'].astype(str)
        assert len(nq)==len(set(nq))==18005 and set(nq)==train_ids
        m={q:i for i,q in enumerate(nq)}
        idx=np.array([m[q] for q in qids])
        ce, fu, ot = [z[k][idx].copy() for k in ('ce_pool','fus_pool','other_pool')]
    assert ce.shape==fu.shape==(18005,10) and ot.shape==(18005,150)
    rng=np.random.default_rng(42)
    candidates=np.empty((18005,28),np.int32)
    fusion=np.empty((18005,28),np.float32)
    reviews=[]
    for i,q in enumerate(qids):
        g=id2row[by[q]['item_id']]
        pool=np.concatenate([ce[i],fu[i],ot[i]])
        valid=pool[pool>=0]
        assert len(valid)==len(set(valid.tolist())) and g not in valid
        assert valid.max()<len(catalog)
        assert (ce[i]>=0).all() and (fu[i]>=0).all()
        other=ot[i][ot[i]>=0]
        assert len(other)>=8
        candidates[i]=np.concatenate([ce[i],fu[i],rng.choice(other,8,replace=False)])
        positions={int(x):j for j,x in enumerate(F['top_idx'][i])}
        assert len(positions)==200 and all(int(x) in positions for x in valid)
        fusion[i]=F['top_scores'][i,[positions[int(x)] for x in candidates[i]]]
        r=by[q]['reviews']
        assert len(r)==5
        reviews.append([norm_space(r[j]['text']) for j in rng.choice(5,3,replace=False)])
    D=doc_texts(catalog)
    model_path=snapshot_download(repo_id=MODEL,revision=REVISION,allow_patterns=['*.json','*.txt','*.model','model.safetensors','pytorch_model.bin'])
    assert Path(model_path).name==REVISION
    tok=AutoTokenizer.from_pretrained(model_path)
    model=make_ce('seqcls',model_path)
    model.load_state_dict(torch.load(ckpt,map_location='cpu',weights_only=True),strict=True)
    model=model.to('cuda').eval()
    amp=torch.bfloat16 if a.amp=='bf16' else torch.float16
    print('FHL mining: train-only, 18005 queries, strict load PASSED',flush=True)
    scores=np.empty((len(qids),28),np.float32)
    t0=time.perf_counter()
    for lo in range(0,len(qids),512):
        hi=min(lo+512,len(qids))
        p=parts/f'{lo:06d}_{hi:06d}.npz'
        if p.exists():
            with np.load(p,allow_pickle=False) as z:
                assert np.array_equal(z['qids'],qids[lo:hi])
                assert np.array_equal(z['candidates'],candidates[lo:hi])
                sc=z['mean'].copy()
        else:
            per=score_candidates_per_review(model,tok,reviews[lo:hi],candidates[lo:hi],D,28,320,120,a.bs,'cuda',amp,log_every=0)
            sc=per.mean(axis=2)
            assert np.isfinite(sc).all()
            save_npz(p,qids=qids[lo:hi],candidates=candidates[lo:hi],mean=sc)
        assert sc.shape==(hi-lo,28) and np.isfinite(sc).all()
        scores[lo:hi]=sc
        print(f'Mining {hi}/{len(qids)} | elapsed {time.perf_counter()-t0:.1f}s',flush=True)
    hard, e31, other=select_pools(candidates,scores,fusion,ot,np.random.default_rng(42))
    for i,q in enumerate(qids):
        g=id2row[by[q]['item_id']]
        sel=np.concatenate([hard[i],e31[i],other[i]])
        assert len(set(sel.tolist()))==15 and g not in sel
        assert set(sel.tolist()).issubset(set(np.concatenate([ce[i],fu[i],ot[i]]).tolist()))
    # Existing N1Sampler uses these keys; source semantics for this cache are below.
    save_npz(out,qids=qids,ce_pool=hard,fus_pool=e31,other_pool=other)
    summary={**run_meta,'queries':len(qids),'pool_sha256':sha256(out),'pool_sizes':[8,4,3],
             'pool_meaning':['current_minilm_plus_fusion','reserved_original_e31','diverse_original_other'],
             'pairs':len(qids)*28*3,'seconds_this_invocation':time.perf_counter()-t0,
             'audit_evaluated':False,'test_evaluated':False}
    with (exp/'summary.json').open('x') as f: json.dump(summary,f,indent=2)
    print('===== FHL MINING COMPLETE =====',flush=True)
    print(json.dumps(summary,indent=2),flush=True)

if __name__=='__main__':
    main()
