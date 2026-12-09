# R1_zs_minilm 사후 분석 (holdout)

## 지표

- R@1: 0.3574
- R@10: 0.7003
- R@50: 0.9053
- R@100: 0.9529
- R@200: 0.9779
- MRR: 0.4763
- rank_p50: 3.0
- rank_p90: 48.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1397 | 70.0% |
| near miss (11~50위) | 409 | 20.5% |
| mid miss (51~200위) | 145 | 7.3% |
| far miss (200위 밖) | 44 | 2.2% |

## Paired 비교 (기준: E16_fusion)

win 31 / loss 28 / net +3

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.604 | 134 |
| Bedding | 0.536 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.507 | 215 |
| Heating, Cooling & Air Quality | 0.767 | 30 |
| Home Décor Products | 0.762 | 298 |
| Kids' Home Store | 0.0 | 2 |
| Kitchen & Dining | 0.735 | 1164 |
| Pinzon by Amazon | 0.5 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.49 | 49 |
| Vacuums & Floor Care | 0.855 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.637 | 499 |
| Q2 | 0.671 | 499 |
| Q3 | 0.737 | 498 |
| Q4 김 | 0.756 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.66 | 1634 |
| True | 0.881 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.688 | 1506 |
| True | 0.738 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.7 | 1916 |
| True | 0.709 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.716 | 1175 |
| True | 0.678 | 820 |

## Confuser

- n_fail: 598
- top1 같은 store 비율: 0.03
- top1-정답 title 유사도 평균(Jaccard): 0.186
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.61
- 실패 query의 리뷰-정답 overlap 평균: 0.136
- 성공 query의 리뷰-정답 overlap 평균: 0.145

## 자동 태그 (실패 query)

- 변형 상품: 1
- 경쟁 상품 우세: 175
- 메타데이터 부족: 30
- lexical 신호 약함: 109
- 단서 희석: 124
- 기타: 159

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02091 | 1 | - | 3D Decorative Refrigerator Magnets,Fun and Cute Fridge Magnets with Anime Stickers for Decoration,Class Teachi | 3D Decorative Refrigerator Magnets,Fun and Cute Fridge Magnets with Anime Stickers for Decoration,Class Teachi |
| 성공 | TR15799 | 1 | - | Nantucket Seafood Nautical Seafood Butter Warmer Cups, Set of 2, White | Nantucket Seafood Nautical Seafood Butter Warmer Cups, Set of 2, White |
| near miss | TR08608 | 16 | 메타데이터 부족 | HIC 12512 Joie Meow Silicone Spatula | Cute Cats Silicone Mold, Runloo Cats Cake decoration tool, chocolate mold, fondant mold Candy silicone mold |
| near miss | TR08541 | 12 | 경쟁 상품 우세 | SLAIR Can Crusher, Pneumatic Cylinder Can Crusher for Soda Beer Eco-friendly Recycling Tool (Black) | BEAMNOVA Pneumatic Can Crusher for Recycling 12oz 16oz Aluminum Cans Countertop Air Powered Heavy Duty Industr |
| far miss | TR12077 | 1000000 | lexical 신호 약함 | Amazon Basics Wood Platform Bed - Rustic Finish - No Box Spring Needed - Strong Wood Slat Support, King | Mantua Premium Platform Bed Base in Silver, Replaces Box Spring and Bed Frame |
| far miss | TR01735 | 1000000 | 단서 희석 | Final Friday Nautical Shower Curtain Teal Sea Turtles Theme Fabric Beach Bathroom Blue Ocean Decor Sets with G | SD SDLIVING Aviation Blue Nautical Ocean Fabric Shower Curtain,Navy Shower Curtains for Bathroom,Printed Bathr |
| 새로 맞힘 | TR04485 | 7 | - | Disposable Aluminum 5" Tart Pan/individual Pie Pan/Pot Pie Pan #501 (50) | LOYUDEQIU 4 Inch Aluminum Foil Mini Pie Pans 50Pcs - Disposable Small Mini Pie Tins Pot Pie Tins For Bakeries, |
| 새로 맞힘 | TR10785 | 7 | - | WaxonWare 11 Inch Ceramic Nonstick Frying Pan/Nonstick Skillet, Large Anti-Warp Non-Toxic PTFE PFOA Free Grani | Made In Cookware - 12" Non Stick Frying Pan (Graphite) - Made Without PFOA - 5 Ply Stainless Clad Nonstick - P |
| 새로 틀림 | TR14027 | 12 | 경쟁 상품 우세 | Benzoyl Wine Glass Storage, Holds 12 Red or White Stemware Wine Glasses Storage Box with Lid and Handle, Delux | homyfort China Storage Containers Box Set for Dinnerware,Hard Shell and Stackable Dishes Stemware Storage Box  |
| 새로 틀림 | TR14581 | 14 | 기타 | InterDesign Axis Kitchen Dish Drainer Rack for Drying Glasses, Silverware, Bowls, Plates - Satin/Clear | InterDesign Rain Kitchen Sink Suction Holder for Sponges, Scrubbers, Soap - Clear |