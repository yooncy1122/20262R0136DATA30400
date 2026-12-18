# LA_pointwise 사후 분석 (holdout)

## 지표

- R@1: 0.3945
- R@10: 0.7283
- R@50: 0.9053
- R@100: 0.9529
- R@200: 0.9779
- MRR: 0.508
- rank_p50: 2.0
- rank_p90: 47.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1453 | 72.8% |
| near miss (11~50위) | 353 | 17.7% |
| mid miss (51~200위) | 145 | 7.3% |
| far miss (200위 밖) | 44 | 2.2% |

## Paired 비교 (기준: E16_fusion)

win 111 / loss 52 / net +59

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.597 | 134 |
| Bedding | 0.536 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.549 | 215 |
| Heating, Cooling & Air Quality | 0.8 | 30 |
| Home Décor Products | 0.809 | 298 |
| Kids' Home Store | 1.0 | 2 |
| Kitchen & Dining | 0.757 | 1164 |
| Pinzon by Amazon | 0.75 | 4 |
| Small Appliance Parts & Accessories | 0.625 | 8 |
| Storage & Organization | 0.612 | 49 |
| Vacuums & Floor Care | 0.836 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.665 | 499 |
| Q2 | 0.695 | 499 |
| Q3 | 0.757 | 498 |
| Q4 김 | 0.796 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.682 | 1634 |
| True | 0.936 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.715 | 1506 |
| True | 0.769 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.727 | 1916 |
| True | 0.772 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.754 | 1175 |
| True | 0.691 | 820 |

## Confuser

- n_fail: 542
- top1 같은 store 비율: 0.028
- top1-정답 title 유사도 평균(Jaccard): 0.188
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.583
- 실패 query의 리뷰-정답 overlap 평균: 0.139
- 성공 query의 리뷰-정답 overlap 평균: 0.143

## 자동 태그 (실패 query)

- 변형 상품: 2
- 경쟁 상품 우세: 162
- 메타데이터 부족: 27
- lexical 신호 약함: 86
- 단서 희석: 111
- 기타: 154

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02055 | 1 | - | iCustomRug Anti Fatigue Kitchen Mat with Durable textalene Surface, for Comfort While Standing in Kitchen, Bat | iCustomRug Anti Fatigue Kitchen Mat with Durable textalene Surface, for Comfort While Standing in Kitchen, Bat |
| 성공 | TR15786 | 1 | - | Purtribe Water Bottle Cleaning Scrubbing Brush, Stainless Steel Bottle Brush, Compatible with Sport Bottles, T | Purtribe Water Bottle Cleaning Scrubbing Brush, Stainless Steel Bottle Brush, Compatible with Sport Bottles, T |
| near miss | TR08357 | 16 | 기타 | Bamboo Salt and Pepper Box, Divided Salt Cellar with Swivel Lid and Spoon, Salt Storage Box with Magnetic Lid  | Forked Up Art S01 Spoon Salt and Pepper Stand Table Topper |
| near miss | TR08297 | 21 | 단서 희석 | 6 Pack Chef Fridge Magnet Refrigerator Magnets, Italian French Chef Figurine Statue Home Kitchen Restaurant De | Feadem 10pcs Fridge Magnets Set, 3D Resin Magnet Refrigerator Stickers, Cute Food Shaped Magnets Home Refriger |
| far miss | TR12077 | 1000000 | lexical 신호 약함 | Amazon Basics Wood Platform Bed - Rustic Finish - No Box Spring Needed - Strong Wood Slat Support, King | ANBLIZE Bed Frame Full Size with Heavy Duty Steel Slat,High Platform Metal Bed Frames,9-Leg Support 14 Inch Be |
| far miss | TR01735 | 1000000 | 단서 희석 | Final Friday Nautical Shower Curtain Teal Sea Turtles Theme Fabric Beach Bathroom Blue Ocean Decor Sets with G | SD SDLIVING Aviation Blue Nautical Ocean Fabric Shower Curtain,Navy Shower Curtains for Bathroom,Printed Bathr |
| 새로 맞힘 | TR02268 | 8 | - | COTTON CRAFT - Wooden Decorative Serving Tray - Distressed silver finish - Size: 17 x 13 x 2.5 Inches - Intric | Deco 79 Teak Wood Handmade Live Edge Tray, 27" x 6" x 3", Brown |
| 새로 맞힘 | TR10785 | 5 | - | WaxonWare 11 Inch Ceramic Nonstick Frying Pan/Nonstick Skillet, Large Anti-Warp Non-Toxic PTFE PFOA Free Grani | Made In Cookware - 12" Non Stick Frying Pan (Graphite) - Made Without PFOA - 5 Ply Stainless Clad Nonstick - P |
| 새로 틀림 | TR14581 | 12 | 기타 | InterDesign Axis Kitchen Dish Drainer Rack for Drying Glasses, Silverware, Bowls, Plates - Satin/Clear | InterDesign Rain Kitchen Sink Suction Holder for Sponges, Scrubbers, Soap - Clear |
| 새로 틀림 | TR15417 | 13 | 경쟁 상품 우세 | MORCART Inspirational Magnets for Fridge Cute Butterfly Motivational Quote Refrigerator Magnets Decorative for | Fridge Magnet, Push Pin Magnets for Whiteboard, 50 Pcs Refrigerator Magnets Fridge, Strong Magnets for whitebo |