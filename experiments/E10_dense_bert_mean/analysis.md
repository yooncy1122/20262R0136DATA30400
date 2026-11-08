# E10_dense_bert_mean 사후 분석 (holdout)

## 지표

- R@1: 0.0015
- R@10: 0.0175
- R@50: 0.0516
- R@100: 0.0867
- R@200: 0.1273
- MRR: 0.0079
- rank_p50: 4053.0
- rank_p90: 30845.2
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 35 | 1.8% |
| near miss (11~50위) | 68 | 3.4% |
| mid miss (51~200위) | 151 | 7.6% |
| far miss (200위 밖) | 1741 | 87.3% |

## Paired 비교 (기준: E06_k1_b_ext)

win 5 / loss 1010 / net -1005

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.022 | 134 |
| Bedding | 0.0 | 28 |
| Dinnerware & Serveware | 0.0 | 2 |
| Event & Party Supplies | 0.0 | 6 |
| Furniture | 0.009 | 215 |
| Heating, Cooling & Air Quality | 0.033 | 30 |
| Home Décor Products | 0.013 | 298 |
| Kids' Home Store | 0.0 | 2 |
| Kitchen & Dining | 0.02 | 1164 |
| Pinzon by Amazon | 0.0 | 4 |
| Small Appliance Parts & Accessories | 0.0 | 8 |
| Storage & Organization | 0.041 | 49 |
| Vacuums & Floor Care | 0.0 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.014 | 500 |
| Q2 | 0.022 | 500 |
| Q3 | 0.016 | 496 |
| Q4 김 | 0.018 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.018 | 1634 |
| True | 0.017 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.019 | 1506 |
| True | 0.014 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.018 | 1916 |
| True | 0.013 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.019 | 1175 |
| True | 0.016 | 820 |

## Confuser

- n_fail: 1960
- top1 같은 store 비율: 0.0
- top1-정답 title 유사도 평균(Jaccard): 0.038
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.275
- 실패 query의 리뷰-정답 overlap 평균: 0.141
- 성공 query의 리뷰-정답 overlap 평균: 0.18

## 자동 태그 (실패 query)

- 변형 상품: 0
- 경쟁 상품 우세: 184
- 메타데이터 부족: 121
- lexical 신호 약함: 275
- 단서 희석: 435
- 기타: 945

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR03273 | 4 | - | Brewer’s Best 7.9 Gallon Fermenting Bucket, White | ez can crusher multi postion can recycler smasher 12 oz only |
| 성공 | TR15646 | 5 | - | JIMEI Calibrated Coffee Tamper,53mm Flat Base | ez can crusher multi postion can recycler smasher 12 oz only |
| near miss | TR07948 | 47 | 기타 | Deconovo Table Cloth Pad 1.5mm Thick 42 x 78 Inches Plastic Table Cover Protector Waterproof Vinyl Clear Recta | ez can crusher multi postion can recycler smasher 12 oz only |
| near miss | TR19965 | 43 | 단서 희석 | Matte Gold Silverware Set, Bysta 20-piece Stainless Steel Flatware Set Cutlery Set Service For 4, Satin Finish | PALM TREE Paper Towel Holder / StandNEW! |
| far miss | TR14052 | 19340 | 기타 | Yihui Arts Metal Wall Art - Silver Sea Waves 3D Sculpture, 5 Piece Hand Crafted Aluminum Coastal Artwork for L | PALM TREE Paper Towel Holder / StandNEW! |
| far miss | TR02043 | 8224 | 기타 | BestOffice Office Racing Desk PU Leather Rolling Task Adjustable Computer Lumbar Support Headrest Armrest Swiv | ez can crusher multi postion can recycler smasher 12 oz only |
| 새로 맞힘 | TR12937 | 2 | - | Jane - Semi-Sheer Window Scarf (54 x 216) - Elegant Home Decor Window Treatments - Add to Window Curtains for  | Flower Shower Curtains for Bathroom, Classy Fabric Floral Shower Curtain, with 12 Hooks 72"x72" (Pink & White) |
| 새로 맞힘 | TR15646 | 5 | - | JIMEI Calibrated Coffee Tamper,53mm Flat Base | ez can crusher multi postion can recycler smasher 12 oz only |
| 새로 틀림 | TR14733 | 4245 | 기타 | VEVOR Commercial Chopper w/ 4 Replacement Blades Commercial Vegetable Chopper Stainless Steel French Fry Cutte | Cafelat Tubbi Knock Box - Small - Black |
| 새로 틀림 | TR15218 | 145 | 기타 | Ironwood Gourmet Carolina Chopping Board, Acacia Wood Brown 18-Inches | Neoflam Electric Mandoline Vegetable Slicer |