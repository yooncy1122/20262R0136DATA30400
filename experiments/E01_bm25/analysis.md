# E01_bm25 사후 분석 (holdout)

## 지표

- R@1: 0.1619
- R@10: 0.4236
- R@50: 0.6692
- R@100: 0.7704
- R@200: 0.8411
- MRR: 0.2475
- rank_p50: 18.0
- rank_p90: 382.60000000000014
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 845 | 42.4% |
| near miss (11~50위) | 490 | 24.6% |
| mid miss (51~200위) | 343 | 17.2% |
| far miss (200위 밖) | 317 | 15.9% |

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.343 | 134 |
| Bedding | 0.25 | 28 |
| Dinnerware & Serveware | 0.0 | 2 |
| Event & Party Supplies | 0.833 | 6 |
| Furniture | 0.247 | 215 |
| Heating, Cooling & Air Quality | 0.7 | 30 |
| Home Décor Products | 0.426 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.454 | 1164 |
| Pinzon by Amazon | 0.25 | 4 |
| Small Appliance Parts & Accessories | 0.5 | 8 |
| Storage & Organization | 0.347 | 49 |
| Vacuums & Floor Care | 0.636 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.38 | 500 |
| Q2 | 0.42 | 500 |
| Q3 | 0.399 | 496 |
| Q4 김 | 0.495 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.401 | 1634 |
| True | 0.524 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.417 | 1506 |
| True | 0.444 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.419 | 1916 |
| True | 0.544 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.437 | 1175 |
| True | 0.405 | 820 |

## Confuser

- n_fail: 1150
- top1 같은 store 비율: 0.028
- top1-정답 title 유사도 평균(Jaccard): 0.157
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.937
- 실패 query의 리뷰-정답 overlap 평균: 0.121
- 성공 query의 리뷰-정답 overlap 평균: 0.17

## 자동 태그 (실패 query)

- 변형 상품: 5
- 경쟁 상품 우세: 542
- 메타데이터 부족: 95
- lexical 신호 약함: 227
- 단서 희석: 234
- 기타: 47

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02021 | 3 | - | WSBArt Shower Caddy Tension Pole Corner Shower Caddy Rustproof Stainless Steel 4Tier Height Adjustable Shower  | Corner Shower Caddy Tension Pole - Standing Shower Caddy Shelves Rustproof for Bathroom,Kitchen,Bathtub Storag |
| 성공 | TR15218 | 1 | - | Ironwood Gourmet Carolina Chopping Board, Acacia Wood Brown 18-Inches | Ironwood Gourmet Carolina Chopping Board, Acacia Wood Brown 18-Inches |
| near miss | TR09072 | 24 | lexical 신호 약함 | Set of 1 Large Pizza Server, Steel Blade, Brown Plastic Handle, Reinforced | Plastic Pie spatula and Free Pizza cutter combo ,Cake Spatula, Serrated Cake Server, Pizza Pastry Slicer, Pizz |
| near miss | TR08996 | 30 | 경쟁 상품 우세 | ignited Air Fryer Toaster Oven 26.4 Quart Family Size Large Capacity Convection Oven For Bake Broil Pizza Roas | Touchscreen Air Fryer Toaster Oven,24.3QT Large Hot Air Fryer Oven for Family, Convection Oven Airfryer with R |
| far miss | TR14102 | 825 | 메타데이터 부족 | International Concepts Unfinished Child's Table | labebe - Wood Table Set for Kids 1-5 Years, Activity Table Chair Set, Study Table and Chair for Children, Baby |
| far miss | TR02152 | 901 | 경쟁 상품 우세 | Whitewash Farmhouse Accent Table with Sentiment Message - Family | Small Side Table for Small Spaces - Narrow Small End Tables Living Room - Slim End Table with Magazine Holder  |
| mid miss | TR02068 | 55 | 경쟁 상품 우세 | Cookie Press Kit - Plastic Cookie Gun Set with 12 Discs and 6 Icing Tips - by SveBake - 30% OFF on Mother's Da | artale Cookie Press Biscuit Maker Cookie Presses Cheese Dessert Spritz Cookies Press with Disks and Icing Tips |
| mid miss | TR10140 | 76 | 경쟁 상품 우세 | HSHRISH Tactical Large Lunch Box, Insulated Lunch Bags for Men, Heavy Leakproof Soft Cooler Bag with Shoulder  | opux Lunch Box Insulated Lunch Bag for Women | Dual Compartment Double Deck Large Lunch Cooler Bag Tote, Leakp |