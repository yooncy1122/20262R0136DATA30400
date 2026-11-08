# E10_dense_contriever_concat 사후 분석 (holdout)

## 지표

- R@1: 0.1674
- R@10: 0.4256
- R@50: 0.6637
- R@100: 0.7619
- R@200: 0.8381
- MRR: 0.2536
- rank_p50: 18.0
- rank_p90: 398.60000000000014
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 849 | 42.6% |
| near miss (11~50위) | 475 | 23.8% |
| mid miss (51~200위) | 348 | 17.4% |
| far miss (200위 밖) | 323 | 16.2% |

## Paired 비교 (기준: E06_k1_b_ext)

win 206 / loss 397 / net -191

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.358 | 134 |
| Bedding | 0.179 | 28 |
| Dinnerware & Serveware | 0.0 | 2 |
| Event & Party Supplies | 0.833 | 6 |
| Furniture | 0.237 | 215 |
| Heating, Cooling & Air Quality | 0.533 | 30 |
| Home Décor Products | 0.53 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.442 | 1164 |
| Pinzon by Amazon | 0.0 | 4 |
| Small Appliance Parts & Accessories | 0.625 | 8 |
| Storage & Organization | 0.306 | 49 |
| Vacuums & Floor Care | 0.545 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.418 | 500 |
| Q2 | 0.45 | 500 |
| Q3 | 0.399 | 496 |
| Q4 김 | 0.435 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.4 | 1634 |
| True | 0.54 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.426 | 1506 |
| True | 0.425 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.426 | 1916 |
| True | 0.418 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.425 | 1175 |
| True | 0.427 | 820 |

## Confuser

- n_fail: 1146
- top1 같은 store 비율: 0.031
- top1-정답 title 유사도 평균(Jaccard): 0.155
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.632
- 실패 query의 리뷰-정답 overlap 평균: 0.129
- 성공 query의 리뷰-정답 overlap 평균: 0.159

## 자동 태그 (실패 query)

- 변형 상품: 4
- 경쟁 상품 우세: 318
- 메타데이터 부족: 94
- lexical 신호 약함: 214
- 단서 희석: 226
- 기타: 290

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01921 | 1 | - | HOTCAN Wood Pink Paper Towel Holder for Countertop, Cute Paper Towel Holder with Beer Bottle Opener, Pink Kitc | HOTCAN Wood Pink Paper Towel Holder for Countertop, Cute Paper Towel Holder with Beer Bottle Opener, Pink Kitc |
| 성공 | TR15705 | 2 | - | Thymes Pine Needle Candle - 3.75 Oz - Frasier Fir | Thymes - Frasier Fir Reed Diffuser - Pine Needle Design - 7.75 Ounces |
| near miss | TR08388 | 13 | lexical 신호 약함 | Side Brush Motor Module for iRobot Roomba 800 900 860 870 880 890 960 980 Vacuum (Blue(1pack)) | Amyehouse Replacement Parts 1 Set Extractor Roller 6 Side Brushes 6 Hepa Filters Compatible with iRobot Roomba |
| near miss | TR08338 | 34 | 단서 희석 | Envirosax Sunkissed Reusable Bags, set of 5 | BAVALY 6 Reusable Grocery Bags within a Compact Carry Bag Strong Ripstop Washable Extra Large Tote with Handle |
| far miss | TR14738 | 252 | 경쟁 상품 우세 | MIZZEO Kids Wearable Blanket Hoodie Flannel, Oversized Microfiber Wearable Blanket for Kids, One Size Fits All | Sleep On It Pajamas Wearable Blanket Hoodie For Kids Oversized Hooded Blanket Sweatshirt for Girls Plush Sherp |
| far miss | TR02296 | 351 | 기타 | Adorox (4 Piece Set Square Glass Jars Hinge Lid Rubber Gasket Clear Canisters Food Kitchen Storage (88.72 ml) | Milkweed Farms Premium Anti Rust Stainless Steel Mason Jar Soap Dispenser Lid with Waterproof Labels |
| 새로 맞힘 | TR02507 | 3 | - | Licensed Practical Nurse (LPN) Laser Etched Wine Taster Glass | NHL Chicago Blackhawks Artisan Wine Glass, 33-ounce |
| 새로 맞힘 | TR10730 | 7 | - | ZWILLING J.A. Henckels Professional &quotS&quot Flat Tine Carving Fork, 7-inch, Black/Stainless Steel | Zwilling J.A. Henckels Twin Four Star II 7-Piece Knife Set with Block |
| 새로 틀림 | TR14762 | 52 | 기타 | Zulay Kitchen 4 Cup Pancake Batter Dispenser With Squeeze Handle - Pancake Dispenser For Batter With Measuring | Pancake Batter Dispenser with Squeeze Handle & Measuring Label, 900mL Pancake Dispenser For Batter With Measur |
| 새로 틀림 | TR15392 | 16 | 경쟁 상품 우세 | Mozaic Full Size 8-Inch Cotton Twill Gel Dual Memory Foam Futon Mattress, Khaki | WAVV Futon Mattress Japanese Floor Mattress Thicken Tatami Foldable Sleeping Roll up Mattress with CertiPUR-US |