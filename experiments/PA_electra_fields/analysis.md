# PA_electra_fields 사후 분석 (holdout)

## 지표

- R@1: 0.4436
- R@10: 0.7694
- R@50: 0.9053
- R@100: 0.9529
- R@200: 0.9779
- MRR: 0.5534
- rank_p50: 2.0
- rank_p90: 42.600000000000136
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1535 | 76.9% |
| near miss (11~50위) | 271 | 13.6% |
| mid miss (51~200위) | 145 | 7.3% |
| far miss (200위 밖) | 44 | 2.2% |

## Paired 비교 (기준: E16_fusion)

win 187 / loss 46 / net +141

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.672 | 134 |
| Bedding | 0.536 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.572 | 215 |
| Heating, Cooling & Air Quality | 0.8 | 30 |
| Home Décor Products | 0.819 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.808 | 1164 |
| Pinzon by Amazon | 0.75 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.694 | 49 |
| Vacuums & Floor Care | 0.836 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.721 | 499 |
| Q2 | 0.727 | 499 |
| Q3 | 0.791 | 498 |
| Q4 김 | 0.838 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.731 | 1634 |
| True | 0.945 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.756 | 1506 |
| True | 0.812 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.768 | 1916 |
| True | 0.797 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.788 | 1175 |
| True | 0.743 | 820 |

## Confuser

- n_fail: 460
- top1 같은 store 비율: 0.039
- top1-정답 title 유사도 평균(Jaccard): 0.185
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.578
- 실패 query의 리뷰-정답 overlap 평균: 0.136
- 성공 query의 리뷰-정답 overlap 평균: 0.144

## 자동 태그 (실패 query)

- 변형 상품: 0
- 경쟁 상품 우세: 135
- 메타데이터 부족: 23
- lexical 신호 약함: 76
- 단서 희석: 101
- 기타: 125

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02081 | 3 | - | Jekeno Galaxy Blackout Curtains Kids Boys Girls Bedroom Outer Space Universe Nebula Starry Sky Colorful Stars  | GY Kids Gamepad Curtains Gamer Window Treatments for Boys Girls Colorful Game Controller Thermal Insulated Roo |
| 성공 | TR15732 | 3 | - | Good Luck - Box of Six 20 Gram Tubes - HEM Incense | Honeysuckle - Box of Six 20 Stick Tubes - HEM Incense |
| near miss | TR08453 | 49 | 기타 | iDesign York Metal Soap Saver, Holder Tray for Bathroom Counter, Shower, Kitchen, 4" x 5.5" x 1.5", Brushed St | White Enamel Soap Dish with Black Lettering |
| near miss | TR08412 | 26 | 기타 | Tangkula Recessed Electric Fireplace, 26 Inch Fireplace with Adjustable Flame Brightness, LED Screen & Remote  | YODOLLA 28.5" Electric Fireplace Insert with 3 Color Flames, Fireplace Heater with Remote Control and Timer, 7 |
| far miss | TR12077 | 1000000 | lexical 신호 약함 | Amazon Basics Wood Platform Bed - Rustic Finish - No Box Spring Needed - Strong Wood Slat Support, King | Sleeplace 14 inch Smart Wood Platform Bed,Natural ,Queen (SP14SF03Q) |
| far miss | TR01735 | 1000000 | 단서 희석 | Final Friday Nautical Shower Curtain Teal Sea Turtles Theme Fabric Beach Bathroom Blue Ocean Decor Sets with G | SD SDLIVING Aviation Blue Nautical Ocean Fabric Shower Curtain,Navy Shower Curtains for Bathroom,Printed Bathr |
| 새로 맞힘 | TR02296 | 3 | - | Adorox (4 Piece Set Square Glass Jars Hinge Lid Rubber Gasket Clear Canisters Food Kitchen Storage (88.72 ml) | (9 Pack) 16 oz, Pint, 500 ml, Glass French Canning Jars with Stainless Steel Wire Bail. Airtight Jar. Hinged l |
| 새로 맞힘 | TR10192 | 1 | - | Corelle Coordinates by Reston Lloyd Chutney Acrylic Juice Glasses, 8-Ounce, Set of 6 | Corelle Coordinates by Reston Lloyd Chutney Acrylic Juice Glasses, 8-Ounce, Set of 6 |
| 새로 틀림 | TR16204 | 13 | 경쟁 상품 우세 | Linon Austin Kitchen Cart, 30.5"W x 18.13"D x 36.25"H, Black | Haotian FKW56-HG,Bar Serving Cart Home Myra Rustic Mobile Kitchen Serving cart,Industrial Vintage Style Wood M |
| 새로 틀림 | TR16833 | 11 | 경쟁 상품 우세 | 12 Oz. (Ounce) Bar Ice Scoop, Dry Bin Scoop, Dry Goods Scoop, Candy Scoop, Spice Scoop, Cast Aluminum | Stainless Steel Ice Scoop 12oz, 11 Inch Medium Metal Food Scoops for Kitchen Party Bar Wedding, Durable & Heav |