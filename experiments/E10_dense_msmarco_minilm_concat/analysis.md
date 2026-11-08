# E10_dense_msmarco_minilm_concat 사후 분석 (holdout)

## 지표

- R@1: 0.0967
- R@10: 0.2787
- R@50: 0.4917
- R@100: 0.595
- R@200: 0.6867
- MRR: 0.1586
- rank_p50: 54.0
- rank_p90: 2409.200000000003
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 556 | 27.9% |
| near miss (11~50위) | 425 | 21.3% |
| mid miss (51~200위) | 389 | 19.5% |
| far miss (200위 밖) | 625 | 31.3% |

## Paired 비교 (기준: E06_k1_b_ext)

win 103 / loss 587 / net -484

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.224 | 134 |
| Bedding | 0.214 | 28 |
| Dinnerware & Serveware | 0.0 | 2 |
| Event & Party Supplies | 0.5 | 6 |
| Furniture | 0.116 | 215 |
| Heating, Cooling & Air Quality | 0.4 | 30 |
| Home Décor Products | 0.309 | 298 |
| Kids' Home Store | 0.0 | 2 |
| Kitchen & Dining | 0.301 | 1164 |
| Pinzon by Amazon | 0.0 | 4 |
| Small Appliance Parts & Accessories | 0.5 | 8 |
| Storage & Organization | 0.184 | 49 |
| Vacuums & Floor Care | 0.455 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.252 | 500 |
| Q2 | 0.304 | 500 |
| Q3 | 0.292 | 496 |
| Q4 김 | 0.267 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.247 | 1634 |
| True | 0.424 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.284 | 1506 |
| True | 0.262 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.279 | 1916 |
| True | 0.266 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.273 | 1175 |
| True | 0.287 | 820 |

## Confuser

- n_fail: 1439
- top1 같은 store 비율: 0.021
- top1-정답 title 유사도 평균(Jaccard): 0.128
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.491
- 실패 query의 리뷰-정답 overlap 평균: 0.136
- 성공 query의 리뷰-정답 overlap 평균: 0.158

## 자동 태그 (실패 query)

- 변형 상품: 3
- 경쟁 상품 우세: 298
- 메타데이터 부족: 91
- lexical 신호 약함: 243
- 단서 희석: 306
- 기타: 498

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01715 | 1 | - | Japanese Decor Sakura sake set calico cat 3-Piece | Japanese Decor Sakura sake set calico cat 3-Piece |
| 성공 | TR15547 | 6 | - | Easy Eggwich Microwave Eggs 'n Muffin Breakfast Pan- Set Of 2 | HOME-X Microwave Egg Skillet with Lid and Handle |
| near miss | TR08978 | 37 | 단서 희석 | Engstler Quartz Cuckoo Clock 5-Leaves, Bird EN 522/23 Q | Home-X Battery-Operated Small Cuckoo Clock, Vintage Kitchen or Bathroom Wall Décor |
| near miss | TR08840 | 35 | lexical 신호 약함 | iDesign Formbu Bamboo Adjustable Length Shower Curtain Tension Rod - 50-87" | Shower Curtain Rod, 28-41 Inches Adjustable Tension Shower Rod, Premium Metal, Never Slips, Never Rusts, No Dr |
| far miss | TR13613 | 1407 | 기타 | Porthos Home Lilian Office Chairs in Mid Century Modern Design with Arm Rests, Leather Upholstery, Height Adju | YSSOA Office Ergonomic Mesh Computer Chair with Wheels & Arms, Black, Lumbar Support |
| far miss | TR02021 | 2386 | 기타 | WSBArt Shower Caddy Tension Pole Corner Shower Caddy Rustproof Stainless Steel 4Tier Height Adjustable Shower  | Freestanding Towel Rack - Stainless Steel Holder Stand for Towels with Double Hanging Bar for Bathroom Organiz |
| 새로 맞힘 | TR02091 | 9 | - | 3D Decorative Refrigerator Magnets,Fun and Cute Fridge Magnets with Anime Stickers for Decoration,Class Teachi | Food Fridge Magnets Food Magnets for Fridge,Fun Refrigerator Magnets Decorative,Cute Magnets Fridge Large Resi |
| 새로 맞힘 | TR12390 | 2 | - | Olde Midway Commercial Quality Cotton Candy Machine and Electric Candy Floss Maker - SPIN 2000 | Cotton Candy Machine with Sugar Scoop, Cotton Candy Maker for Kids, Birthday Party, Gifts |
| 새로 틀림 | TR14780 | 147 | 기타 | KINLINK 11x14 Picture Frames White, Photo Frames with Plexiglass for Picture 8x10 with Mat or 11x14 without Ma | 4x4 Black Picture Frames Square Classic Natural Wood 2 Pack for Wall Mounting and Tabletop Display |
| 새로 틀림 | TR15408 | 42 | 기타 | 612 Vermont Ultra-Bright LED Window Candles with Timer, Remote Control, Twinkle/Steady LED Light, Battery Oper | Christmas Show Lights Battery Operated LED Window Candle |