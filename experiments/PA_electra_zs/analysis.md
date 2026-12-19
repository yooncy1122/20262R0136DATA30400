# PA_electra_zs 사후 분석 (holdout)

## 지표

- R@1: 0.3584
- R@10: 0.7018
- R@50: 0.9053
- R@100: 0.9529
- R@200: 0.9779
- MRR: 0.4762
- rank_p50: 3.0
- rank_p90: 47.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1400 | 70.2% |
| near miss (11~50위) | 406 | 20.3% |
| mid miss (51~200위) | 145 | 7.3% |
| far miss (200위 밖) | 44 | 2.2% |

## Paired 비교 (기준: E16_fusion)

win 36 / loss 30 / net +6

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.604 | 134 |
| Bedding | 0.5 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.516 | 215 |
| Heating, Cooling & Air Quality | 0.8 | 30 |
| Home Décor Products | 0.772 | 298 |
| Kids' Home Store | 1.0 | 2 |
| Kitchen & Dining | 0.732 | 1164 |
| Pinzon by Amazon | 0.5 | 4 |
| Small Appliance Parts & Accessories | 0.625 | 8 |
| Storage & Organization | 0.531 | 49 |
| Vacuums & Floor Care | 0.818 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.647 | 499 |
| Q2 | 0.667 | 499 |
| Q3 | 0.729 | 498 |
| Q4 김 | 0.764 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.659 | 1634 |
| True | 0.895 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.692 | 1506 |
| True | 0.732 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.701 | 1916 |
| True | 0.709 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.715 | 1175 |
| True | 0.683 | 820 |

## Confuser

- n_fail: 595
- top1 같은 store 비율: 0.032
- top1-정답 title 유사도 평균(Jaccard): 0.189
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.58
- 실패 query의 리뷰-정답 overlap 평균: 0.137
- 성공 query의 리뷰-정답 overlap 평균: 0.144

## 자동 태그 (실패 query)

- 변형 상품: 0
- 경쟁 상품 우세: 171
- 메타데이터 부족: 28
- lexical 신호 약함: 104
- 단서 희석: 127
- 기타: 165

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02065 | 6 | - | YIUNEPA Insulated Food Jar For Adult with Foldable Spoon, 16oz Food Thermos, Thermos Hot Food Containers for L | CocoMeiwei Thermos for Hot Food Kids, Insulated Container for Cold Drinks 8 oz, Stainless Steel Wide Mouth Lun |
| 성공 | TR15797 | 1 | - | MINI-FACTORY 20-Piece PREMIUM Stainless Steel Fork For Fruit/Appetizer/Dessert Cocktail Forks | MINI-FACTORY 20-Piece PREMIUM Stainless Steel Fork For Fruit/Appetizer/Dessert Cocktail Forks |
| near miss | TR08608 | 13 | 메타데이터 부족 | HIC 12512 Joie Meow Silicone Spatula | Cat Spoon,Cute Cat spoon,Coffee Spoon,Tea spoon,Cat Spoon Cute Spoon Stainless Steel Cat Kitten Coffee/Dessert |
| near miss | TR08453 | 50 | 기타 | iDesign York Metal Soap Saver, Holder Tray for Bathroom Counter, Shower, Kitchen, 4" x 5.5" x 1.5", Brushed St | White Enamel Soap Dish with Black Lettering |
| far miss | TR12077 | 1000000 | lexical 신호 약함 | Amazon Basics Wood Platform Bed - Rustic Finish - No Box Spring Needed - Strong Wood Slat Support, King | Mantua Premium Platform Bed Base in Silver, Replaces Box Spring and Bed Frame |
| far miss | TR01735 | 1000000 | 단서 희석 | Final Friday Nautical Shower Curtain Teal Sea Turtles Theme Fabric Beach Bathroom Blue Ocean Decor Sets with G | Laura Ashley - Blue Scattered Butterflies PEVA Shower Curtain, Elegant Bathroom Décor, Measures 70" x 72", Wat |
| 새로 맞힘 | TR03976 | 9 | - | YUICHH Wood Stove Fan, 6-Blade Wood Stove Fan Heat Powered Fireplace Fan, Upgrade Kernel Fireplace Fan Non Ele | VODA 4-Blade Heat Powered Stove Fan for Wood/Log Burner/Fireplace increases 80% more warm air than 2 blade fan |
| 새로 맞힘 | TR10622 | 8 | - | Uamector Large Dish Drying Rack, 2 Tier Stainless Steel Dish Racks with Drainage and Utensil Holder, Drying Ra | J&V TEXTILES Collapsible Plastic Dish Drying Rack - Drain Water Directly into The Sink, Room for Eight Large P |
| 새로 틀림 | TR14182 | 12 | lexical 신호 약함 | Umbra Beleaf Paper Towel Holder | Amazon Basics Easy Tear Stand-up Paper Towel Holder - 13.5 Inches, Black |
| 새로 틀림 | TR14849 | 17 | 기타 | CHULUX Single Serve Coffee Maker,One Button Operation with Auto Shut-Off for Coffee and Tea with 5 to 12 Ounce | CHULUX Single Pod Coffee Maker Machine,Ground Coffee,Small and Big Cup Buttons with Indicator Light,Large Visi |