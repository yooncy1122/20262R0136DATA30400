# E13c_dlen512 사후 분석 (holdout)

## 지표

- R@1: 0.3043
- R@10: 0.6506
- R@50: 0.8727
- R@100: 0.9373
- R@200: 0.9749
- MRR: 0.4186
- rank_p50: 4.0
- rank_p90: 63.600000000000136
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1298 | 65.1% |
| near miss (11~50위) | 443 | 22.2% |
| mid miss (51~200위) | 204 | 10.2% |
| far miss (200위 밖) | 50 | 2.5% |

## Paired 비교 (기준: E06_k1_b_ext)

win 402 / loss 144 / net +258

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.515 | 134 |
| Bedding | 0.536 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 0.833 | 6 |
| Furniture | 0.507 | 215 |
| Heating, Cooling & Air Quality | 0.6 | 30 |
| Home Décor Products | 0.725 | 298 |
| Kids' Home Store | 0.0 | 2 |
| Kitchen & Dining | 0.679 | 1164 |
| Pinzon by Amazon | 0.75 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.469 | 49 |
| Vacuums & Floor Care | 0.764 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.619 | 499 |
| Q2 | 0.653 | 499 |
| Q3 | 0.669 | 498 |
| Q4 김 | 0.661 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.614 | 1634 |
| True | 0.814 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.65 | 1506 |
| True | 0.652 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.651 | 1916 |
| True | 0.633 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.668 | 1175 |
| True | 0.626 | 820 |

## Confuser

- n_fail: 697
- top1 같은 store 비율: 0.029
- top1-정답 title 유사도 평균(Jaccard): 0.177
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.522
- 실패 query의 리뷰-정답 overlap 평균: 0.135
- 성공 query의 리뷰-정답 overlap 평균: 0.146

## 자동 태그 (실패 query)

- 변형 상품: 0
- 경쟁 상품 우세: 175
- 메타데이터 부족: 36
- lexical 신호 약함: 116
- 단서 희석: 150
- 기타: 220

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01921 | 1 | - | HOTCAN Wood Pink Paper Towel Holder for Countertop, Cute Paper Towel Holder with Beer Bottle Opener, Pink Kitc | HOTCAN Wood Pink Paper Towel Holder for Countertop, Cute Paper Towel Holder with Beer Bottle Opener, Pink Kitc |
| 성공 | TR15797 | 5 | - | MINI-FACTORY 20-Piece PREMIUM Stainless Steel Fork For Fruit/Appetizer/Dessert Cocktail Forks | Set of 6 Laguiole forks in assorted colors - Direct from France |
| near miss | TR08659 | 17 | 경쟁 상품 우세 | Plastic Table cloth, Multi size Table Protector Pad - PVC Vinyl Top Protector for rectangle desk, wood table c | NECAUX Custom Multisize 1.5mm Thick Frosted PVC Table Cover Protector - 20 x 20 Inch Waterproof Crystal Soft P |
| near miss | TR08612 | 48 | 단서 희석 | Queen Bed Frame with Headboard 14 Inch Platform Bed Frame No Box Spring Needed Metal Queen Size Bed Frame with | DUMEE Full Size Metal Bed Frame Platform Modern American Style Mattress Foundation with Headboard and Footboar |
| far miss | TR12654 | 231 | lexical 신호 약함 | Kerr 7061000104 4 Oz Decorative Jelly Jars Case of 12 (Lid Color/Design May Vary) | JarBox Canning Jar, Quart, Semi-Clear |
| far miss | TR02317 | 617 | 단서 희석 | Park Designs Sturbridge Patch Lined Triple Point Valance - Wine | Lush Decor Julia Stripe Room Darkening Window Curtain Panel Pair, 108" Long x 52" Wide, Blue |
| 새로 맞힘 | TR02141 | 2 | - | Replacement Vacuum Cleaner Accessories for 1 1/4 inch or 1 3/8 inch Mini Brush Kit for Home Air Vents Corner | New - Round Vacuum Cleaner Attachment Dusting Brush Tool Replacement for Shark Vacuum |
| 새로 맞힘 | TR10628 | 5 | - | GOHD Valarie Fancy Window Valance. 54 x 18. Taffeta Fabric with Soft Satin Swag. Add Some Royal luxruy Accent  | Central Park White Solid Waterfall Valance Window Curtain Linen Texture Rod Pocket with Tassel Accessories for |
| 새로 틀림 | TR14733 | 18 | 기타 | VEVOR Commercial Chopper w/ 4 Replacement Blades Commercial Vegetable Chopper Stainless Steel French Fry Cutte | Stainless Steel Home French Fries Potato Chips Strip Cutting Cutter Machine Maker Slicer Chopper Dicer + 2 Bla |
| 새로 틀림 | TR15079 | 18 | 기타 | GRIDART PHOTO DISPLAY | Muzilife 10x20 Wall Collage Picture Flat Frame with Three 5x7 inch Openings for Family Portraits and Vacation  |