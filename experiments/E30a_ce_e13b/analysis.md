# E30a_ce_e13b 사후 분석 (holdout)

## 지표

- R@1: 0.3835
- R@10: 0.7183
- R@50: 0.9008
- R@100: 0.9484
- R@200: 0.9759
- MRR: 0.4952
- rank_p50: 3.0
- rank_p90: 49.0
- n: 1995

## 손실 분해

| 구간 | 개수 | 비율 |
| --- | --- | --- |
| hit (1~10위) | 1433 | 71.8% |
| near miss (11~50위) | 364 | 18.2% |
| mid miss (51~200위) | 150 | 7.5% |
| far miss (200위 밖) | 48 | 2.4% |

## Paired 비교 (기준: E14_fusion)

win 67 / loss 45 / net +22

## 슬라이스별 R@10

### L1

| 값 | R@10 | n |
| --- | --- | --- |
| Bath | 0.612 | 134 |
| Bedding | 0.571 | 28 |
| Dinnerware & Serveware | 1.0 | 2 |
| Event & Party Supplies | 1.0 | 6 |
| Furniture | 0.535 | 215 |
| Heating, Cooling & Air Quality | 0.767 | 30 |
| Home Décor Products | 0.809 | 298 |
| Kids' Home Store | 0.5 | 2 |
| Kitchen & Dining | 0.742 | 1164 |
| Pinzon by Amazon | 0.5 | 4 |
| Small Appliance Parts & Accessories | 0.75 | 8 |
| Storage & Organization | 0.592 | 49 |
| Vacuums & Floor Care | 0.836 | 55 |

### len_q

| 값 | R@10 | n |
| --- | --- | --- |
| Q1 짧음 | 0.667 | 499 |
| Q2 | 0.697 | 499 |
| Q3 | 0.751 | 498 |
| Q4 김 | 0.758 | 499 |

### store_mentioned

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.677 | 1634 |
| True | 0.903 | 361 |

### has_num_unit

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.71 | 1506 |
| True | 0.742 | 489 |

### in_variant_group

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.718 | 1916 |
| True | 0.734 | 79 |

### desc_empty

| 값 | R@10 | n |
| --- | --- | --- |
| False | 0.74 | 1175 |
| True | 0.688 | 820 |

## Confuser

- n_fail: 562
- top1 같은 store 비율: 0.021
- top1-정답 title 유사도 평균(Jaccard): 0.184
- 리뷰-top1 overlap > 리뷰-정답 overlap 비율: 0.553
- 실패 query의 리뷰-정답 overlap 평균: 0.137
- 성공 query의 리뷰-정답 overlap 평균: 0.144

## 자동 태그 (실패 query)

- 변형 상품: 1
- 경쟁 상품 우세: 155
- 메타데이터 부족: 26
- lexical 신호 약함: 92
- 단서 희석: 126
- 기타: 162

## Case 목록 (리뷰 원문은 cases_local.md)

| 그룹 | query | 순위 | 태그 | 정답 title | top-1 title |
| --- | --- | --- | --- | --- | --- |
| 성공 | TR02065 | 9 | - | YIUNEPA Insulated Food Jar For Adult with Foldable Spoon, 16oz Food Thermos, Thermos Hot Food Containers for L | 17 oz Insulated Food Thermos, Stainless Steel Soup Thermos Hot Food Jar for Kit Adult with Folding Spoon, Lunc |
| 성공 | TR15741 | 3 | - | Pernali Premium Stainless Steel Electric Wine Opener Corkscrew, Electric Wine Preserver / Vacuum, and Pourer S | Electric Wine Bottle Opener Set with Charging Base, Cordless Electric Wine Opener with 2-in-1 Aerator &Pourer, |
| near miss | TR08345 | 28 | 경쟁 상품 우세 | WHOLE HOUSEWARES | Glass Hand Soap Dispenser and Lotion Dispenser Bottles | Set of 2 | Embossed Vintage Design | 2-Pack Dispenser Pump Bottles for Kitchen and Bathroom - Dish Soap, Hand Soap, Shampoo, Lotion, Mouthwash, and |
| near miss | TR08297 | 18 | 단서 희석 | 6 Pack Chef Fridge Magnet Refrigerator Magnets, Italian French Chef Figurine Statue Home Kitchen Restaurant De | Feadem 10pcs Fridge Magnets Set, 3D Resin Magnet Refrigerator Stickers, Cute Food Shaped Magnets Home Refriger |
| far miss | TR13648 | 1000000 | 단서 희석 | BELLEZE Mid-Century Modern Desk Chair, Contemporary Office Bentwood Style Wingback Seating, Minimalist Adjusta | OFM ESS Collection Upholstered Armless Swivel Task Chair, 22.75in. D x 24.50in. W x 34in. - 39in. H, Black |
| far miss | TR02317 | 1000000 | 단서 희석 | Park Designs Sturbridge Patch Lined Triple Point Valance - Wine | CHF Lemon Kitchen Curtains Tier and Valance Set 3-Piece Small Window Curtain Country Rustic Farmhouse Vintage  |
| 새로 맞힘 | TR02272 | 6 | - | XUFLY 4Pcs 11x11 Real Glass Wood Frame Black with 2x Mat Matted Fit Pictures Photo 8x8 4x4 Desktop Stand or Wa | Golden State Art, 12x16 Frame, Picture Frames for Wall Display 8x12 Photo/Poster, Picture Painting/Print, Wedd |
| 새로 맞힘 | TR10653 | 7 | - | DECOVSUN Damask Medallion Pattern 52x18 Inch Turquoise Aqua and Gray Valance for Windows Abstract Geometric Fl | Lunarable Flamingo Window Valance, Happy Summer Vibe Themed Pattern with Palm Trees and Birds, Curtain Valance |
| 새로 틀림 | TR13422 | 12 | 기타 | Crucial Vacuum Replacement Vacuum Filter – Compatible Kenmore Part # 82720, 82912 – Fits Kenmore DCF-1, DCF-2, | Kenmore 53295 HEPA Replacement Vacuum Cleaner for Canister Vacuum Cleanner 81615,81614 |
| 새로 틀림 | TR14503 | 11 | 기타 | Mini Blind Brackets Bracket for Window Blinds, with Screws (12) | Bali Blinds 98-5408-08 Light Filtering Cellular Cordless, 46x48", Fawn |