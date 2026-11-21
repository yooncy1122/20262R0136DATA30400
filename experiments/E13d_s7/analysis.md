# E13d_s7 사후 분석 (holdout)

## 지표

- R@1: 0.3414
- R@10: 0.6777
- R@50: 0.8917
- R@100: 0.9439
- R@200: 0.9759
- MRR: 0.4525
- rank_p50: 4.0
- rank_p90: 57.600000000000136
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1352 | 67.8% |
| near miss (11~50위) | 427 | 21.4% |
| mid miss (51~200위) | 168 | 8.4% |
| far miss (200위 밖) | 48 | 2.4% |

## Paired 비교 (기준: E06_k1_b_ext)

win 448 / loss 136 / net +312

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.545 | 134 |
| Bedding | 0.571 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.498 | 215 |
| Heating, Cooling & Air Quality | 0.733 | 30 |
| Home Décor Products | 0.765 | 298 |
| Kids' Home Store | 0.0 | 2 |
| Kitchen & Dining | 0.707 | 1164 |
| Pinzon by Amazon | 0.25 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.571 | 49 |
| Vacuums & Floor Care | 0.727 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.629 | 499 |
| Q2 | 0.655 | 499 |
| Q3 | 0.713 | 498 |
| Q4 김 | 0.713 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.637 | 1634 |
| True | 0.861 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.67 | 1506 |
| True | 0.701 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.678 | 1916 |
| True | 0.658 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.7 | 1175 |
| True | 0.646 | 820 |

## Confuser

- n_fail: 643
- top1 같은 store 비율: 0.028
- top1-정답 title 유사도 평균(Jaccard): 0.176
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.46
- 실패 query의 리뷰-정답 overlap 평균: 0.14
- 성공 query의 리뷰-정답 overlap 평균: 0.143

## 자동 태그 (실패 query)

- 변형 상품: 1
- 경쟁 상품 우세: 139
- 메타데이터 부족: 30
- lexical 신호 약함: 99
- 단서 희석: 137
- 기타: 237

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02042 | 1 | - | Creative Co-Op Yellow Stoneware Lemon Shaped (2 Pieces) Salt & Pepper Shakers | Creative Co-Op Yellow Stoneware Lemon Shaped (2 Pieces) Salt & Pepper Shakers |
| 성공 | TR15814 | 8 | - | [2 Pack] Longzon Watermelon Windmill Cutter Slicer - Stainless Steel Windmill Watermelon Knife Tongs, Fruit Ki | Yueshico Stainless Steel Watermelon Slicer Cutter Knife Corer Fruit Vegetable Tools Kitchen Gadgets with Melon |
| near miss | TR08453 | 28 | 기타 | iDesign York Metal Soap Saver, Holder Tray for Bathroom Counter, Shower, Kitchen, 4" x 5.5" x 1.5", Brushed St | White Enamel Soap Dish with Black Lettering |
| near miss | TR08404 | 15 | lexical 신호 약함 | Mi Zone Katelyn Comforter Set Twin/Twin XL Size - Purple, Black, Damask – 3 Piece Bed Sets – Peach Skin Fabric | Emily Rose 18 Inch Doll Accessories | Reversible Pink and White Moroccan Tile Print Bedding Set with Comforter |
| far miss | TR12691 | 311 | 단서 희석 | MOSFiATA Knife Set Kitchen with Block (8in chef knife) | XYJ FULL TANG 6 Inch Stainless Steel Boning Knife Chef Fishing Knives Carry Leather Sheath Outdoor Cooking Kni |
| far miss | TR02317 | 228 | 단서 희석 | Park Designs Sturbridge Patch Lined Triple Point Valance - Wine | CVHOMEDECO. Country Rustic Antique Vintage Gifts Metal Barn Star Wall/Door Decor, 8-Inch, Set of 3. (Burgundy) |
| 새로 맞힘 | TR02499 | 3 | - | Kitchen Food Scale, Digital Display with Tare Function, 1g/0.1oz Precise Graduation, Measures in g, oz, lb:oz, | Mainstays Digital Kitchen Scale |
| 새로 맞힘 | TR10328 | 1 | - | Orange Sleeper Futon Sofa Bed Couch, Convertible Orange Futon Recliner (Sofa to Bed Feature), Modern Plush Tuf | Orange Sleeper Futon Sofa Bed Couch, Convertible Orange Futon Recliner (Sofa to Bed Feature), Modern Plush Tuf |
| 새로 틀림 | TR13422 | 17 | 기타 | Crucial Vacuum Replacement Vacuum Filter – Compatible Kenmore Part # 82720, 82912 – Fits Kenmore DCF-1, DCF-2, | Kenmore 53295 HEPA Replacement Vacuum Cleaner for Canister Vacuum Cleanner 81615,81614 |
| 새로 틀림 | TR14073 | 50 | 단서 희석 | Adhesive Shower Caddy Shelf (2Pack), Shower Organizer with Hooks and Soap Dish,No Drilling Shower Shelf Bathro | HBlife Shower Caddy with 4 Hooks 2 Adhesives, No Drilling Rustproof Stainless Steel Shower Shelf for inside Sh |