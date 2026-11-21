# E13b_hn_e13a 사후 분석 (holdout)

## 지표

- R@1: 0.3464
- R@10: 0.6697
- R@50: 0.8797
- R@100: 0.9363
- R@200: 0.9754
- MRR: 0.4566
- rank_p50: 3.0
- rank_p90: 59.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1336 | 67.0% |
| near miss (11~50위) | 419 | 21.0% |
| mid miss (51~200위) | 191 | 9.6% |
| far miss (200위 밖) | 49 | 2.5% |

## Paired 비교 (기준: E06_k1_b_ext)

win 437 / loss 141 / net +296

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.522 | 134 |
| Bedding | 0.607 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.479 | 215 |
| Heating, Cooling & Air Quality | 0.733 | 30 |
| Home Décor Products | 0.765 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.698 | 1164 |
| Pinzon by Amazon | 0.25 | 4 |
| Small Appliance Parts & Accessories | 0.625 | 8 |
| Storage & Organization | 0.531 | 49 |
| Vacuums & Floor Care | 0.764 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.633 | 499 |
| Q2 | 0.643 | 499 |
| Q3 | 0.705 | 498 |
| Q4 김 | 0.697 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.63 | 1634 |
| True | 0.848 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.668 | 1506 |
| True | 0.675 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.671 | 1916 |
| True | 0.633 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.693 | 1175 |
| True | 0.637 | 820 |

## Confuser

- n_fail: 659
- top1 같은 store 비율: 0.029
- top1-정답 title 유사도 평균(Jaccard): 0.179
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.446
- 실패 query의 리뷰-정답 overlap 평균: 0.14
- 성공 query의 리뷰-정답 overlap 평균: 0.143

## 자동 태그 (실패 query)

- 변형 상품: 2
- 경쟁 상품 우세: 132
- 메타데이터 부족: 26
- lexical 신호 약함: 106
- 단서 희석: 146
- 기타: 247

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01966 | 2 | - | Dexas ice•ology Silicone Clear Ice Maker Tray for Crystal Clear Craft Cocktail Ice, 8 Count Cube Tray, 1.375 I | SMART&COOL Clear Ice Cube Maker | Crystal Clear Ice Cube Mold | 2 Square Ice Cubes Tray | Ice Tongs Included |
| 성공 | TR15814 | 6 | - | [2 Pack] Longzon Watermelon Windmill Cutter Slicer - Stainless Steel Windmill Watermelon Knife Tongs, Fruit Ki | Tbwisher Watermelon Slicer Cutter Knife Corer Fruit Vegetable Tools Stainless Steel Kitchen Gadgets (1 pack) |
| near miss | TR08404 | 16 | lexical 신호 약함 | Mi Zone Katelyn Comforter Set Twin/Twin XL Size - Purple, Black, Damask – 3 Piece Bed Sets – Peach Skin Fabric | Riverbrook Home Juvenile Bedding Comforter Set, Twin, Soccer League - Blue/White, 3-Piece Set |
| near miss | TR08372 | 26 | 기타 | Autumn Alley Glass & Black Farmhouse Soap Dispenser Set for Hand Wash, Lotion, Dish Soap – Rust-Proof Liquid S | Soap Dispenser, 12oz Square Glass Pump Bottle for for Bathroom, Bedroom, and Kitchen, Refillable Dispenser for |
| far miss | TR13648 | 343 | 단서 희석 | BELLEZE Mid-Century Modern Desk Chair, Contemporary Office Bentwood Style Wingback Seating, Minimalist Adjusta | OFM ESS Collection Upholstered Armless Swivel Task Chair, 22.75in. D x 24.50in. W x 34in. - 39in. H, Black |
| far miss | TR03244 | 236 | lexical 신호 약함 | Bottle Cap BSKT1 Wide Wire Basket with Screws, 9-Inch | CVHOMEDECO. Country Rustic Antique Vintage Gifts Metal Barn Star Wall/Door Decor, 5-1/2 Inch, Set of 6. (Matt  |
| 새로 맞힘 | TR02384 | 5 | - | Taylor 30lb High Capacity, Ultra Precise Digital Kitchen Scale | Food Scale Kitchen Digital Scale with Blue Backlit LCD Range From 0.04oz (1g) to 11lbs(5000g) in Elegant Black |
| 새로 맞힘 | TR10355 | 7 | - | MIER Dual Compartment Cooler Bag Tote Adult Insulated Lunch Bag for Men Women, Leakproof Soft Cooler for Kayak | MIER Large Adult Insulated Lunch Bags for Men Women Big Soft Cooler with Removable Liner for Work Travel Picni |
| 새로 틀림 | TR13663 | 26 | 기타 | shfhesive Adhesive Bathroom Shower Shelves(2 Pack), SUS304 Stainless Steel Rustproof Shower Caddy Shower Racks | DUNCHATY Corner Shower Caddy, 3 Pack Shower Organizer Corner Shelf Adhesive Shower Rack Stainless Steel Bathro |
| 새로 틀림 | TR14151 | 20 | 단서 희석 | Great Grandma Tumbler 30oz, Best Great Grandma Mugs Coffee, Great Grandma Birthday Gifts For Great Grandma Fro | Colorful PoPo Cute Small Stainless Steel Mom and Kids Tumbler, Stackable Toddler Smoothie Cup with Lid and Sil |