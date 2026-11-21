# E13d_s13 사후 분석 (holdout)

## 지표

- R@1: 0.3444
- R@10: 0.6647
- R@50: 0.8827
- R@100: 0.9388
- R@200: 0.9734
- MRR: 0.4552
- rank_p50: 4.0
- rank_p90: 62.600000000000136
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1326 | 66.5% |
| near miss (11~50위) | 435 | 21.8% |
| mid miss (51~200위) | 181 | 9.1% |
| far miss (200위 밖) | 53 | 2.7% |

## Paired 비교 (기준: E06_k1_b_ext)

win 434 / loss 148 / net +286

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.56 | 134 |
| Bedding | 0.607 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.488 | 215 |
| Heating, Cooling & Air Quality | 0.7 | 30 |
| Home Décor Products | 0.745 | 298 |
| Kids' Home Store | 0.0 | 2 |
| Kitchen & Dining | 0.693 | 1164 |
| Pinzon by Amazon | 0.25 | 4 |
| Small Appliance Parts & Accessories | 0.625 | 8 |
| Storage & Organization | 0.49 | 49 |
| Vacuums & Floor Care | 0.745 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.615 | 499 |
| Q2 | 0.647 | 499 |
| Q3 | 0.703 | 498 |
| Q4 김 | 0.693 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.624 | 1634 |
| True | 0.848 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.665 | 1506 |
| True | 0.665 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.664 | 1916 |
| True | 0.671 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.69 | 1175 |
| True | 0.628 | 820 |

## Confuser

- n_fail: 669
- top1 같은 store 비율: 0.045
- top1-정답 title 유사도 평균(Jaccard): 0.181
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.459
- 실패 query의 리뷰-정답 overlap 평균: 0.14
- 성공 query의 리뷰-정답 overlap 평균: 0.143

## 자동 태그 (실패 query)

- 변형 상품: 2
- 경쟁 상품 우세: 147
- 메타데이터 부족: 28
- lexical 신호 약함: 105
- 단서 희석: 148
- 기타: 239

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02001 | 2 | - | Delta Children MySize Kids Wood Table and Chair Set (2 Chairs Included) - Ideal for Arts & Crafts, Snack Time, | Delta Children Kids Table and Chair Set With Storage (2 Chairs Included) - Ideal for Arts & Crafts, Snack Time |
| 성공 | TR15797 | 1 | - | MINI-FACTORY 20-Piece PREMIUM Stainless Steel Fork For Fruit/Appetizer/Dessert Cocktail Forks | MINI-FACTORY 20-Piece PREMIUM Stainless Steel Fork For Fruit/Appetizer/Dessert Cocktail Forks |
| near miss | TR08357 | 22 | 기타 | Bamboo Salt and Pepper Box, Divided Salt Cellar with Swivel Lid and Spoon, Salt Storage Box with Magnetic Lid  | Forked Up Art S01 Spoon Salt and Pepper Stand Table Topper |
| near miss | TR08326 | 14 | 단서 희석 | ZHMTang Glass Coffee Mug Double-walled Borosilicate Glass for Hot or Iced Coffee, Milk, Tea (15 Oz Glass Lid) | Define Bottle Bamboo Glass with Tea Infuser Edition |
| far miss | TR12326 | 201 | 경쟁 상품 우세 | vicrays Coffee Mug Set, 12 Ounce, Set of 4, Ceramic Mug for Men, Women, Unique Glazed Mugs with Handle for Cof | Rachael Ray Dinnerware Double Ridge Mug Set, 4-Piece, Blue |
| far miss | TR02225 | 341 | 단서 희석 | LIGHTINHOME Abstract Cat Shower Curtain 60Wx72H Inches Boho Mid Century Modern Leaves Botanical Paw Print Mini | Amazing Shower Curtains - 2020 World Map Shower Curtain 70x70 by Segmia |
| 새로 맞힘 | TR02343 | 1 | - | Hillsdale Furniture Swivel Counter Height Stool, West Palm | Hillsdale Furniture Swivel Counter Height Stool, West Palm |
| 새로 맞힘 | TR10262 | 1 | - | Regal Flame Elite Bio Ethanol Fireplace Fuel 6 Pack - Indoor/Outdoor | Regal Flame Elite Bio Ethanol Fireplace Fuel 6 Pack - Indoor/Outdoor |
| 새로 틀림 | TR14073 | 43 | 단서 희석 | Adhesive Shower Caddy Shelf (2Pack), Shower Organizer with Hooks and Soap Dish,No Drilling Shower Shelf Bathro | HBlife Shower Caddy with 4 Hooks 2 Adhesives, No Drilling Rustproof Stainless Steel Shower Shelf for inside Sh |
| 새로 틀림 | TR14574 | 19 | 기타 | COOSA Crystal Wax Candle Warmer with 2 Light Bulbs,Fragrance Night Light,Aroma Decor for Bedroom Room… | Electric Wax Melter COOSA 3D Effect Glass Candle Warmer Wax Burner Melt Fragrance Warmer Incense Oil Warmer Ni |