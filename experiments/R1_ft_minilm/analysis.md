# R1_ft_minilm 사후 분석 (holdout)

## 지표

- R@1: 0.4025
- R@10: 0.7328
- R@50: 0.9053
- R@100: 0.9529
- R@200: 0.9779
- MRR: 0.5139
- rank_p50: 2.0
- rank_p90: 48.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1462 | 73.3% |
| near miss (11~50위) | 344 | 17.2% |
| mid miss (51~200위) | 145 | 7.3% |
| far miss (200위 밖) | 44 | 2.2% |

## Paired 비교 (기준: E16_fusion)

win 115 / loss 47 / net +68

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.604 | 134 |
| Bedding | 0.536 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.544 | 215 |
| Heating, Cooling & Air Quality | 0.767 | 30 |
| Home Décor Products | 0.799 | 298 |
| Kids' Home Store | 1.0 | 2 |
| Kitchen & Dining | 0.768 | 1164 |
| Pinzon by Amazon | 0.75 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.592 | 49 |
| Vacuums & Floor Care | 0.836 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.675 | 499 |
| Q2 | 0.687 | 499 |
| Q3 | 0.765 | 498 |
| Q4 김 | 0.804 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.688 | 1634 |
| True | 0.936 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.719 | 1506 |
| True | 0.775 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.731 | 1916 |
| True | 0.785 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.76 | 1175 |
| True | 0.694 | 820 |

## Confuser

- n_fail: 533
- top1 같은 store 비율: 0.021
- top1-정답 title 유사도 평균(Jaccard): 0.183
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.589
- 실패 query의 리뷰-정답 overlap 평균: 0.137
- 성공 query의 리뷰-정답 overlap 평균: 0.144

## 자동 태그 (실패 query)

- 변형 상품: 0
- 경쟁 상품 우세: 161
- 메타데이터 부족: 29
- lexical 신호 약함: 84
- 단서 희석: 114
- 기타: 145

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02065 | 1 | - | YIUNEPA Insulated Food Jar For Adult with Foldable Spoon, 16oz Food Thermos, Thermos Hot Food Containers for L | YIUNEPA Insulated Food Jar For Adult with Foldable Spoon, 16oz Food Thermos, Thermos Hot Food Containers for L |
| 성공 | TR15732 | 1 | - | Good Luck - Box of Six 20 Gram Tubes - HEM Incense | Good Luck - Box of Six 20 Gram Tubes - HEM Incense |
| near miss | TR08682 | 11 | 기타 | SogesPower Free Standing Shoe Racks 5-Tier Wooden Shoe Rack 29.5 inches Shoe Organizer with Flip Top Shoe Stor | Whitmor 18-Pair Over The Door Shoe Rack, Unisex, White |
| near miss | TR08614 | 11 | 메타데이터 부족 | 2 Compartment Microwavable Food Container Sectional Bento Box with Lid - Microwave Safe (10 Pack) | Reusable Lunch Containers - Set of 4 Microwave Safe, Meal Prep Stackable Nesting Containers, Pack Food, Snacks |
| far miss | TR12077 | 1000000 | lexical 신호 약함 | Amazon Basics Wood Platform Bed - Rustic Finish - No Box Spring Needed - Strong Wood Slat Support, King | Mantua Premium Platform Bed Base in Silver, Replaces Box Spring and Bed Frame |
| far miss | TR01735 | 1000000 | 단서 희석 | Final Friday Nautical Shower Curtain Teal Sea Turtles Theme Fabric Beach Bathroom Blue Ocean Decor Sets with G | Laura Ashley - Blue Scattered Butterflies PEVA Shower Curtain, Elegant Bathroom Décor, Measures 70" x 72", Wat |
| 새로 맞힘 | TR02268 | 3 | - | COTTON CRAFT - Wooden Decorative Serving Tray - Distressed silver finish - Size: 17 x 13 x 2.5 Inches - Intric | Deco 79 Teak Wood Handmade Live Edge Tray, 27" x 6" x 3", Brown |
| 새로 맞힘 | TR09765 | 4 | - | Bormioli Rocco FBA_450492799 Fido Clear Jar, 169 Oz, 5 L | Bormioli Rocco Fido Round Clear Jar, 169-Ounce, 5 Liter (SYNCHKG066226) |
| 새로 틀림 | TR14581 | 15 | 기타 | InterDesign Axis Kitchen Dish Drainer Rack for Drying Glasses, Silverware, Bowls, Plates - Satin/Clear | InterDesign Rain Kitchen Sink Suction Holder for Sponges, Scrubbers, Soap - Clear |
| 새로 틀림 | TR15648 | 19 | 메타데이터 부족 | Blue Sky Furniture Bar Height Event Table 32" #590449 | Ming's Mark TA-8103 35 X 25 X 27 Two Bench Aluminum Folding Table |