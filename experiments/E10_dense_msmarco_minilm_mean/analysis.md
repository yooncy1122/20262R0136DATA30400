# E10_dense_msmarco_minilm_mean 사후 분석 (holdout)

## 지표

- R@1: 0.0792
- R@10: 0.2436
- R@50: 0.4617
- R@100: 0.5629
- R@200: 0.6536
- MRR: 0.1349
- rank_p50: 61.0
- rank_p90: 2401.0000000000123
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 486 | 24.4% |
| near miss (11~50위) | 435 | 21.8% |
| mid miss (51~200위) | 383 | 19.2% |
| far miss (200위 밖) | 691 | 34.6% |

## Paired 비교 (기준: E06_k1_b_ext)

win 95 / loss 649 / net -554

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.149 | 134 |
| Bedding | 0.179 | 28 |
| Dinnerware & Serveware | 0.0 | 2 |
| Event & Party Supplies | 0.167 | 6 |
| Furniture | 0.144 | 215 |
| Heating, Cooling & Air Quality | 0.4 | 30 |
| Home Décor Products | 0.225 | 298 |
| Kids' Home Store | 0.0 | 2 |
| Kitchen & Dining | 0.276 | 1164 |
| Pinzon by Amazon | 0.0 | 4 |
| Small Appliance Parts & Accessories | 0.5 | 8 |
| Storage & Organization | 0.082 | 49 |
| Vacuums & Floor Care | 0.382 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.16 | 500 |
| Q2 | 0.254 | 500 |
| Q3 | 0.254 | 496 |
| Q4 김 | 0.307 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.212 | 1634 |
| True | 0.385 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.234 | 1506 |
| True | 0.274 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.243 | 1916 |
| True | 0.266 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.242 | 1175 |
| True | 0.246 | 820 |

## Confuser

- n_fail: 1509
- top1 같은 store 비율: 0.015
- top1-정답 title 유사도 평균(Jaccard): 0.124
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.455
- 실패 query의 리뷰-정답 overlap 평균: 0.139
- 성공 query의 리뷰-정답 overlap 평균: 0.15

## 자동 태그 (실패 query)

- 변형 상품: 1
- 경쟁 상품 우세: 285
- 메타데이터 부족: 88
- lexical 신호 약함: 235
- 단서 희석: 334
- 기타: 566

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02042 | 1 | - | Creative Co-Op Yellow Stoneware Lemon Shaped (2 Pieces) Salt & Pepper Shakers | Creative Co-Op Yellow Stoneware Lemon Shaped (2 Pieces) Salt & Pepper Shakers |
| 성공 | TR15814 | 8 | - | [2 Pack] Longzon Watermelon Windmill Cutter Slicer - Stainless Steel Windmill Watermelon Knife Tongs, Fruit Ki | Asaph Home Stainless Steel Watermelon Slicer Watermelon Cutter Fruit Knife Vegetable Tools Kitchen Gadgets Sma |
| near miss | TR08659 | 23 | 기타 | Plastic Table cloth, Multi size Table Protector Pad - PVC Vinyl Top Protector for rectangle desk, wood table c | Clear Plexiglass Acrylic Sheet 47x23.6 - Desk Protector Table Cover, Plastic Mat Pad (1/8") … |
| near miss | TR08639 | 15 | 단서 희석 | Set of 6 Hand craft Mother of pearl caviar spoon (6 QTY, 3 Inches) | Yarlung 16 Pack Mini Coffee Spoons, 4.5 Inch Demitasse Vintage Spoon for Espresso, Tea, Dessert, Condiments, G |
| far miss | TR13664 | 1986 | 기타 | Kingrol 12 Pack 1 Ounce Shot Glasses, Heavy Base Measuring Glass, Wine Glass Espresso Shot Glass with Measurem | CJHFAMILY Set of 10 Stainless Steel Measuring Spoons |
| far miss | TR02021 | 544 | 기타 | WSBArt Shower Caddy Tension Pole Corner Shower Caddy Rustproof Stainless Steel 4Tier Height Adjustable Shower  | AmazerBath 2 Pack Plastic Soap Dish Bar Soap Holder Shower, Bathroom, Kitchen - Khaki |
| 새로 맞힘 | TR02068 | 7 | - | Cookie Press Kit - Plastic Cookie Gun Set with 12 Discs and 6 Icing Tips - by SveBake - 30% OFF on Mother's Da | Cookie Press Gun Kit-Includes 20 Cookie dies and 4 Stainless Steel nozzle for DIY Biscuit Maker and Decoration |
| 새로 맞힘 | TR10761 | 9 | - | 7Felicity Professional Halloween Pumpkin Carving Kit, Anti-Slip Rubber Handle, 9 Piece Stainless Steel Pumpkin | Pumpkin Carving Kit, Halloween Pumpkin Carving Tools, 6PCS Carving Tools Carving Knife for Halloween Decoratio |
| 새로 틀림 | TR14414 | 53 | 경쟁 상품 우세 | Soyworx 8 Ounce Soy Jar Candle with Lid Honeysuckle & Jasmine Fragrance | Honeysuckle Jasmine | Spring and Summer Floral Fragrance | Hand Poured in The USA by Just Makes Scents |
| 새로 틀림 | TR14991 | 15 | 기타 | Peugeot Chateauneuf U'Select 9.5 Inch Pepper Mill, Black Matte | Dual Salt & Pepper Mill | Brushed Stainless Steel | Two Ceramic Grinders, One Mill | Simple Efficient Operatio |