# E16_s7 사후 분석 (holdout)

## 지표

- R@1: 0.3409
- R@10: 0.6697
- R@50: 0.8862
- R@100: 0.9429
- R@200: 0.9794
- MRR: 0.4525
- rank_p50: 3.0
- rank_p90: 57.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1336 | 67.0% |
| near miss (11~50위) | 432 | 21.6% |
| mid miss (51~200위) | 186 | 9.3% |
| far miss (200위 밖) | 41 | 2.1% |

## Paired 비교 (기준: E06_k1_b_ext)

win 427 / loss 131 / net +296

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.552 | 134 |
| Bedding | 0.571 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.484 | 215 |
| Heating, Cooling & Air Quality | 0.7 | 30 |
| Home Décor Products | 0.748 | 298 |
| Kids' Home Store | 0.0 | 2 |
| Kitchen & Dining | 0.698 | 1164 |
| Pinzon by Amazon | 0.25 | 4 |
| Small Appliance Parts & Accessories | 0.625 | 8 |
| Storage & Organization | 0.592 | 49 |
| Vacuums & Floor Care | 0.764 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.631 | 499 |
| Q2 | 0.665 | 499 |
| Q3 | 0.695 | 498 |
| Q4 김 | 0.687 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.632 | 1634 |
| True | 0.839 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.67 | 1506 |
| True | 0.669 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.669 | 1916 |
| True | 0.684 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.694 | 1175 |
| True | 0.635 | 820 |

## Confuser

- n_fail: 659
- top1 같은 store 비율: 0.03
- top1-정답 title 유사도 평균(Jaccard): 0.178
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.489
- 실패 query의 리뷰-정답 overlap 평균: 0.138
- 성공 query의 리뷰-정답 overlap 평균: 0.144

## 자동 태그 (실패 query)

- 변형 상품: 1
- 경쟁 상품 우세: 148
- 메타데이터 부족: 33
- lexical 신호 약함: 107
- 단서 희석: 138
- 기타: 232

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02055 | 1 | - | iCustomRug Anti Fatigue Kitchen Mat with Durable textalene Surface, for Comfort While Standing in Kitchen, Bat | iCustomRug Anti Fatigue Kitchen Mat with Durable textalene Surface, for Comfort While Standing in Kitchen, Bat |
| 성공 | TR15870 | 1 | - | Mirror Plates 10 x 13 Inch with Round Edge (Set of 12) – Rectangle Glass Mirror Tray, Perfect Base for Wedding | Mirror Plates 10 x 13 Inch with Round Edge (Set of 12) – Rectangle Glass Mirror Tray, Perfect Base for Wedding |
| near miss | TR08411 | 19 | 경쟁 상품 우세 | Simple Modern Officially Licensed NHL Tumbler with Flip Lid and Straw Insulated Stainless Steel Cup | Cruiser  | YETI, Tumbler Rambler Straw Lid 30 Ounce |
| near miss | TR08390 | 17 | 기타 | Holymood Index Cutting Board Set with Holder, Color Coded Chopping Boards for Kitchen, Dishwasher Safe, 14 x 9 | Epicurean Prep Series Nonslip Cutting Boards, Set of 2, Natural, 13" X 8.5" and 9.5" X 6.5" |
| far miss | TR13648 | 269 | 단서 희석 | BELLEZE Mid-Century Modern Desk Chair, Contemporary Office Bentwood Style Wingback Seating, Minimalist Adjusta | OFM ESS Collection Upholstered Armless Swivel Task Chair, 22.75in. D x 24.50in. W x 34in. - 39in. H, Black |
| far miss | TR02382 | 224 | 기타 | Curtainworks 1Q806308NY Lenox Grommet Curtain Panel, 50 by 108", Navy | EZON-CH Window Curtains Turquoise and Grey Curtains 84 inches Long Curtains, 2 Panels Geometric Drapes Grommet |
| 새로 맞힘 | TR02507 | 1 | - | Licensed Practical Nurse (LPN) Laser Etched Wine Taster Glass | Licensed Practical Nurse (LPN) Laser Etched Wine Taster Glass |
| 새로 맞힘 | TR10355 | 8 | - | MIER Dual Compartment Cooler Bag Tote Adult Insulated Lunch Bag for Men Women, Leakproof Soft Cooler for Kayak | MIER Expandable Lunch Bag Insulated Lunch Box for Men to Work Travel Portable Lunchbox Bags with Shoulder Stra |
| 새로 틀림 | TR13663 | 19 | 기타 | shfhesive Adhesive Bathroom Shower Shelves(2 Pack), SUS304 Stainless Steel Rustproof Shower Caddy Shower Racks | DUNCHATY Corner Shower Caddy, 3 Pack Shower Organizer Corner Shelf Adhesive Shower Rack Stainless Steel Bathro |
| 새로 틀림 | TR14073 | 61 | 단서 희석 | Adhesive Shower Caddy Shelf (2Pack), Shower Organizer with Hooks and Soap Dish,No Drilling Shower Shelf Bathro | HBlife Shower Caddy with 4 Hooks 2 Adhesives, No Drilling Rustproof Stainless Steel Shower Shelf for inside Sh |