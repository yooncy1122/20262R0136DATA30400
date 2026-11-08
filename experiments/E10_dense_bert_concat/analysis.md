# E10_dense_bert_concat 사후 분석 (holdout)

## 지표

- R@1: 0.0015
- R@10: 0.015
- R@50: 0.0622
- R@100: 0.0897
- R@200: 0.1313
- MRR: 0.0077
- rank_p50: 4608.0
- rank_p90: 35786.40000000004
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 30 | 1.5% |
| near miss (11~50위) | 94 | 4.7% |
| mid miss (51~200위) | 138 | 6.9% |
| far miss (200위 밖) | 1733 | 86.9% |

## Paired 비교 (기준: E06_k1_b_ext)

win 7 / loss 1017 / net -1010

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.022 | 134 |
| Bedding | 0.0 | 28 |
| Dinnerware & Serveware | 0.0 | 2 |
| Event & Party Supplies | 0.0 | 6 |
| Furniture | 0.005 | 215 |
| Heating, Cooling & Air Quality | 0.0 | 30 |
| Home Décor Products | 0.013 | 298 |
| Kids' Home Store | 0.0 | 2 |
| Kitchen & Dining | 0.019 | 1164 |
| Pinzon by Amazon | 0.0 | 4 |
| Small Appliance Parts & Accessories | 0.0 | 8 |
| Storage & Organization | 0.0 | 49 |
| Vacuums & Floor Care | 0.0 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.014 | 500 |
| Q2 | 0.024 | 500 |
| Q3 | 0.012 | 496 |
| Q4 김 | 0.01 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.017 | 1634 |
| True | 0.008 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.017 | 1506 |
| True | 0.01 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.015 | 1916 |
| True | 0.013 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.01 | 1175 |
| True | 0.022 | 820 |

## Confuser

- n_fail: 1965
- top1 같은 store 비율: 0.001
- top1-정답 title 유사도 평균(Jaccard): 0.041
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.345
- 실패 query의 리뷰-정답 overlap 평균: 0.141
- 성공 query의 리뷰-정답 overlap 평균: 0.198

## 자동 태그 (실패 query)

- 변형 상품: 0
- 경쟁 상품 우세: 263
- 메타데이터 부족: 122
- lexical 신호 약함: 275
- 단서 희석: 443
- 기타: 862

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR00701 | 3 | - | LUXURISM Adjustable Book Stand – Big lip for Big Books - 8 Height Positions – Durable Wooden Stand– Minimalist | Honygebia Black Acrylic Book Stands - Cross Frame Acrylic Book Holder, Open Bookstand for Display and Reading, |
| 성공 | TR15814 | 7 | - | [2 Pack] Longzon Watermelon Windmill Cutter Slicer - Stainless Steel Windmill Watermelon Knife Tongs, Fruit Ki | 4 Pack Watermelon Cutter Slicer Set, Stainless Steel Fruit Carving Cutter Knife, Melon Baller Scoop, Fruit Cor |
| near miss | TR09476 | 28 | 기타 | Hiware 24 Pieces Rainbow Silverware Set with Steak Knives for 4, Stainless Steel Flatware Cutlery Set For Home | 200 Pcs Disposable Pastry Bag Cake Decorating Icing Piping Bag |
| near miss | TR19965 | 15 | 단서 희석 | Matte Gold Silverware Set, Bysta 20-piece Stainless Steel Flatware Set Cutlery Set Service For 4, Satin Finish | JRHCGH 13" Round Red Charger Plates Set Of 6, Plastic Reef Chargers for Dinner Plates, Wedding Supplies For Al |
| far miss | TR14029 | 2443 | lexical 신호 약함 | Wusthof Classic Six Piece Steak Set, One Size, Black, Stainless Steel | Neoflam Electric Mandoline Vegetable Slicer |
| far miss | TR02043 | 7816 | 기타 | BestOffice Office Racing Desk PU Leather Rolling Task Adjustable Computer Lumbar Support Headrest Armrest Swiv | ez can crusher multi postion can recycler smasher 12 oz only |
| 새로 맞힘 | TR00549 | 6 | - | DanziX 2 Pack Portable Mesh Shower Caddy, Quick Dry Shower Tote Bag Hanging Toiletry Bath Organizer with 8 Sto | Neoprene Lunch Bag – Tiffin Bag – Eco Friendly Insulated Bento Bag With Zipper And Strap For Boys Girls Kids T |
| 새로 맞힘 | TR10761 | 8 | - | 7Felicity Professional Halloween Pumpkin Carving Kit, Anti-Slip Rubber Handle, 9 Piece Stainless Steel Pumpkin | OWUDE Professional Pumpkin Carving Kit, 11 Pieces Heavy Duty Stainless Steel Carving Tools for Halloween with  |
| 새로 틀림 | TR14664 | 112 | 경쟁 상품 우세 | Paten Color Changing Cups,Tumblers with Lids and Straws, Cold Drink Tumblers, 24oz Summer Coffee Tumblers with | Color Changing Cups with Straws Lids - 24 oz Reusable Plastic Tumblers Bulk Straw Cups - Travel Tumbler Party  |
| 새로 틀림 | TR15214 | 6265 | 기타 | WoodWick Medium Rectangle Candle | Cafelat Tubbi Knock Box - Small - Black |