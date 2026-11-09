# E11a_ft_contriever 사후 분석 (holdout)

## 지표

- R@1: 0.2777
- R@10: 0.6015
- R@50: 0.8366
- R@100: 0.9128
- R@200: 0.9659
- MRR: 0.3841
- rank_p50: 6.0
- rank_p90: 89.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1200 | 60.2% |
| near miss (11~50위) | 469 | 23.5% |
| mid miss (51~200위) | 258 | 12.9% |
| far miss (200위 밖) | 68 | 3.4% |

## Paired 비교 (기준: E06_k1_b_ext)

win 351 / loss 191 / net +160

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.522 | 134 |
| Bedding | 0.536 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 0.833 | 6 |
| Furniture | 0.381 | 215 |
| Heating, Cooling & Air Quality | 0.6 | 30 |
| Home Décor Products | 0.685 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.625 | 1164 |
| Pinzon by Amazon | 0.5 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.51 | 49 |
| Vacuums & Floor Care | 0.764 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.617 | 499 |
| Q2 | 0.627 | 499 |
| Q3 | 0.586 | 498 |
| Q4 김 | 0.575 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.572 | 1634 |
| True | 0.734 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.605 | 1506 |
| True | 0.591 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.603 | 1916 |
| True | 0.57 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.615 | 1175 |
| True | 0.582 | 820 |

## Confuser

- n_fail: 795
- top1 같은 store 비율: 0.03
- top1-정답 title 유사도 평균(Jaccard): 0.169
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.481
- 실패 query의 리뷰-정답 overlap 평균: 0.134
- 성공 query의 리뷰-정답 overlap 평균: 0.147

## 자동 태그 (실패 query)

- 변형 상품: 2
- 경쟁 상품 우세: 171
- 메타데이터 부족: 43
- lexical 신호 약함: 138
- 단서 희석: 175
- 기타: 266

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01808 | 4 | - | Milk White 9" Glass Cake Stand - Made in the USA By Mosser Glass,9x8x11 | Midwest - CBK Jeweled Black Square Cake Stands, Multisized |
| 성공 | TR15705 | 1 | - | Thymes Pine Needle Candle - 3.75 Oz - Frasier Fir | Thymes Pine Needle Candle - 3.75 Oz - Frasier Fir |
| near miss | TR08505 | 49 | 경쟁 상품 우세 | Egg Per'Fect Egg Timer Pack of 2 | Lasubst Hard Boiled Egg Timer for Boiling Eggs Color Changing Egg Timers, Red |
| near miss | TR08412 | 49 | 기타 | Tangkula Recessed Electric Fireplace, 26 Inch Fireplace with Adjustable Flame Brightness, LED Screen & Remote  | Electric Fireplace, 60 inch Recessed Wall Mounted Fire Place Heater with Remote Control Timer LED Adjustable F |
| far miss | TR13205 | 524 | 단서 희석 | DDF iohEF Fillet Knife 7 Inch Boning Knife High Carbon Stainless Steel Professional Fish Knife with Anti-slip  | ZWILLING J.A. Henckels Five-Star 3" Vegetable Knife |
| far miss | TR02317 | 545 | 단서 희석 | Park Designs Sturbridge Patch Lined Triple Point Valance - Wine | Lush Decor Julia Stripe Room Darkening Window Curtain Panel Pair, 108" Long x 52" Wide, Blue |
| 새로 맞힘 | TR01755 | 1 | - | DNVEN Toilet Lid Decals Pink Bloom Peony Floral Flowers Bathroom Decals Toilet Seat Lid Cover Decor Stickers 1 | DNVEN Toilet Lid Decals Pink Bloom Peony Floral Flowers Bathroom Decals Toilet Seat Lid Cover Decor Stickers 1 |
| 새로 맞힘 | TR10328 | 1 | - | Orange Sleeper Futon Sofa Bed Couch, Convertible Orange Futon Recliner (Sofa to Bed Feature), Modern Plush Tuf | Orange Sleeper Futon Sofa Bed Couch, Convertible Orange Futon Recliner (Sofa to Bed Feature), Modern Plush Tuf |
| 새로 틀림 | TR14733 | 25 | 경쟁 상품 우세 | VEVOR Commercial Chopper w/ 4 Replacement Blades Commercial Vegetable Chopper Stainless Steel French Fry Cutte | Vegetable Chopper, Onion Chopper, 12 in 1 Veggie Chopper, Vegetable Slicer Dicer, Cutter, Grater, Adjustable M |
| 새로 틀림 | TR15408 | 11 | 기타 | 612 Vermont Ultra-Bright LED Window Candles with Timer, Remote Control, Twinkle/Steady LED Light, Battery Oper | Automatic Electric Timer Window Candle (1 Candle) |