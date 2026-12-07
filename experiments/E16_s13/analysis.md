# E16_s13 사후 분석 (holdout)

## 지표

- R@1: 0.3343
- R@10: 0.6722
- R@50: 0.8892
- R@100: 0.9398
- R@200: 0.9805
- MRR: 0.4501
- rank_p50: 3.0
- rank_p90: 57.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1341 | 67.2% |
| near miss (11~50위) | 433 | 21.7% |
| mid miss (51~200위) | 182 | 9.1% |
| far miss (200위 밖) | 39 | 1.9% |

## Paired 비교 (기준: E06_k1_b_ext)

win 434 / loss 133 / net +301

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.537 | 134 |
| Bedding | 0.536 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.493 | 215 |
| Heating, Cooling & Air Quality | 0.667 | 30 |
| Home Décor Products | 0.762 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.697 | 1164 |
| Pinzon by Amazon | 0.25 | 4 |
| Small Appliance Parts & Accessories | 0.625 | 8 |
| Storage & Organization | 0.612 | 49 |
| Vacuums & Floor Care | 0.818 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.635 | 499 |
| Q2 | 0.655 | 499 |
| Q3 | 0.709 | 498 |
| Q4 김 | 0.689 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.633 | 1634 |
| True | 0.85 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.669 | 1506 |
| True | 0.683 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.672 | 1916 |
| True | 0.671 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.701 | 1175 |
| True | 0.63 | 820 |

## Confuser

- n_fail: 654
- top1 같은 store 비율: 0.032
- top1-정답 title 유사도 평균(Jaccard): 0.18
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.491
- 실패 query의 리뷰-정답 overlap 평균: 0.137
- 성공 query의 리뷰-정답 overlap 평균: 0.144

## 자동 태그 (실패 query)

- 변형 상품: 1
- 경쟁 상품 우세: 147
- 메타데이터 부족: 35
- lexical 신호 약함: 101
- 단서 희석: 147
- 기타: 223

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01956 | 1 | - | Burr Coffee Grinder Espresso Coffee Grinder with Portafilter Holder Conical Burr Grinder with 31 Grinde Settin | Burr Coffee Grinder Espresso Coffee Grinder with Portafilter Holder Conical Burr Grinder with 31 Grinde Settin |
| 성공 | TR15754 | 1 | - | TOPDesign Bride to Be Tote Bag, Canvas Bride Shoulder Bag with Zipper, Bachelorette Engagament Bridal Shower W | TOPDesign Bride to Be Tote Bag, Canvas Bride Shoulder Bag with Zipper, Bachelorette Engagament Bridal Shower W |
| near miss | TR08659 | 13 | 경쟁 상품 우세 | Plastic Table cloth, Multi size Table Protector Pad - PVC Vinyl Top Protector for rectangle desk, wood table c | NECAUX Custom Multisize 1.5mm Thick Frosted PVC Table Cover Protector - 20 x 20 Inch Waterproof Crystal Soft P |
| near miss | TR08640 | 11 | 기타 | Zak Designs Clarion 20oz Double Wall Straw Tumbler - keeps drinks cold and prevents condensation, Vermillion B | Zak! Designs Insulated Travel Mug with Classic Batman Graphics, Spill-proof, BPA-free Plastic, 15 oz. |
| far miss | TR12654 | 253 | lexical 신호 약함 | Kerr 7061000104 4 Oz Decorative Jelly Jars Case of 12 (Lid Color/Design May Vary) | JAR REG MTH PT SPIRAL4PK |
| far miss | TR02225 | 247 | 단서 희석 | LIGHTINHOME Abstract Cat Shower Curtain 60Wx72H Inches Boho Mid Century Modern Leaves Botanical Paw Print Mini | Amazing Shower Curtains - 2020 World Map Shower Curtain 70x70 by Segmia |
| 새로 맞힘 | TR02268 | 4 | - | COTTON CRAFT - Wooden Decorative Serving Tray - Distressed silver finish - Size: 17 x 13 x 2.5 Inches - Intric | Deco 79 Teak Wood Handmade Live Edge Tray, 27" x 6" x 3", Brown |
| 새로 맞힘 | TR10192 | 6 | - | Corelle Coordinates by Reston Lloyd Chutney Acrylic Juice Glasses, 8-Ounce, Set of 6 | Corelle Delano Chip & Break Resistant 16pc Dinner Set, Service for 4, Vitrelle glass |
| 새로 틀림 | TR13663 | 33 | 기타 | shfhesive Adhesive Bathroom Shower Shelves(2 Pack), SUS304 Stainless Steel Rustproof Shower Caddy Shower Racks | DUNCHATY Corner Shower Caddy, 3 Pack Shower Organizer Corner Shelf Adhesive Shower Rack Stainless Steel Bathro |
| 새로 틀림 | TR14151 | 48 | 단서 희석 | Great Grandma Tumbler 30oz, Best Great Grandma Mugs Coffee, Great Grandma Birthday Gifts For Great Grandma Fro | SassyCups Dog Mom Tumbler with Straw | Vacuum Insulated Stainless Steel Dog Themed Travel Mug | Cute Cup For D |