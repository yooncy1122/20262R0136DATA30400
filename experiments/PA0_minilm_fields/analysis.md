# PA0_minilm_fields 사후 분석 (holdout)

## 지표

- R@1: 0.39
- R@10: 0.7283
- R@50: 0.9053
- R@100: 0.9529
- R@200: 0.9779
- MRR: 0.5022
- rank_p50: 3.0
- rank_p90: 48.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1453 | 72.8% |
| near miss (11~50위) | 353 | 17.7% |
| mid miss (51~200위) | 145 | 7.3% |
| far miss (200위 밖) | 44 | 2.2% |

## Paired 비교 (기준: E16_fusion)

win 151 / loss 92 / net +59

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.634 | 134 |
| Bedding | 0.607 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.54 | 215 |
| Heating, Cooling & Air Quality | 0.8 | 30 |
| Home Décor Products | 0.799 | 298 |
| Kids' Home Store | 1.0 | 2 |
| Kitchen & Dining | 0.755 | 1164 |
| Pinzon by Amazon | 0.75 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.592 | 49 |
| Vacuums & Floor Care | 0.836 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.675 | 499 |
| Q2 | 0.695 | 499 |
| Q3 | 0.759 | 498 |
| Q4 김 | 0.784 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.682 | 1634 |
| True | 0.939 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.714 | 1506 |
| True | 0.773 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.727 | 1916 |
| True | 0.759 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.76 | 1175 |
| True | 0.683 | 820 |

## Confuser

- n_fail: 542
- top1 같은 store 비율: 0.028
- top1-정답 title 유사도 평균(Jaccard): 0.182
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.592
- 실패 query의 리뷰-정답 overlap 평균: 0.135
- 성공 query의 리뷰-정답 overlap 평균: 0.144

## 자동 태그 (실패 query)

- 변형 상품: 2
- 경쟁 상품 우세: 167
- 메타데이터 부족: 30
- lexical 신호 약함: 90
- 단서 희석: 111
- 기타: 142

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02001 | 2 | - | Delta Children MySize Kids Wood Table and Chair Set (2 Chairs Included) - Ideal for Arts & Crafts, Snack Time, | Delta Children Space Adventure Kids Table and Chair Set |
| 성공 | TR15572 | 7 | - | In-Drawer Knife Block Organizer - Bamboo Wood Drawer Knife Organizer-Protecting Knife Organizer Block Holds Up | Bamboo Knife Block Drawer Organizer Insert In Drawer Knife Holder Storage for Kitchen Hold 14 Knives (Not Incl |
| near miss | TR08726 | 13 | 기타 | YITAHOME Lift Top Coffee Table with Hidden Storage Compartment & 3 Open Shelves, Modern Wood Lift Tabletop Din | Amazon Brand – Rivet Axel Lift Up Storage Wood and Metal Side End Table, Black/Brown |
| near miss | TR08614 | 13 | 메타데이터 부족 | 2 Compartment Microwavable Food Container Sectional Bento Box with Lid - Microwave Safe (10 Pack) | Food Containers With Lids 50 Set Plastic Meal Meal Prep Containers Reusable Salad Lunch Box Leakproof Safe Bpa |
| far miss | TR12077 | 1000000 | lexical 신호 약함 | Amazon Basics Wood Platform Bed - Rustic Finish - No Box Spring Needed - Strong Wood Slat Support, King | Nomad 2 Platform Bed - Full |
| far miss | TR01735 | 1000000 | 단서 희석 | Final Friday Nautical Shower Curtain Teal Sea Turtles Theme Fabric Beach Bathroom Blue Ocean Decor Sets with G | SD SDLIVING Aviation Blue Nautical Ocean Fabric Shower Curtain,Navy Shower Curtains for Bathroom,Printed Bathr |
| 새로 맞힘 | TR02141 | 10 | - | Replacement Vacuum Cleaner Accessories for 1 1/4 inch or 1 3/8 inch Mini Brush Kit for Home Air Vents Corner | Vacuum Attachments for Shop Vac Accessories 1 1/4 inch & 1 3/8 inch Household Cleaning Kit With Adapter（10 Pcs |
| 새로 맞힘 | TR09957 | 10 | - | Shower Curtain Rod White 40-72 Inch, White Tension Shower Curtain Rod No Drill, Adjustable Stainless Steel Rus | Tension Shower Curtain Rod, 17-49 Inch Adjustable Length Spring Tension Shower Rods for Bathroom, Closet, Room |
| 새로 틀림 | TR16067 | 18 | 경쟁 상품 우세 | RENOBICA Roll Up Dish Drying Rack 21" x 16" - Over The Sink for Kitchen Counter, Foldable SUS304 Stainless Ste | Dish Drying Rack Roll Up NO-Slip Silicone-coated and Dishes Drying Holder Stainless Steel with Utensil Holder, |
| 새로 틀림 | TR16756 | 12 | 경쟁 상품 우세 | Marble Ink Texture Fabric Shower Curtain, Mixed Black Gray White Gold Yellow and Brown Design Decorative Showe | Luxury Abstract Fabric Shower Curtain - RoomTalks Modern Black and Gold Marble Art Painting Bathroom Shower Cu |