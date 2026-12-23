# India export opportunity report

- Generated 2026-12-16 from UN Comtrade public preview API (imports reported by partner countries, HS6, annual, USD). Years compared: 2023, 2024, 2025; each row uses the latest year with data.
- Gap = imports from all countries minus imports from India. It is money currently spent on other suppliers, not money India lost.
- India share = imports from India divided by total imports, as reported by the importing country. Check a row before you act on it; reporting gaps and re-exports exist.
- Target market = recent data (2024 or 2025), latest imports of at least $2M and India share of 25% or less. Rows with older data stay in the CSV but are not flagged.
- Score = Gap x (1 + import growth, clamped -25% to +60%) x (1 - 0.5 x India share). It is a ranking heuristic, not a forecast.
- Buyer names are in reports/us_importers.csv, reports/us_buyer_supplier_pairs.csv and reports/spices_board_leads.csv. See reports/buyer_sources.md for more places to find buyers.

## Top products to target

| # | HS | Product | Category | World imports $M | India share | Gap $M | Target gap $M | Target markets | Top 3 target markets |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 420221 | Leather handbags | Crafts & textiles | 18,471.8 | 2.7% | 17,966.5 | 17,117.4 | 72 | USA (gap $2,219.1M, India 3.5%); China (gap $2,149.2M, India 0.4%); France (gap $1,447.7M, India 3.5%) |
| 2 | 100630 | Milled rice (incl. basmati) | Rice | 23,735.8 | 35.1% | 15,393.8 | 9,596.6 | 85 | Philippines (gap $1,554.4M, India 1.2%); USA (gap $1,172.7M, India 24.9%); China (gap $994.3M, India 8.9%) |
| 3 | 442199 | Other wooden articles (handicrafts) | Crafts & textiles | 6,511.6 | 0.7% | 6,465.5 | 6,381.3 | 81 | USA (gap $1,564.4M, India 0.9%); Germany (gap $858.0M, India 0.5%); Japan (gap $431.0M, India 0.1%) |
| 4 | 080132 | Cashew nuts, shelled | Nuts & seeds | 4,863.3 | 6.9% | 4,526.4 | 4,237.7 | 66 | USA (gap $856.1M, India 0.3%); Germany (gap $613.0M, India 1.9%); Türkiye (gap $270.9M, India 0.1%) |
| 5 | 120740 | Sesame seeds | Nuts & seeds | 4,345.8 | 9.1% | 3,949.8 | 3,586.8 | 35 | China (gap $1,924.7M, India 1.4%); Türkiye (gap $368.2M, India 0.3%); Japan (gap $302.6M, India 0.0%) |
| 6 | 121190 | Herbs and plants for pharmacy (incl. psyllium) | Herbs | 4,490.4 | 10.8% | 4,004.5 | 3,404.1 | 73 | Germany (gap $708.0M, India 9.7%); Japan (gap $291.3M, India 2.7%); China (gap $197.1M, India 6.8%) |
| 7 | 630260 | Cotton terry towels | Crafts & textiles | 5,773.3 | 25.2% | 4,317.8 | 2,623.6 | 72 | Japan (gap $493.9M, India 5.3%); Germany (gap $337.9M, India 12.3%); France (gap $193.5M, India 18.7%) |
| 8 | 090240 | Black tea, bulk | Tea & plantation | 3,328.4 | 22.5% | 2,579.0 | 1,998.9 | 41 | Pakistan (gap $614.3M, India 0.0%); Egypt (gap $241.4M, India 0.7%); United Kingdom (gap $193.8M, India 21.8%) |
| 9 | 711790 | Imitation jewellery | Crafts & textiles | 1,980.0 | 2.9% | 1,923.1 | 1,826.8 | 69 | Saudi Arabia (gap $225.2M, India 0.3%); USA (gap $247.0M, India 3.6%); France (gap $121.5M, India 4.5%) |
| 10 | 090411 | Black pepper, raw | Spices | 1,917.9 | 3.9% | 1,843.4 | 1,609.2 | 58 | USA (gap $359.5M, India 4.9%); Germany (gap $184.7M, India 4.0%); Morocco (gap $71.3M, India 0.2%) |
| 11 | 090230 | Black tea, retail packs (<= 3 kg) | Tea & plantation | 1,702.1 | 8.0% | 1,566.4 | 1,476.5 | 67 | Saudi Arabia (gap $125.2M, India 2.5%); USA (gap $132.6M, India 18.7%); Germany (gap $88.4M, India 4.1%) |
| 12 | 091011 | Ginger, raw | Spices | 1,132.5 | 5.4% | 1,071.3 | 974.4 | 49 | Netherlands (gap $159.1M, India 0.1%); USA (gap $137.5M, India 3.3%); Japan (gap $89.9M, India 0.2%) |
| 13 | 091099 | Other spices (fenugreek, etc.) | Spices | 1,158.8 | 9.8% | 1,045.2 | 912.2 | 58 | Saudi Arabia (gap $162.8M, India 5.6%); USA (gap $117.5M, India 12.8%); Germany (gap $72.3M, India 4.8%) |
| 14 | 090421 | Chillies, dried (raw) | Spices | 1,719.4 | 55.0% | 773.4 | 623.9 | 28 | USA (gap $195.1M, India 14.3%); Spain (gap $111.8M, India 0.9%); Mexico (gap $109.7M, India 13.5%) |
| 15 | 090422 | Chillies, crushed or ground | Spices | 1,223.4 | 20.2% | 976.7 | 546.5 | 46 | Germany (gap $80.6M, India 4.1%); Japan (gap $58.7M, India 1.9%); France (gap $33.3M, India 10.9%) |
| 16 | 091091 | Spice mixtures (masala / curry blends) | Spices | 670.6 | 16.5% | 559.9 | 474.7 | 31 | Germany (gap $60.6M, India 11.2%); USA (gap $63.5M, India 20.4%); Netherlands (gap $44.0M, India 5.0%) |
| 17 | 090611 | Cinnamon (Ceylon type), raw | Spices | 388.3 | 1.3% | 383.3 | 304.6 | 30 | Mexico (gap $88.5M, India 0.0%); USA (gap $61.4M, India 3.6%); Peru (gap $27.3M, India 0.0%) |
| 18 | 090510 | Vanilla | Spices | 290.4 | 0.1% | 290.1 | 271.9 | 17 | USA (gap $97.4M, India 0.0%); France (gap $76.5M, India 0.0%); Germany (gap $26.0M, India 0.0%) |
| 19 | 090710 | Cloves, raw | Spices | 327.7 | 4.2% | 313.8 | 236.4 | 25 | China (gap $34.4M, India 0.0%); Saudi Arabia (gap $32.5M, India 0.1%); Indonesia (gap $34.4M, India 0.0%) |
| 20 | 091020 | Saffron | Spices | 274.1 | 1.0% | 271.4 | 234.4 | 18 | Spain (gap $68.1M, India 0.0%); Italy (gap $20.4M, India 0.0%); China (gap $23.4M, India 0.0%) |
| 21 | 090961 | Fennel / anise / caraway seeds | Spices | 295.8 | 16.3% | 247.6 | 176.9 | 22 | Germany (gap $33.0M, India 1.8%); USA (gap $23.6M, India 22.5%); Algeria (gap $18.9M, India 1.9%) |
| 22 | 090620 | Cinnamon, crushed or ground | Spices | 226.4 | 3.7% | 218.2 | 175.6 | 19 | USA (gap $63.8M, India 3.8%); Germany (gap $18.7M, India 0.5%); Netherlands (gap $14.7M, India 0.2%) |
| 23 | 091012 | Ginger, crushed or ground | Spices | 194.5 | 14.3% | 166.7 | 116.9 | 13 | Japan (gap $25.3M, India 0.3%); Malaysia (gap $19.3M, India 1.3%); Netherlands (gap $11.4M, India 7.4%) |
| 24 | 090921 | Coriander seeds, raw | Spices | 179.0 | 26.9% | 130.8 | 87.9 | 16 | Indonesia (gap $19.1M, India 1.5%); Pakistan (gap $12.1M, India 0.0%); Sri Lanka (gap $9.4M, India 6.1%) |
| 25 | 090811 | Nutmeg, raw | Spices | 138.7 | 12.4% | 121.4 | 78.8 | 7 | China (gap $56.3M, India 0.0%); Germany (gap $7.5M, India 0.5%); Italy (gap $3.9M, India 2.3%) |
| 26 | 570110 | Hand-knotted woollen carpets | Crafts & textiles | 551.2 | 44.8% | 304.4 | 74.4 | 9 | Japan (gap $17.4M, India 4.6%); Italy (gap $14.6M, India 20.2%); Switzerland (gap $12.5M, India 21.5%) |
| 27 | 090931 | Cumin seeds, raw | Spices | 497.8 | 68.5% | 156.6 | 68.2 | 2 | Pakistan (gap $48.6M, India 0.0%); Algeria (gap $19.6M, India 23.5%) |
| 28 | 330124 | Peppermint essential oil | Essential oils | 162.5 | 31.2% | 111.8 | 67.9 | 12 | Japan (gap $11.1M, India 3.8%); China (gap $10.8M, India 22.5%); Netherlands (gap $9.5M, India 13.7%) |
| 29 | 080131 | Cashew nuts, in shell | Nuts & seeds | 2,776.5 | 0.1% | 2,772.6 | 45.4 | 10 | China (gap $11.9M, India 0.0%); Thailand (gap $7.5M, India 0.0%); Kazakhstan (gap $4.3M, India 0.0%) |
| 30 | 741810 | Copper / brass table and kitchen articles | Crafts & textiles | 131.1 | 19.9% | 105.0 | 33.0 | 8 | Malaysia (gap $3.9M, India 0.5%); Italy (gap $4.2M, India 11.7%); Netherlands (gap $4.8M, India 11.4%) |
| 31 | 091030 | Turmeric | Spices | 412.2 | 67.2% | 135.3 | 21.4 | 2 | China (gap $19.6M, India 1.7%); Belgium (gap $1.8M, India 24.7%) |
| 32 | 090922 | Coriander, crushed or ground | Spices | 59.4 | 39.7% | 35.8 | 8.0 | 2 | Nigeria (gap $3.7M, India 4.4%); Germany (gap $4.3M, India 8.4%) |
| 33 | 330125 | Other mint oils | Essential oils | 231.7 | 62.9% | 86.1 | 6.0 | 2 | Netherlands (gap $3.0M, India 23.8%); China, Hong Kong SAR (gap $3.0M, India 0.0%) |

## Top 30 product-country opportunities

| # | HS | Product | Importing country | Data year | Market $M | From India $M | Gap (others) $M | India share | Import CAGR | Score |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 120740 | Sesame seeds | China | 2025 | 1,952.7 | 27.9 | 1,924.7 | 1.4% | 13.1% | 2,160.6 |
| 3 | 420221 | Leather handbags | USA | 2025 | 2,300.0 | 80.9 | 2,219.1 | 3.5% | -2.4% | 2,127.9 |
| 4 | 420221 | Leather handbags | China | 2025 | 2,158.7 | 9.5 | 2,149.2 | 0.4% | -11.7% | 1,893.5 |
| 5 | 442199 | Other wooden articles (handicrafts) | USA | 2025 | 1,578.0 | 13.6 | 1,564.4 | 0.9% | 5.7% | 1,645.8 |
| 6 | 100630 | Milled rice (incl. basmati) | Philippines | 2025 | 1,573.3 | 18.9 | 1,554.4 | 1.2% | 2.6% | 1,584.9 |
| 7 | 420221 | Leather handbags | France | 2025 | 1,500.8 | 53.1 | 1,447.7 | 3.5% | -5.0% | 1,351.6 |
| 8 | 420221 | Leather handbags | China, Hong Kong SAR | 2025 | 1,475.8 | 4.6 | 1,471.2 | 0.3% | -11.8% | 1,295.2 |
| 9 | 100630 | Milled rice (incl. basmati) | USA | 2025 | 1,562.4 | 389.7 | 1,172.7 | 24.9% | 8.2% | 1,110.5 |
| 10 | 420221 | Leather handbags | Italy | 2025 | 1,096.3 | 16.6 | 1,079.6 | 1.5% | -2.4% | 1,045.5 |
| 11 | 100630 | Milled rice (incl. basmati) | China | 2025 | 1,091.2 | 96.9 | 994.3 | 8.9% | 2.6% | 974.8 |
| 12 | 420221 | Leather handbags | Rep. of Korea | 2025 | 1,080.2 | 11.0 | 1,069.2 | 1.0% | -10.1% | 956.4 |
| 13 | 442199 | Other wooden articles (handicrafts) | Germany | 2025 | 862.5 | 4.5 | 858.0 | 0.5% | 9.3% | 935.6 |
| 14 | 121190 | Herbs and plants for pharmacy (incl. psyllium) | Germany | 2025 | 783.8 | 75.8 | 708.0 | 9.7% | 34.5% | 906.1 |
| 16 | 080132 | Cashew nuts, shelled | USA | 2025 | 858.7 | 2.6 | 856.1 | 0.3% | 0.9% | 862.7 |
| 17 | 420221 | Leather handbags | Japan | 2025 | 865.9 | 1.1 | 864.8 | 0.1% | -3.9% | 830.2 |
| 18 | 080132 | Cashew nuts, shelled | Germany | 2025 | 625.2 | 12.1 | 613.0 | 1.9% | 21.7% | 738.6 |
| 20 | 420221 | Leather handbags | Germany | 2025 | 716.5 | 52.6 | 663.9 | 7.3% | 1.8% | 651.1 |
| 21 | 420221 | Leather handbags | China, Macao SAR | 2025 | 803.3 | 0.3 | 803.0 | 0.0% | -20.0% | 642.0 |
| 22 | 090240 | Black tea, bulk | Pakistan | 2025 | 614.4 | 0.1 | 614.3 | 0.0% | 3.4% | 635.0 |
| 23 | 100630 | Milled rice (incl. basmati) | Japan | 2025 | 657.5 | 10.8 | 646.6 | 1.7% | -5.6% | 605.5 |
| 24 | 420221 | Leather handbags | United Kingdom | 2025 | 652.2 | 61.2 | 591.0 | 9.4% | -5.6% | 531.9 |
| 25 | 100630 | Milled rice (incl. basmati) | France | 2025 | 557.0 | 36.4 | 520.6 | 6.5% | 5.4% | 530.9 |
| 27 | 090411 | Black pepper, raw | USA | 2025 | 377.9 | 18.5 | 359.5 | 4.9% | 38.7% | 486.4 |
| 29 | 630260 | Cotton terry towels | Japan | 2025 | 521.6 | 27.8 | 493.9 | 5.3% | -4.9% | 457.0 |
| 30 | 100630 | Milled rice (incl. basmati) | Germany | 2025 | 511.3 | 75.7 | 435.6 | 14.8% | 8.6% | 438.0 |
| 31 | 442199 | Other wooden articles (handicrafts) | Japan | 2025 | 431.3 | 0.4 | 431.0 | 0.1% | 0.9% | 434.7 |
| 32 | 442199 | Other wooden articles (handicrafts) | China | 2025 | 412.8 | 0.6 | 412.2 | 0.1% | 4.9% | 431.9 |
| 33 | 420221 | Leather handbags | Spain | 2025 | 451.3 | 35.1 | 416.2 | 7.8% | 7.3% | 429.4 |
| 34 | 420221 | Leather handbags | Singapore | 2025 | 554.5 | 1.7 | 552.8 | 0.3% | -22.7% | 426.7 |
| 35 | 442199 | Other wooden articles (handicrafts) | France | 2025 | 403.6 | 1.5 | 402.2 | 0.4% | 0.2% | 402.2 |
