# E12a_hn_bm25 사후 분석 (holdout)

## 지표

- R@1: 0.2792
- R@10: 0.5915
- R@50: 0.8266
- R@100: 0.9018
- R@200: 0.9559
- MRR: 0.3838
- rank_p50: 6.0
- rank_p90: 98.20000000000027
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1180 | 59.2% |
| near miss (11~50위) | 469 | 23.5% |
| mid miss (51~200위) | 258 | 12.9% |
| far miss (200위 밖) | 88 | 4.4% |

## Paired 비교 (기준: E06_k1_b_ext)

win 376 / loss 236 / net +140

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.545 | 134 |
| Bedding | 0.5 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.33 | 215 |
| Heating, Cooling & Air Quality | 0.6 | 30 |
| Home Décor Products | 0.661 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.624 | 1164 |
| Pinzon by Amazon | 0.5 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.531 | 49 |
| Vacuums & Floor Care | 0.691 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.605 | 499 |
| Q2 | 0.613 | 499 |
| Q3 | 0.58 | 498 |
| Q4 김 | 0.567 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.562 | 1634 |
| True | 0.726 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.591 | 1506 |
| True | 0.593 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.591 | 1916 |
| True | 0.595 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.622 | 1175 |
| True | 0.548 | 820 |

## Confuser

- n_fail: 815
- top1 같은 store 비율: 0.026
- top1-정답 title 유사도 평균(Jaccard): 0.147
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.31
- 실패 query의 리뷰-정답 overlap 평균: 0.141
- 성공 query의 리뷰-정답 overlap 평균: 0.143

## 자동 태그 (실패 query)

- 변형 상품: 1
- 경쟁 상품 우세: 120
- 메타데이터 부족: 29
- lexical 신호 약함: 130
- 단서 희석: 186
- 기타: 349

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01892 | 1 | - | Fox Run Green Foil Disposable Bake Cups, 1.75 x 1.75 x 1.5 inches | Fox Run Green Foil Disposable Bake Cups, 1.75 x 1.75 x 1.5 inches |
| 성공 | TR15747 | 1 | - | Heavy Cheese Slicer Plane with Adjustable Roller | Heavy Cheese Slicer Plane with Adjustable Roller |
| near miss | TR08614 | 31 | 메타데이터 부족 | 2 Compartment Microwavable Food Container Sectional Bento Box with Lid - Microwave Safe (10 Pack) | Anchor Hocking 4 Cup Food Storage Containers with Red Lids (3) |
| near miss | TR08596 | 25 | lexical 신호 약함 | GOAT STORY Mug, Real leather, 16 oz, Black | Coleman Stainless Steel/Polypropylene Travel Mug, 16-Ounce, Assorted Colors |
| far miss | TR12691 | 329 | 단서 희석 | MOSFiATA Knife Set Kitchen with Block (8in chef knife) | Ewei's HomeWares 8" Non-Stick Sushi Chef's Knife With Sheath, Black, Advantage, Ergonomic Handle, High Carbon  |
| far miss | TR02317 | 506 | 단서 희석 | Park Designs Sturbridge Patch Lined Triple Point Valance - Wine | Annlaite Farmhouse Stripes Textured Drapes for Living Room Stripe Pattern Window Kitchen/Café and Bathroom Tie |
| 새로 맞힘 | TR02001 | 2 | - | Delta Children MySize Kids Wood Table and Chair Set (2 Chairs Included) - Ideal for Arts & Crafts, Snack Time, | Delta Children Kids Table and Chair Set (4 Chairs Included) - Ideal for Arts & Crafts, Snack Time, Homeschooli |
| 새로 맞힘 | TR10243 | 1 | - | Barfly Japanese Style Jigger, 1 oz x 2 oz, Gun Metal Black | Barfly Japanese Style Jigger, 1 oz x 2 oz, Gun Metal Black |
| 새로 틀림 | TR14242 | 29 | 단서 희석 | SteelFreak Heavy Duty Steel Fireplace Grate (Rectangular/Non-Tapered) - Made in The USA (27 Inch) | Model TG-29 Fireplace Grate. 3/4" Solid Steel Construction 29" Wide. |
| 새로 틀림 | TR14762 | 29 | 기타 | Zulay Kitchen 4 Cup Pancake Batter Dispenser With Squeeze Handle - Pancake Dispenser For Batter With Measuring | Pancake Batter Dispenser with Squeeze Handle & Measuring Label, 900mL Pancake Dispenser For Batter With Measur |