# LA_pairwise 사후 분석 (holdout)

## 지표

- R@1: 0.3955
- R@10: 0.7218
- R@50: 0.9053
- R@100: 0.9529
- R@200: 0.9779
- MRR: 0.5066
- rank_p50: 2.0
- rank_p90: 47.600000000000136
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1440 | 72.2% |
| near miss (11~50위) | 366 | 18.4% |
| mid miss (51~200위) | 145 | 7.3% |
| far miss (200위 밖) | 44 | 2.2% |

## Paired 비교 (기준: E16_fusion)

win 97 / loss 51 / net +46

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.604 | 134 |
| Bedding | 0.536 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.553 | 215 |
| Heating, Cooling & Air Quality | 0.767 | 30 |
| Home Décor Products | 0.795 | 298 |
| Kids' Home Store | 1.0 | 2 |
| Kitchen & Dining | 0.749 | 1164 |
| Pinzon by Amazon | 0.75 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.571 | 49 |
| Vacuums & Floor Care | 0.836 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.663 | 499 |
| Q2 | 0.685 | 499 |
| Q3 | 0.755 | 498 |
| Q4 김 | 0.784 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.677 | 1634 |
| True | 0.922 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.708 | 1506 |
| True | 0.765 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.72 | 1916 |
| True | 0.772 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.746 | 1175 |
| True | 0.687 | 820 |

## Confuser

- n_fail: 555
- top1 같은 store 비율: 0.023
- top1-정답 title 유사도 평균(Jaccard): 0.183
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.589
- 실패 query의 리뷰-정답 overlap 평균: 0.137
- 성공 query의 리뷰-정답 overlap 평균: 0.144

## 자동 태그 (실패 query)

- 변형 상품: 0
- 경쟁 상품 우세: 168
- 메타데이터 부족: 29
- lexical 신호 약함: 89
- 단서 희석: 119
- 기타: 150

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02014 | 2 | - | Yx space Wooden Shirt Coat Hangers with Anti-Rust Chrome Hook 5 Pack, Smooth Natural Adult Hangers for Jacket, | StorageWorks 20 Pack Wooden Coat Hanger, Heavy Duty Clothes Hangers, Wood Hangers for Shirts, Jackets, Pants,  |
| 성공 | TR15778 | 2 | - | Ujoy Creative Skull Flowers Sculpture 8.1'' Human Head Skeleton Statue Collectible Halloween Decoration Home D | Resin Human Skull Statues Halloween Decor Skeleton Outdoor Human Skull Model Golden Home Decoration |
| near miss | TR08769 | 22 | 경쟁 상품 우세 | DURASPACE 28" x 20" Led Lighted Bathroom Mirror Dimmable Electric Vanity Mirror 6500K Touch Switch Memory Mirr | Keonjinn LED Bathroom Mirror, 60 x 28 Inch Bathroom Mirror with Front Lights, Lighted Vanity Mirror,Wall Mount |
| near miss | TR08662 | 16 | 기타 | Large Glass Water Pitcher, 68 Ounces / 2000 Milliliters Tea Kettle with Removable Stainless Steel Infuser Lid  | Five Star 5.2 ph Stabilizer - 1 lbs - Lock Mash & Kettle Water at 5.2 pH |
| far miss | TR12077 | 1000000 | lexical 신호 약함 | Amazon Basics Wood Platform Bed - Rustic Finish - No Box Spring Needed - Strong Wood Slat Support, King | Mantua Premium Platform Bed Base in Silver, Replaces Box Spring and Bed Frame |
| far miss | TR01735 | 1000000 | 단서 희석 | Final Friday Nautical Shower Curtain Teal Sea Turtles Theme Fabric Beach Bathroom Blue Ocean Decor Sets with G | Laura Ashley - Blue Scattered Butterflies PEVA Shower Curtain, Elegant Bathroom Décor, Measures 70" x 72", Wat |
| 새로 맞힘 | TR02141 | 8 | - | Replacement Vacuum Cleaner Accessories for 1 1/4 inch or 1 3/8 inch Mini Brush Kit for Home Air Vents Corner | Universal Vacuum Hose Adapter Kit Vac Reducer Attachment Flexible Rubber Vacuum Cleaner Hose Adapter Dust Coll |
| 새로 맞힘 | TR09965 | 8 | - | Discovery World Furniture Twin Over Full Stair Stepper Bed with Trundle in White Finish | Discovery World Furniture Mission Twin Over Full Staircase Bunk Bed with Trundle in Honey Finish |
| 새로 틀림 | TR14182 | 27 | lexical 신호 약함 | Umbra Beleaf Paper Towel Holder | Zulay Stainless Steel Paper Towel Holder - Standing Paper Towel Holder Countertop Roll Dispenser for Standard  |
| 새로 틀림 | TR14849 | 24 | 경쟁 상품 우세 | CHULUX Single Serve Coffee Maker,One Button Operation with Auto Shut-Off for Coffee and Tea with 5 to 12 Ounce | Mr. Coffee Single Serve 40 oz. Coffee Brewer, Black |