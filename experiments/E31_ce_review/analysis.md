# E31_ce_review 사후 분석 (holdout)

## 지표

- R@1: 0.388
- R@10: 0.7253
- R@50: 0.9008
- R@100: 0.9484
- R@200: 0.9759
- MRR: 0.5006
- rank_p50: 2.0
- rank_p90: 48.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1447 | 72.5% |
| near miss (11~50위) | 350 | 17.5% |
| mid miss (51~200위) | 150 | 7.5% |
| far miss (200위 밖) | 48 | 2.4% |

## Paired 비교 (기준: E14_fusion)

win 70 / loss 34 / net +36

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.612 | 134 |
| Bedding | 0.643 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.544 | 215 |
| Heating, Cooling & Air Quality | 0.8 | 30 |
| Home Décor Products | 0.802 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.75 | 1164 |
| Pinzon by Amazon | 0.5 | 4 |
| Small Appliance Parts & Accessories | 0.875 | 8 |
| Storage & Organization | 0.592 | 49 |
| Vacuums & Floor Care | 0.855 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.659 | 499 |
| Q2 | 0.707 | 499 |
| Q3 | 0.757 | 498 |
| Q4 김 | 0.778 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.683 | 1634 |
| True | 0.917 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.715 | 1506 |
| True | 0.757 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.725 | 1916 |
| True | 0.734 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.749 | 1175 |
| True | 0.691 | 820 |

## Confuser

- n_fail: 548
- top1 같은 store 비율: 0.024
- top1-정답 title 유사도 평균(Jaccard): 0.187
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.562
- 실패 query의 리뷰-정답 overlap 평균: 0.136
- 성공 query의 리뷰-정답 overlap 평균: 0.144

## 자동 태그 (실패 query)

- 변형 상품: 0
- 경쟁 상품 우세: 150
- 메타데이터 부족: 27
- lexical 신호 약함: 90
- 단서 희석: 124
- 기타: 157

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02091 | 1 | - | 3D Decorative Refrigerator Magnets,Fun and Cute Fridge Magnets with Anime Stickers for Decoration,Class Teachi | 3D Decorative Refrigerator Magnets,Fun and Cute Fridge Magnets with Anime Stickers for Decoration,Class Teachi |
| 성공 | TR15754 | 1 | - | TOPDesign Bride to Be Tote Bag, Canvas Bride Shoulder Bag with Zipper, Bachelorette Engagament Bridal Shower W | TOPDesign Bride to Be Tote Bag, Canvas Bride Shoulder Bag with Zipper, Bachelorette Engagament Bridal Shower W |
| near miss | TR08155 | 29 | 단서 희석 | Garlic Press Stainless Steel, Garlic Mincer Chopper & Peeler Set - Professional Detachable Garlic Crusher and  | Ikea Koncis Garlic Press, Stainless Steel |
| near miss | TR08139 | 28 | 경쟁 상품 우세 | 48 Pieces Nordic Style Fridge Magnets Office Kitchen Whiteboard Refrigerator Magnets 3D Round Magnets Decor fo | DARUITE Fridge Magnet, 50pcs Refrigerator Magnets, Small Magnets for Whiteboard, Cute Decorative Magnets, Roun |
| far miss | TR13648 | 1000000 | 단서 희석 | BELLEZE Mid-Century Modern Desk Chair, Contemporary Office Bentwood Style Wingback Seating, Minimalist Adjusta | OFM ESS Collection Upholstered Armless Swivel Task Chair, 22.75in. D x 24.50in. W x 34in. - 39in. H, Black |
| far miss | TR02317 | 1000000 | 단서 희석 | Park Designs Sturbridge Patch Lined Triple Point Valance - Wine | CVHOMEDECO. Country Rustic Antique Vintage Gifts Metal Barn Star Wall/Door Decor, 8-Inch, Set of 3. (Burgundy) |
| 새로 맞힘 | TR02818 | 6 | - | Arrange A Space Arrrange a Space RCMSY Best 40" Single Shelf/Hang Rod Kit Maple Closet System | Heavy Duty Closet Shelf and Rod Brackets (White, 3 pack) |
| 새로 맞힘 | TR12519 | 6 | - | Deiss PRO Citrus Zester & Cheese Grater — Parmesan Cheese Lemon, Ginger, Garlic, Nutmeg, Chocolate, Vegetables | Citrus Lemon Zester, Cheese Grater Stainless Steel for Parmesan, Chocolate, Fruits, Ginger, Garlic, Veggies, F |
| 새로 틀림 | TR13773 | 13 | lexical 신호 약함 | Round Cake Mold/Pastry Ring, S/S, Heavy Gauge. (4" x 1.75") | Fat Daddio's Round Cake & Pastry Ring Stainless Steel, 2.75 x 3 Inch, Silver |
| 새로 틀림 | TR15168 | 13 | 기타 | Gorgeous Home LinenVarious of Colors & Sizes 1 PC #92, Solid Insulated Foam Backing Lined Blackout Hotel Quali | WUBODTI Christmas Red Lace Valance Kitchen Curtains Winter Decoration Sheer Maple Leaf Window Valances for Bed |