# Where to find buyers (importers and brokers)

Use these together: the CSVs give you named companies, and the directories below give you contacts, shipment history and more names.

## 1. Official Spices Board of India buyer lists (free)

Leads extracted by the agent: **31** (see `reports/spices_board_leads.csv`). These come from public Spices Board 'Buyer Seller Meet' brochures. Always verify an email/phone before you write to a buyer.

| Brochure | Status | Leads | Link |
|---|---|---|---|
| 2 BSM  GUNA-brochure.pdf | text found, no importer list matched | 0 | [open](https://indianspices.com/sites/default/files/2%20BSM%20%20GUNA-brochure.pdf) |
| Invitation letter BSM madekari web upload.pdf | error: Stream has ended unexpectedly | 0 | [open](https://indianspices.com/sites/default/files/Invitation%20letter%20BSM%20madekari%20web%20upload.pdf) |
| 1 MUMBAI BSM BROCHURE.pdf | text found, no importer list matched | 0 | [open](https://indianspices.com/sites/default/files/1%20MUMBAI%20BSM%20BROCHURE.pdf) |
| BSM CHINA-NEW.pdf | text found, no importer list matched | 0 | [open](https://indianspices.com/sites/default/files/BSM%20CHINA-NEW.pdf) |
| brochure nizamabad.pdf | scanned PDF - needs manual reading | 0 | [open](https://indianspices.com/sites/default/files/brochure%20nizamabad.pdf) |
| BSM Broucher Madekeri Coorg.pdf | text found, no importer list matched | 0 | [open](https://indianspices.com/sites/default/files/BSM%20Broucher%20Madekeri%20Coorg.pdf) |
| 2 Buyer Seller Meet Madikeri.pdf | text found, no importer list matched | 0 | [open](https://indianspices.com/sites/default/files/2%20Buyer%20Seller%20Meet%20Madikeri.pdf) |
| bsm hubballi.pdf | text found, no importer list matched | 0 | [open](https://indianspices.com/sites/default/files/bsm%20hubballi.pdf) |
| BSM PADERU-curve.pdf | text found, no importer list matched | 0 | [open](https://indianspices.com/sites/default/files/BSM%20PADERU-curve.pdf) |
| BSM PADERU BROCHURE final.pdf | text found, no importer list matched | 0 | [open](https://indianspices.com/sites/default/files/BSM%20PADERU%20BROCHURE%20final.pdf) |
| BSM SAFFRON BROCHURE.pdf | text found, no importer list matched | 0 | [open](https://indianspices.com/sites/default/files/BSM%20SAFFRON%20BROCHURE.pdf) |
| BSM-UAE.pdf | scanned PDF - needs manual reading | 0 | [open](https://www.indianspices.com/sites/default/files/BSM-UAE.pdf) |
| BSM MALAYSIA-BROCHURE.pdf | parsed | 31 | [open](https://www.indianspices.com/sites/default/files/BSM%20MALAYSIA-BROCHURE.pdf) |
| BSM CHINA 2024.pdf | scanned PDF - needs manual reading | 0 | [open](https://www.indianspices.com/sites/default/files/BSM%20CHINA%202024.pdf) |
| BSM CHINA-NEW.pdf | text found, no importer list matched | 0 | [open](https://www.indianspices.com/sites/default/files/BSM%20CHINA-NEW.pdf) |

Scanned brochures (UAE, China) contain importer names and contacts as images. Open them in a PDF viewer and read the importer list pages, or run OCR on them.
More Spices Board trade meets and market reports: https://indianspices.com/trade/bsm

## 2. Named U.S. importers by product (free summaries)

- ImportDoor: product pages list top U.S. importers and supplier links for each HS6 code. The agent saved these in `reports/us_importers.csv` and `reports/us_buyer_supplier_pairs.csv`.
  Example: https://importdoor.com/products/090422
  Note: ImportDoor assigns HS codes to customs cargo descriptions automatically. A few names in a list can belong to another product (for example unrelated firms under HS 091091). Check that an importer fits your product before you contact it.
- ImportYeti (free): search U.S. importers and suppliers from customs bills of lading. https://www.importyeti.com
- ImportInfo (free search, paid details): https://www.importinfo.com

## 3. Commercial trade-data tools (paid; good for contacts and volumes)

- Volza - buyers, suppliers and shipment counts by product and country. https://www.volza.com
- TradeAtlas - importer/exporter search with API. https://www.tradeatlas.com
- Descartes Datamyne - U.S. and other customs bill-of-lading data. https://www.datamyne.com
- ImportGenius - U.S. and global customs data. https://www.importgenius.com

## 4. Directories and events where buyers look for suppliers

- Spice exporters/importers directory: https://spiceexportersdirectory.com
- Gulfood (Dubai, food trade show, huge spice buyer base): https://www.gulfood.com
- SIAL (Paris) and Anuga (Cologne) - EU food buyers: https://www.sialparis.com , https://www.anuga.com
- American Spice Trade Association (U.S. spice importers/processors): https://www.astaspice.org
- European Spice Association: https://www.esa-spices.org
- Indian embassy commercial wings and Spices Board overseas offices can introduce verified buyers.

## 5. How to use this list

1. Pick a product-country pair from `reports/opportunities.csv` where the gap is large and India's share is low.
2. Open the matching rows in `reports/us_importers.csv` / `reports/spices_board_leads.csv`.
3. Find the buying or procurement contact on the company website or LinkedIn.
4. Send a short offer: product, grade, packing, price basis (FOB/CIF), MOQ and sample availability.
5. Track replies in a simple sheet. A lead is only a lead until the buyer answers.
