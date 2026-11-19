# E12b_hn_dense 사후 분석 (holdout)

## 지표

- R@1: 0.3053
- R@10: 0.6261
- R@50: 0.8476
- R@100: 0.9123
- R@200: 0.9589
- MRR: 0.4136
- rank_p50: 5.0
- rank_p90: 85.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1249 | 62.6% |
| near miss (11~50위) | 442 | 22.2% |
| mid miss (51~200위) | 222 | 11.1% |
| far miss (200위 밖) | 82 | 4.1% |

## Paired 비교 (기준: E06_k1_b_ext)

win 390 / loss 181 / net +209

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.515 | 134 |
| Bedding | 0.643 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.423 | 215 |
| Heating, Cooling & Air Quality | 0.7 | 30 |
| Home Décor Products | 0.721 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.643 | 1164 |
| Pinzon by Amazon | 0.75 | 4 |
| Small Appliance Parts & Accessories | 0.625 | 8 |
| Storage & Organization | 0.571 | 49 |
| Vacuums & Floor Care | 0.745 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.637 | 499 |
| Q2 | 0.635 | 499 |
| Q3 | 0.62 | 498 |
| Q4 김 | 0.611 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.589 | 1634 |
| True | 0.795 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.626 | 1506 |
| True | 0.626 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.627 | 1916 |
| True | 0.595 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.652 | 1175 |
| True | 0.589 | 820 |

## Confuser

- n_fail: 746
- top1 같은 store 비율: 0.031
- top1-정답 title 유사도 평균(Jaccard): 0.165
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.41
- 실패 query의 리뷰-정답 overlap 평균: 0.138
- 성공 query의 리뷰-정답 overlap 평균: 0.144

## 자동 태그 (실패 query)

- 변형 상품: 2
- 경쟁 상품 우세: 144
- 메타데이터 부족: 33
- lexical 신호 약함: 120
- 단서 희석: 165
- 기타: 282

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01881 | 1 | - | MyGift® Farmhouse Style Metal Wire Spice Rack - Wall Mount or Kitchen Countertop 2-Tier Seasoning Jar Storage  | MyGift® Farmhouse Style Metal Wire Spice Rack - Wall Mount or Kitchen Countertop 2-Tier Seasoning Jar Storage  |
| 성공 | TR15799 | 2 | - | Nantucket Seafood Nautical Seafood Butter Warmer Cups, Set of 2, White | Maine Man Butter Warmer Set, Ceramic Ramekins with Chrome-Plated Steel Wire, Set of 2, 3-Ounce Capacity |
| near miss | TR08155 | 16 | 단서 희석 | Garlic Press Stainless Steel, Garlic Mincer Chopper & Peeler Set - Professional Detachable Garlic Crusher and  | Mail Living Garlic Masher Garlic Press Mincer Stainless Steel Garlic Crusher & Peeler Kitchen |
| near miss | TR08139 | 43 | 경쟁 상품 우세 | 48 Pieces Nordic Style Fridge Magnets Office Kitchen Whiteboard Refrigerator Magnets 3D Round Magnets Decor fo | DARUITE Fridge Magnet, 50pcs Refrigerator Magnets, Small Magnets for Whiteboard, Cute Decorative Magnets, Roun |
| far miss | TR14367 | 799 | 단서 희석 | YOYNIIRE Anti-Slip Shower Stickers 24 PCS Bathtub Strips Adhesive Decals with Premium Scraper for Bath Tub Sho | ILIKY Baby Children Shower Mat Mat for Kids with Suction Cups for Tub Natural PVC Cute Ducks |
| far miss | TR02317 | 206 | 단서 희석 | Park Designs Sturbridge Patch Lined Triple Point Valance - Wine | Annlaite Farmhouse Stripes Textured Drapes for Living Room Stripe Pattern Window Kitchen/Café and Bathroom Tie |
| 새로 맞힘 | TR02068 | 4 | - | Cookie Press Kit - Plastic Cookie Gun Set with 12 Discs and 6 Icing Tips - by SveBake - 30% OFF on Mother's Da | Wilton Max Cookie Press |
| 새로 맞힘 | TR10811 | 5 | - | Thunder Group Stainless Steel Measuring Spoon Set | PL8 Stainless Steel Magnetic Measuring Spoons PL8 5100 |
| 새로 틀림 | TR14258 | 12 | 기타 | Pot Lid Organizer,10+ Expandable Lid Organizer Pots and Pans,Adjustable Pot Lid Organizer for Cabinet,Rustproo | Housolution Pot and Pan Organizer Rack for Cabinet, Expandable Pot Lid Organizer with 14 Adjustable Dividers,  |
| 새로 틀림 | TR14991 | 44 | 기타 | Peugeot Chateauneuf U'Select 9.5 Inch Pepper Mill, Black Matte | Trudeau Professional Pepper Mill, 6", Stainless Steel |