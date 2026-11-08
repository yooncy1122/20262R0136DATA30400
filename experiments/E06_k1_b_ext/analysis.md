# E06_k1_b_ext 사후 분석 (holdout)

## 지표

- R@1: 0.2165
- R@10: 0.5213
- R@50: 0.7639
- R@100: 0.8456
- R@200: 0.9103
- MRR: 0.3155
- rank_p50: 9.0
- rank_p90: 176.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1040 | 52.1% |
| near miss (11~50위) | 484 | 24.3% |
| mid miss (51~200위) | 292 | 14.6% |
| far miss (200위 밖) | 179 | 9.0% |

## Paired 비교 (기준: E01_bm25)

win 288 / loss 93 / net +195

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.463 | 134 |
| Bedding | 0.286 | 28 |
| Dinnerware & Serveware | 0.5 | 2 |
| Event & Party Supplies | 0.833 | 6 |
| Furniture | 0.312 | 215 |
| Heating, Cooling & Air Quality | 0.733 | 30 |
| Home Décor Products | 0.547 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.551 | 1164 |
| Pinzon by Amazon | 0.5 | 4 |
| Small Appliance Parts & Accessories | 0.625 | 8 |
| Storage & Organization | 0.429 | 49 |
| Vacuums & Floor Care | 0.764 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.466 | 500 |
| Q2 | 0.486 | 500 |
| Q3 | 0.542 | 496 |
| Q4 김 | 0.591 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.479 | 1634 |
| True | 0.715 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.509 | 1506 |
| True | 0.56 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.519 | 1916 |
| True | 0.582 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.52 | 1175 |
| True | 0.523 | 820 |

## Confuser

- n_fail: 955
- top1 같은 store 비율: 0.028
- top1-정답 title 유사도 평균(Jaccard): 0.164
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.697
- 실패 query의 리뷰-정답 overlap 평균: 0.132
- 성공 query의 리뷰-정답 overlap 평균: 0.151

## 자동 태그 (실패 query)

- 변형 상품: 0
- 경쟁 상품 우세: 317
- 메타데이터 부족: 55
- lexical 신호 약함: 183
- 단서 희석: 201
- 기타: 199

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01921 | 1 | - | HOTCAN Wood Pink Paper Towel Holder for Countertop, Cute Paper Towel Holder with Beer Bottle Opener, Pink Kitc | HOTCAN Wood Pink Paper Towel Holder for Countertop, Cute Paper Towel Holder with Beer Bottle Opener, Pink Kitc |
| 성공 | TR15530 | 9 | - | John's Bar and Grill Friends Drink for Free, 5.75 x 15.5 Inch Aluminum Sign, Personalized Barbecue Bar Accesso | Personalized Bar and Grill Sign Pub Decor Man Cave Signs Vintage Wall Art Decorations Tin Plaque Dads Fathers  |
| near miss | TR08997 | 37 | 단서 희석 | Totally Bamboo Tree of Life Salt Box | HTB Bamboo Salt Cellar with Mini Spoon, Kitchen Salt Box with Swivel Magnetic Closure Lid, Round Salt Containe |
| near miss | TR08968 | 23 | 기타 | Buruis Standing Paper Towel Holder, 13 X 6 Inch Modern Decorative Countertop Rolls Holder for Kitchen, Toilet, | Stainless Steel Paper Towel Holder - Standing Paper Towel Dispenser with Adjustable Spring Arm & Weighted Base |
| far miss | TR13871 | 242 | lexical 신호 약함 | Pacific Giftware GiftImpact Amy Brown Fantasy Art Afternoon Tea Time Collection- I Need Coffee Mug Faery Tea C | Wild Wings Sculpted |
| far miss | TR01249 | 730 | 메타데이터 부족 | JAWO Purple Floral Shower Curtain, Retro Themed Purplr Flowers on Vintage Rustic Wood Bathroom Accessories Set | RosieLily Colorful Shower Curtain Floral Shower Curtain for Bathroom Flower Shower Curtains Pretty Shower Curt |
| 새로 맞힘 | TR01926 | 2 | - | DriftAway Tree Branch Linen Blend Abstract Ink Printing Lined Thermal Insulated Window Curtain Valance Rod Poc | Cackleberry Home Navy Blue and White Ticking Stripe Valance Curtain Woven Cotton Lined 54 Inches W x 17 Inches |
| 새로 맞힘 | TR10450 | 5 | - | Bamboo Sushi Rolling Mat | JapanBargain 3677, Sushi Making Kit Sushi Mat Bamboo Sushi Rolling Mat Sushi Roller with Rice Paddle Scoop Set |
| 새로 틀림 | TR13205 | 13 | 단서 희석 | DDF iohEF Fillet Knife 7 Inch Boning Knife High Carbon Stainless Steel Professional Fish Knife with Anti-slip  | BOLEXINO 12 Inch Carving Slicing Knife, Ultra Sharp Premium Ham Slicer knife, Great for Slicing Roasts, Meats, |
| 새로 틀림 | TR13742 | 39 | 기타 | Vremi Silicone Ice Cube Trays with Plastic Lids - BPA Free Ice Tray Set of 2 with 42 Small Square Cubes - Cove | Ice Cube Trays 4 Packs, No-Spill Silicone Ice Cube Tray with Lid 14-Ice Cube Molds, Easy-Release, Flexible, Od |