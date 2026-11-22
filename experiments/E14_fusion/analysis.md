# E14_fusion 사후 분석 (holdout)

## 지표

- R@1: 0.3614
- R@10: 0.7073
- R@50: 0.9008
- R@100: 0.9484
- R@200: 0.9759
- MRR: 0.4769
- rank_p50: 3.0
- rank_p90: 50.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1411 | 70.7% |
| near miss (11~50위) | 386 | 19.4% |
| mid miss (51~200위) | 150 | 7.5% |
| far miss (200위 밖) | 48 | 2.4% |

## Paired 비교 (기준: E13b_hn_e13a)

win 111 / loss 36 / net +75

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.575 | 134 |
| Bedding | 0.679 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.526 | 215 |
| Heating, Cooling & Air Quality | 0.733 | 30 |
| Home Décor Products | 0.789 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.734 | 1164 |
| Pinzon by Amazon | 0.5 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.551 | 49 |
| Vacuums & Floor Care | 0.855 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.661 | 499 |
| Q2 | 0.683 | 499 |
| Q3 | 0.743 | 498 |
| Q4 김 | 0.741 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.667 | 1634 |
| True | 0.889 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.705 | 1506 |
| True | 0.716 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.707 | 1916 |
| True | 0.722 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.721 | 1175 |
| True | 0.688 | 820 |

## Confuser

- n_fail: 584
- top1 같은 store 비율: 0.029
- top1-정답 title 유사도 평균(Jaccard): 0.187
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.572
- 실패 query의 리뷰-정답 overlap 평균: 0.135
- 성공 query의 리뷰-정답 overlap 평균: 0.145

## 자동 태그 (실패 query)

- 변형 상품: 0
- 경쟁 상품 우세: 162
- 메타데이터 부족: 28
- lexical 신호 약함: 103
- 단서 희석: 123
- 기타: 168

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02021 | 3 | - | WSBArt Shower Caddy Tension Pole Corner Shower Caddy Rustproof Stainless Steel 4Tier Height Adjustable Shower  | Zenna Home, White Tension Corner Pole Caddy, Chrome |
| 성공 | TR15742 | 5 | - | NEWQZ Thinker Figurine Resin Sculpture Statue Collectible Craft Art Handcrafted for Desktop Decor(Smooth) | XSMXLNKWL Gold Decor Thinker Statue Abstract Art Sculpture, 3pcs Golden Resin Collectible Figurines for Home L |
| near miss | TR08606 | 49 | 단서 희석 | Konsait 50Pack Cake Stencil Templates Decoration, Reusable Cake Cookies Baking Painting Journal Mold Tools, De | Leesgel 20pcs Valentine Cookie Stencils Stencil, Cookie Decorating Supplies, Heart Stencil Wedding Cake Coffee |
| near miss | TR08453 | 40 | 기타 | iDesign York Metal Soap Saver, Holder Tray for Bathroom Counter, Shower, Kitchen, 4" x 5.5" x 1.5", Brushed St | White Enamel Soap Dish with Black Lettering |
| far miss | TR13648 | 1000000 | 단서 희석 | BELLEZE Mid-Century Modern Desk Chair, Contemporary Office Bentwood Style Wingback Seating, Minimalist Adjusta | OFM ESS Collection Upholstered Armless Swivel Task Chair, 22.75in. D x 24.50in. W x 34in. - 39in. H, Black |
| far miss | TR02317 | 292 | 단서 희석 | Park Designs Sturbridge Patch Lined Triple Point Valance - Wine | Annlaite Farmhouse Stripes Textured Drapes for Living Room Stripe Pattern Window Kitchen/Café and Bathroom Tie |
| 새로 맞힘 | TR02595 | 7 | - | JoyJolt Revere 4-Pack Heavy Base Shot Glass Set, 2-Ounce Ultra Clear Shot Glasses | Frank Lloyd Wright DOF Double Old Fashioned Glass 14-Ounce (Gift Boxed Set of 2, Coonley Playhouse) |
| 새로 맞힘 | TR09968 | 4 | - | Popsicle Molds, 6 Pieces Silicone Ice Pop Molds Reusable Easy Release Ice Pop Maker for DIY Frozen Popsicle wi | silicone popsicle molds,10-Cavity Slicone Frozen Ice Pop Maker with100Wooden Sticks for Toddlers, Kids and Adu |
| 새로 틀림 | TR13814 | 12 | 경쟁 상품 우세 | Silver Metal Egg Holder Countertop, Spiral Design Egg Skelter Dispenser Rack with Egg Storage Basket for Kitch | Feechee Egg Holder Countertop Spiral Egg Holder, Metal Egg Storage Skelter Fresh Eggs Organizer Display for Co |
| 새로 틀림 | TR14283 | 16 | lexical 신호 약함 | Winco 22-Inch Wooden Pizza Peel with 12-Inch by 14-Inch Blade | Pizzacraft Pizza Peel / Wood (Medium) - PC0219 |