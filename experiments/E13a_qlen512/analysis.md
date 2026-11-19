# E13a_qlen512 사후 분석 (holdout)

## 지표

- R@1: 0.2982
- R@10: 0.6471
- R@50: 0.8717
- R@100: 0.9308
- R@200: 0.9744
- MRR: 0.4151
- rank_p50: 4.0
- rank_p90: 65.60000000000014
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1291 | 64.7% |
| near miss (11~50위) | 448 | 22.5% |
| mid miss (51~200위) | 205 | 10.3% |
| far miss (200위 밖) | 51 | 2.6% |

## Paired 비교 (기준: E06_k1_b_ext)

win 396 / loss 145 / net +251

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.493 | 134 |
| Bedding | 0.571 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.54 | 215 |
| Heating, Cooling & Air Quality | 0.633 | 30 |
| Home Décor Products | 0.705 | 298 |
| Kids' Home Store | 0.0 | 2 |
| Kitchen & Dining | 0.671 | 1164 |
| Pinzon by Amazon | 0.5 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.49 | 49 |
| Vacuums & Floor Care | 0.782 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.615 | 499 |
| Q2 | 0.643 | 499 |
| Q3 | 0.671 | 498 |
| Q4 김 | 0.659 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.612 | 1634 |
| True | 0.806 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.649 | 1506 |
| True | 0.642 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.648 | 1916 |
| True | 0.633 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.668 | 1175 |
| True | 0.617 | 820 |

## Confuser

- n_fail: 704
- top1 같은 store 비율: 0.027
- top1-정답 title 유사도 평균(Jaccard): 0.176
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.523
- 실패 query의 리뷰-정답 overlap 평균: 0.135
- 성공 query의 리뷰-정답 overlap 평균: 0.145

## 자동 태그 (실패 query)

- 변형 상품: 1
- 경쟁 상품 우세: 175
- 메타데이터 부족: 34
- lexical 신호 약함: 118
- 단서 희석: 158
- 기타: 218

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01926 | 2 | - | DriftAway Tree Branch Linen Blend Abstract Ink Printing Lined Thermal Insulated Window Curtain Valance Rod Poc | Achim Home Furnishings Tattersall Tuck Valance with Buttons 58x14 - Grey |
| 성공 | TR15754 | 3 | - | TOPDesign Bride to Be Tote Bag, Canvas Bride Shoulder Bag with Zipper, Bachelorette Engagament Bridal Shower W | TOPDesign Initial Canvas Tote Bag, Personalized Present Bag, Suitable for Wedding, Birthday, Beach, Holiday, i |
| near miss | TR08682 | 49 | 기타 | SogesPower Free Standing Shoe Racks 5-Tier Wooden Shoe Rack 29.5 inches Shoe Organizer with Flip Top Shoe Stor | Tagway Home Shoe Cabinet with Storage Drawer in White Finish |
| near miss | TR08606 | 34 | 단서 희석 | Konsait 50Pack Cake Stencil Templates Decoration, Reusable Cake Cookies Baking Painting Journal Mold Tools, De | 16 Pieces Cookie Texture Stencils for Icing Cookie Decorating Stencils Holder Frame Small Sugar Cookie Stencil |
| far miss | TR11500 | 341 | 단서 희석 | AIR&TREE Kitchen Cupboard Organization Drawer Organizer, Pegboard Tray for Dish Rack, Kitchen Organizer Plate  | OXO Good Grips Large Peg Dish Rack |
| far miss | TR02225 | 293 | 단서 희석 | LIGHTINHOME Abstract Cat Shower Curtain 60Wx72H Inches Boho Mid Century Modern Leaves Botanical Paw Print Mini | Ambesonne World Map Shower Curtain, Anthique Old World Map in Retro Colors Vintage Nostalgic Design Art Print, |
| 새로 맞힘 | TR02266 | 1 | - | Kipokalor Beer Bottle Cap Black Catcher - Stainless Steel (Black Catcher) | Kipokalor Beer Bottle Cap Black Catcher - Stainless Steel (Black Catcher) |
| 새로 맞힘 | TR10628 | 6 | - | GOHD Valarie Fancy Window Valance. 54 x 18. Taffeta Fabric with Soft Satin Swag. Add Some Royal luxruy Accent  | Central Park White Solid Waterfall Valance Window Curtain Linen Texture Rod Pocket with Tassel Accessories for |
| 새로 틀림 | TR14242 | 28 | 단서 희석 | SteelFreak Heavy Duty Steel Fireplace Grate (Rectangular/Non-Tapered) - Made in The USA (27 Inch) | WBHome Heavy Duty Steel Fireplace Grate Wrought Iron Fireplace Log Grate 30 Inch Black |
| 새로 틀림 | TR14918 | 15 | 기타 | Webake Flour Sifter 3 Cup Stainless Steel Baking Sifter with Rotary Hand Crank | Flour Sifter, Operated Flour Sifter, Handheld Sieve Flour Strainer, Fine Kitchen Cooking, Sieve Tools for Cook |