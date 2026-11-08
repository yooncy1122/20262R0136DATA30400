# E10_dense_contriever_mean 사후 분석 (holdout)

## 지표

- R@1: 0.1439
- R@10: 0.41
- R@50: 0.6812
- R@100: 0.7734
- R@200: 0.8622
- MRR: 0.2343
- rank_p50: 17.0
- rank_p90: 317.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 818 | 41.0% |
| near miss (11~50위) | 541 | 27.1% |
| mid miss (51~200위) | 361 | 18.1% |
| far miss (200위 밖) | 275 | 13.8% |

## Paired 비교 (기준: E06_k1_b_ext)

win 177 / loss 399 / net -222

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.276 | 134 |
| Bedding | 0.25 | 28 |
| Dinnerware & Serveware | 0.0 | 2 |
| Event & Party Supplies | 0.667 | 6 |
| Furniture | 0.247 | 215 |
| Heating, Cooling & Air Quality | 0.533 | 30 |
| Home Décor Products | 0.473 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.445 | 1164 |
| Pinzon by Amazon | 0.0 | 4 |
| Small Appliance Parts & Accessories | 0.5 | 8 |
| Storage & Organization | 0.245 | 49 |
| Vacuums & Floor Care | 0.455 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.336 | 500 |
| Q2 | 0.414 | 500 |
| Q3 | 0.411 | 496 |
| Q4 김 | 0.479 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.384 | 1634 |
| True | 0.529 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.399 | 1506 |
| True | 0.444 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.411 | 1916 |
| True | 0.392 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.402 | 1175 |
| True | 0.422 | 820 |

## Confuser

- n_fail: 1177
- top1 같은 store 비율: 0.021
- top1-정답 title 유사도 평균(Jaccard): 0.159
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.639
- 실패 query의 리뷰-정답 overlap 평균: 0.13
- 성공 query의 리뷰-정답 overlap 평균: 0.159

## 자동 태그 (실패 query)

- 변형 상품: 0
- 경쟁 상품 우세: 327
- 메타데이터 부족: 98
- lexical 신호 약함: 218
- 단서 희석: 241
- 기타: 293

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02091 | 1 | - | 3D Decorative Refrigerator Magnets,Fun and Cute Fridge Magnets with Anime Stickers for Decoration,Class Teachi | 3D Decorative Refrigerator Magnets,Fun and Cute Fridge Magnets with Anime Stickers for Decoration,Class Teachi |
| 성공 | TR15847 | 1 | - | ENGYAS 5 Pcs Faux Books for Decoration,Designer Luxury Modern Fake Decorative Books for Home Bookshelf Decor,S | ENGYAS 5 Pcs Faux Books for Decoration,Designer Luxury Modern Fake Decorative Books for Home Bookshelf Decor,S |
| near miss | TR08997 | 26 | 단서 희석 | Totally Bamboo Tree of Life Salt Box | Salt Cellar/Bamboo Storage Box With Magnetic Swivel Lid-/Stylish Salt Holder and Countertop Organizer/ Three T |
| near miss | TR08970 | 15 | 단서 희석 | The Crafters Workshop Cookie Stencils for Decorating or Airbrush, Food Safe Reusable Templates for Cakes, Cupc | Eid Mubarak Cookie Stencil Set by Designer Stencils |
| far miss | TR14091 | 760 | 경쟁 상품 우세 | Flash Furniture Taft 2 Pk. Contemporary Yellow Vinyl Adjustable Height Barstool with Arms and Chrome Base | SUPERJARE Single Bar Stool, Swivel Barstool Chair with Back, Modern Pub Kitchen Counter Height, Retro Brown, F |
| far miss | TR02266 | 230 | 단서 희석 | Kipokalor Beer Bottle Cap Black Catcher - Stainless Steel (Black Catcher) | 2-Pack Beer Bottle Opener | Push Down and Pop Off Bottle Opener | Automatic Beer Top Popper | Magnetic Cap Cat |
| 새로 맞힘 | TR02838 | 9 | - | 60 PCS Individual Cupcake Container, Stackable, Deep Dome, BPA-Free, Clear Plastic Cupcake Containers for Cupc | Premium Clear Cupcake Container Boxes - 4" High Dome with 6 Slot/Compartment - Durable Cup Cake Carrier Holder |
| 새로 맞힘 | TR10328 | 6 | - | Orange Sleeper Futon Sofa Bed Couch, Convertible Orange Futon Recliner (Sofa to Bed Feature), Modern Plush Tuf | Naomi Home Futon Sofa Bed, Faux Leather Futon Couch with Armrest and 2 Cupholders, Pull Out Sofa Bed Couch Con |
| 새로 틀림 | TR14407 | 86 | 메타데이터 부족 | Scented 18 Ounce Glass Jar Container Candle - Honeydew Melon | Yankee Candle Fragrance Spheres™, Macintosh |
| 새로 틀림 | TR14991 | 31 | 기타 | Peugeot Chateauneuf U'Select 9.5 Inch Pepper Mill, Black Matte | Premium Oak Wooden Salt Mill or Pepper Mill with Strong Adjustable Ceramic Rotor Salt Grinder or Pepper Grinde |