# E16_s42 사후 분석 (holdout)

## 지표

- R@1: 0.3333
- R@10: 0.6662
- R@50: 0.8782
- R@100: 0.9383
- R@200: 0.9719
- MRR: 0.4456
- rank_p50: 4.0
- rank_p90: 62.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1329 | 66.6% |
| near miss (11~50위) | 423 | 21.2% |
| mid miss (51~200위) | 187 | 9.4% |
| far miss (200위 밖) | 56 | 2.8% |

## Paired 비교 (기준: E06_k1_b_ext)

win 425 / loss 136 / net +289

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.53 | 134 |
| Bedding | 0.571 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.479 | 215 |
| Heating, Cooling & Air Quality | 0.7 | 30 |
| Home Décor Products | 0.755 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.695 | 1164 |
| Pinzon by Amazon | 0.25 | 4 |
| Small Appliance Parts & Accessories | 0.625 | 8 |
| Storage & Organization | 0.551 | 49 |
| Vacuums & Floor Care | 0.764 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.631 | 499 |
| Q2 | 0.649 | 499 |
| Q3 | 0.697 | 498 |
| Q4 김 | 0.687 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.625 | 1634 |
| True | 0.85 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.664 | 1506 |
| True | 0.673 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.666 | 1916 |
| True | 0.671 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.692 | 1175 |
| True | 0.629 | 820 |

## Confuser

- n_fail: 666
- top1 같은 store 비율: 0.027
- top1-정답 title 유사도 평균(Jaccard): 0.177
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.474
- 실패 query의 리뷰-정답 overlap 평균: 0.14
- 성공 query의 리뷰-정답 overlap 평균: 0.143

## 자동 태그 (실패 query)

- 변형 상품: 1
- 경쟁 상품 우세: 144
- 메타데이터 부족: 29
- lexical 신호 약함: 108
- 단서 희석: 147
- 기타: 237

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01966 | 5 | - | Dexas ice•ology Silicone Clear Ice Maker Tray for Crystal Clear Craft Cocktail Ice, 8 Count Cube Tray, 1.375 I | WISPARK Ice Cube Trays for Freezer, Ice Ball Maker Mold with Lid, Bin and Ice Scoop, Stackable Ice Cube Molds  |
| 성공 | TR15814 | 7 | - | [2 Pack] Longzon Watermelon Windmill Cutter Slicer - Stainless Steel Windmill Watermelon Knife Tongs, Fruit Ki | Yueshico Stainless Steel Watermelon Slicer Cutter Knife Corer Fruit Vegetable Tools Kitchen Gadgets with Melon |
| near miss | TR08453 | 41 | 기타 | iDesign York Metal Soap Saver, Holder Tray for Bathroom Counter, Shower, Kitchen, 4" x 5.5" x 1.5", Brushed St | White Enamel Soap Dish with Black Lettering |
| near miss | TR08411 | 29 | 경쟁 상품 우세 | Simple Modern Officially Licensed NHL Tumbler with Flip Lid and Straw Insulated Stainless Steel Cup | Cruiser  | YETI, Tumbler Rambler Straw Lid 30 Ounce |
| far miss | TR12838 | 213 | 경쟁 상품 우세 | Vacuum Sealer Machine , Toyar Automatic Food Sealer Machine for Food Savers w/Starter Kit，4 Seal Modes for Dry | FoodSaver 1-Quart Vacuum Sealer, Bags, 90 Count | BPA-Free, Commercial Grade for Food Storage and Sous Vide &  |
| far miss | TR02225 | 316 | 단서 희석 | LIGHTINHOME Abstract Cat Shower Curtain 60Wx72H Inches Boho Mid Century Modern Leaves Botanical Paw Print Mini | Ambesonne World Map Shower Curtain, Anthique Old World Map in Retro Colors Vintage Nostalgic Design Art Print, |
| 새로 맞힘 | TR02296 | 6 | - | Adorox (4 Piece Set Square Glass Jars Hinge Lid Rubber Gasket Clear Canisters Food Kitchen Storage (88.72 ml) | WHOLE HOUSEWARES | Glass Jars With Airtight Lids | Leak Proof Rubber Gasket | Storage Jars With Hinged Lid for |
| 새로 맞힘 | TR10730 | 3 | - | ZWILLING J.A. Henckels Professional &quotS&quot Flat Tine Carving Fork, 7-inch, Black/Stainless Steel | Zwilling J.A. Henckels Twin Four Star II 7-Piece Knife Set with Block |
| 새로 틀림 | TR13773 | 21 | lexical 신호 약함 | Round Cake Mold/Pastry Ring, S/S, Heavy Gauge. (4" x 1.75") | Fat Daddio's Stainless Steel Square Cake and Pastry Ring, 7 Inch x 2 Inch |
| 새로 틀림 | TR14733 | 19 | 기타 | VEVOR Commercial Chopper w/ 4 Replacement Blades Commercial Vegetable Chopper Stainless Steel French Fry Cutte | Ronco Veg-O-Matic Food Chopper |