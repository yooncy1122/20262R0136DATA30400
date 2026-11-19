# E11c_ft_ep6 사후 분석 (holdout)

## 지표

- R@1: 0.2867
- R@10: 0.612
- R@50: 0.8431
- R@100: 0.9248
- R@200: 0.9644
- MRR: 0.396
- rank_p50: 5.0
- rank_p90: 79.60000000000014
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1221 | 61.2% |
| near miss (11~50위) | 461 | 23.1% |
| mid miss (51~200위) | 242 | 12.1% |
| far miss (200위 밖) | 71 | 3.6% |

## Paired 비교 (기준: E06_k1_b_ext)

win 364 / loss 183 / net +181

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.53 | 134 |
| Bedding | 0.571 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.391 | 215 |
| Heating, Cooling & Air Quality | 0.633 | 30 |
| Home Décor Products | 0.681 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.639 | 1164 |
| Pinzon by Amazon | 0.75 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.51 | 49 |
| Vacuums & Floor Care | 0.745 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.631 | 499 |
| Q2 | 0.633 | 499 |
| Q3 | 0.604 | 498 |
| Q4 김 | 0.579 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.585 | 1634 |
| True | 0.734 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.619 | 1506 |
| True | 0.591 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.612 | 1916 |
| True | 0.608 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.627 | 1175 |
| True | 0.59 | 820 |

## Confuser

- n_fail: 774
- top1 같은 store 비율: 0.031
- top1-정답 title 유사도 평균(Jaccard): 0.169
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.47
- 실패 query의 리뷰-정답 overlap 평균: 0.135
- 성공 query의 리뷰-정답 overlap 평균: 0.146

## 자동 태그 (실패 query)

- 변형 상품: 2
- 경쟁 상품 우세: 169
- 메타데이터 부족: 35
- lexical 신호 약함: 129
- 단서 희석: 173
- 기타: 266

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR01879 | 7 | - | Linon Betsy White Backless 25" Counter Stools Set of 2 | Set of 2 24"H Parson Counter Height Stools Dark Brown Finish |
| 성공 | TR15633 | 1 | - | Cute Cats Silicone Mold, Runloo Cats Cake decoration tool, chocolate mold, fondant mold Candy silicone mold | Cute Cats Silicone Mold, Runloo Cats Cake decoration tool, chocolate mold, fondant mold Candy silicone mold |
| near miss | TR08938 | 14 | 기타 | Crab Crackers and Tools, Lobster Crackers - 2 Crab Leg Crackers/Nutcracker and 4 Crab Leg Forks/Picks of Premi | Deluxe 20 Piece Crab Dinner Kit | Lobster Cracker | Oyster Utensils| Crab Crackers | Crab Mallets | Crab Forks |
| near miss | TR08713 | 18 | 기타 | BUILT 17-Ounce Perfect Seal Double Wall Stainless Steel Water Bottle Rose Gold 5193230 | Water Bottle | 32oz | Vacuum Insulated Stainless Steel | Double Walled | Leak Proof. (Aqua) |
| far miss | TR13648 | 420 | 단서 희석 | BELLEZE Mid-Century Modern Desk Chair, Contemporary Office Bentwood Style Wingback Seating, Minimalist Adjusta | Rosevera Hardy Home Office Chair with Height Adjustability and Button Tufting, Standard, Gray |
| far miss | TR02225 | 220 | 단서 희석 | LIGHTINHOME Abstract Cat Shower Curtain 60Wx72H Inches Boho Mid Century Modern Leaves Botanical Paw Print Mini | Ambesonne World Map Shower Curtain, Anthique Old World Map in Retro Colors Vintage Nostalgic Design Art Print, |
| 새로 맞힘 | TR02001 | 3 | - | Delta Children MySize Kids Wood Table and Chair Set (2 Chairs Included) - Ideal for Arts & Crafts, Snack Time, | Delta Children Kids Table and Chair Set (4 Chairs Included) - Ideal for Arts & Crafts, Snack Time, Homeschooli |
| 새로 맞힘 | TR10331 | 4 | - | LUCOTIYA Gifts for Women, Birthday Gift Basket for Women Wine Tumbler Self Care Package Gifts for Women, Mom,  | Birthday Gifts for Women Self Care, Relaxing Gifts Care Package for Women Who Have Everything, Thinking of You |
| 새로 틀림 | TR14975 | 84 | 기타 | NEEDEED 20-Piece Silverware Set 18/10 Stainless Steel Flatware Set, Service for 4, Include Knife/Fork/Spoon, E | Obstnny Stainless Steel Dessert Fork Set, 6.7-Inch, Set of 12 |
| 새로 틀림 | TR15732 | 89 | 메타데이터 부족 | Good Luck - Box of Six 20 Gram Tubes - HEM Incense | Govinda Incense - 120 Incense Sticks, Premium Incense, Masala Coated (Aqua Fresh) |