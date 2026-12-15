# PB_msmarco_electra 사후 분석 (holdout)

## 지표

- R@1: 0.407
- R@10: 0.7439
- R@50: 0.9053
- R@100: 0.9529
- R@200: 0.9779
- MRR: 0.5208
- rank_p50: 2.0
- rank_p90: 47.600000000000136
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1484 | 74.4% |
| near miss (11~50위) | 322 | 16.1% |
| mid miss (51~200위) | 145 | 7.3% |
| far miss (200위 밖) | 44 | 2.2% |

## Paired 비교 (기준: E16_fusion)

win 124 / loss 34 / net +90

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.604 | 134 |
| Bedding | 0.679 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.567 | 215 |
| Heating, Cooling & Air Quality | 0.8 | 30 |
| Home Décor Products | 0.829 | 298 |
| Kids' Home Store | 1.0 | 2 |
| Kitchen & Dining | 0.77 | 1164 |
| Pinzon by Amazon | 0.75 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.633 | 49 |
| Vacuums & Floor Care | 0.818 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.685 | 499 |
| Q2 | 0.703 | 499 |
| Q3 | 0.771 | 498 |
| Q4 김 | 0.816 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.701 | 1634 |
| True | 0.939 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.732 | 1506 |
| True | 0.781 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.742 | 1916 |
| True | 0.797 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.767 | 1175 |
| True | 0.711 | 820 |

## Confuser

- n_fail: 511
- top1 같은 store 비율: 0.029
- top1-정답 title 유사도 평균(Jaccard): 0.186
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.558
- 실패 query의 리뷰-정답 overlap 평균: 0.137
- 성공 query의 리뷰-정답 overlap 평균: 0.143

## 자동 태그 (실패 query)

- 변형 상품: 2
- 경쟁 상품 우세: 145
- 메타데이터 부족: 24
- lexical 신호 약함: 82
- 단서 희석: 114
- 기타: 144

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02068 | 6 | - | Cookie Press Kit - Plastic Cookie Gun Set with 12 Discs and 6 Icing Tips - by SveBake - 30% OFF on Mother's Da | OXO Cookie Press with Storage Box, Clear |
| 성공 | TR15747 | 2 | - | Heavy Cheese Slicer Plane with Adjustable Roller | Cheese Slicer With Adjustable Thickness - Wire Cheese Slicer For Mozzarella Cheese, Cheddar Cheese, Gouda Chee |
| near miss | TR08606 | 37 | 단서 희석 | Konsait 50Pack Cake Stencil Templates Decoration, Reusable Cake Cookies Baking Painting Journal Mold Tools, De | The Crafters Workshop Cookie Stencils for Decorating or Airbrush, Food Safe Reusable Templates for Cakes, Cupc |
| near miss | TR08453 | 48 | 기타 | iDesign York Metal Soap Saver, Holder Tray for Bathroom Counter, Shower, Kitchen, 4" x 5.5" x 1.5", Brushed St | White Enamel Soap Dish with Black Lettering |
| far miss | TR12077 | 1000000 | lexical 신호 약함 | Amazon Basics Wood Platform Bed - Rustic Finish - No Box Spring Needed - Strong Wood Slat Support, King | Casper Sleep Box Spring Foundation for California King Mattress |
| far miss | TR01735 | 1000000 | 단서 희석 | Final Friday Nautical Shower Curtain Teal Sea Turtles Theme Fabric Beach Bathroom Blue Ocean Decor Sets with G | SD SDLIVING Aviation Blue Nautical Ocean Fabric Shower Curtain,Navy Shower Curtains for Bathroom,Printed Bathr |
| 새로 맞힘 | TR02272 | 7 | - | XUFLY 4Pcs 11x11 Real Glass Wood Frame Black with 2x Mat Matted Fit Pictures Photo 8x8 4x4 Desktop Stand or Wa | Golden State Art, 12x16 Frame, Picture Frames for Wall Display 8x12 Photo/Poster, Picture Painting/Print, Wedd |
| 새로 맞힘 | TR10192 | 8 | - | Corelle Coordinates by Reston Lloyd Chutney Acrylic Juice Glasses, 8-Ounce, Set of 6 | Youngever 9 Pack 9-ounce Plastic Drinking Tumblers, Plastic Glasses, Reusable Plastic Cups, Unbreakable Glasse |
| 새로 틀림 | TR14087 | 12 | 경쟁 상품 우세 | Annaklin Roll Up Dish Drying Rack for Sink Corner, Triangle Heavy Duty Heat Resistant Over The Sink Drying Rac | Roll Up Dish Drying Rack - Large Silicone Dish Drying Rack Over The Sink Kitchen (20.5" x 13") - Foldable Farm |
| 새로 틀림 | TR15648 | 12 | 메타데이터 부족 | Blue Sky Furniture Bar Height Event Table 32" #590449 | Ming's Mark TA-8103 35 X 25 X 27 Two Bench Aluminum Folding Table |