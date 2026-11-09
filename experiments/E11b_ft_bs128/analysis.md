# E11b_ft_bs128 사후 분석 (holdout)

## 지표

- R@1: 0.2797
- R@10: 0.601
- R@50: 0.8321
- R@100: 0.9123
- R@200: 0.9609
- MRR: 0.3864
- rank_p50: 6.0
- rank_p90: 89.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1199 | 60.1% |
| near miss (11~50위) | 461 | 23.1% |
| mid miss (51~200위) | 257 | 12.9% |
| far miss (200위 밖) | 78 | 3.9% |

## Paired 비교 (기준: E06_k1_b_ext)

win 361 / loss 202 / net +159

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.522 | 134 |
| Bedding | 0.607 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.4 | 215 |
| Heating, Cooling & Air Quality | 0.567 | 30 |
| Home Décor Products | 0.671 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.621 | 1164 |
| Pinzon by Amazon | 0.5 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.551 | 49 |
| Vacuums & Floor Care | 0.764 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.617 | 499 |
| Q2 | 0.629 | 499 |
| Q3 | 0.59 | 498 |
| Q4 김 | 0.567 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.577 | 1634 |
| True | 0.709 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.604 | 1506 |
| True | 0.591 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.601 | 1916 |
| True | 0.608 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.621 | 1175 |
| True | 0.572 | 820 |

## Confuser

- n_fail: 796
- top1 같은 store 비율: 0.029
- top1-정답 title 유사도 평균(Jaccard): 0.168
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.472
- 실패 query의 리뷰-정답 overlap 평균: 0.134
- 성공 query의 리뷰-정답 overlap 평균: 0.147

## 자동 태그 (실패 query)

- 변형 상품: 1
- 경쟁 상품 우세: 173
- 메타데이터 부족: 43
- lexical 신호 약함: 140
- 단서 희석: 174
- 기타: 265

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01875 | 5 | - | Liberty Tabletop Celtic 45pc Flatware Set Service for 8 Silverware MADE IN USA | Liberty Tabletop Celtic 20pc Flatware Set Service for 4 Silverware MADE IN USA |
| 성공 | TR15797 | 10 | - | MINI-FACTORY 20-Piece PREMIUM Stainless Steel Fork For Fruit/Appetizer/Dessert Cocktail Forks | Bamboo Forks 3.5 Inches Disposable Mini Food Picks Double Prong Fruit Cocktail Forks Blunt-end Forks for Appet |
| near miss | TR08412 | 41 | 기타 | Tangkula Recessed Electric Fireplace, 26 Inch Fireplace with Adjustable Flame Brightness, LED Screen & Remote  | Electric Fireplace, 60 inch Recessed Wall Mounted Fire Place Heater with Remote Control Timer LED Adjustable F |
| near miss | TR08390 | 23 | 기타 | Holymood Index Cutting Board Set with Holder, Color Coded Chopping Boards for Kitchen, Dishwasher Safe, 14 x 9 | Epicurean Prep Series Nonslip Cutting Boards, Set of 2, Natural, 13" X 8.5" and 9.5" X 6.5" |
| far miss | TR13205 | 768 | 단서 희석 | DDF iohEF Fillet Knife 7 Inch Boning Knife High Carbon Stainless Steel Professional Fish Knife with Anti-slip  | ZWILLING J.A. Henckels Five-Star 3" Vegetable Knife |
| far miss | TR02225 | 342 | 단서 희석 | LIGHTINHOME Abstract Cat Shower Curtain 60Wx72H Inches Boho Mid Century Modern Leaves Botanical Paw Print Mini | Ambesonne World Map Shower Curtain, Anthique Old World Map in Retro Colors Vintage Nostalgic Design Art Print, |
| 새로 맞힘 | TR01864 | 5 | - | Yopay 3 Pack Glass Containers Jars with Bamboo Lids, Airtight Sealed Clear Canisters Kitchen Food Storage Cont | SAIOOL Glass Jars with Airtight Lid [Set of 4] ,Kitchen Canisters, Borosilicate Glass Storage Containers,Retro |
| 새로 맞힘 | TR10431 | 2 | - | PJ Wood 24-Inch Round Seat Kitchen Counter Height Stool - Natural, Set of 2 | Winsome 24-Inch Square Leg Counter Stool, Black, Set of 2 |
| 새로 틀림 | TR14307 | 13 | 경쟁 상품 우세 | Rite Lite Textured "Tree of Life" Hanukkah Menorah Aluminum finish - 10.75" h Chanukah Menorah | Rite Lite Classic Chanukah Menorah with Hammered Accents with Black & Silver - Hanukah Menorah (Blue & Silver) |
| 새로 틀림 | TR14991 | 22 | 기타 | Peugeot Chateauneuf U'Select 9.5 Inch Pepper Mill, Black Matte | Trudeau Professional Pepper Mill, 6", Stainless Steel |