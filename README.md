# India Export Lead Agent & ExportLead App

Two tools that use the same public data:

- **ExportLead app** - a local web app to find, qualify and track export buyers. It combines named U.S. importers, Malaysia spice buyers, Europe market data, a product score, checked contact routes, offer email drafts and a simple pipeline tracker. Give it **any product name or 6-digit HS code** and it scrapes live public importer data, checks company websites for public contacts and adds the leads to your workspace. You can also upload your own **TDB (The Dollar Business) export files** to find potential buyers and import trends, and use an optional **AI analyst** with your own API key.
- **Command-line agent** - builds and refreshes the market-gap reports, buyer lists and Excel workbooks.

No API keys or paid accounts are needed. Everything runs on your computer.

## Run the lead app

From this folder:

```bash
python -m app
```

Open **http://127.0.0.1:8765** in your browser. On Windows, you can also double-click `start_exportlead.bat`.

Useful options:

```bash
python -m app --port 8766     # use another port
python -m app --open          # open the app in your default browser
```

What the app gives you:

- **Overview** - total leads, Priority A buyers, public contact routes, pipeline stages and follow-up reminders.
- **Generate leads** - type any product (for example `ceramic tiles`, `solar panels`, `leather handbags`) or a 6-digit HS code. The app matches the HS code from the official UN Comtrade HS list, reads the public ImportDoor page for that HS code (top 10 U.S. importers), checks company websites for public emails and phones in parallel, scores every buyer and saves the list. Saved live lists stay on this computer; open one to filter Buyer leads by its HS code. ImportDoor covers U.S. importers only.
- **Product score** - compare 64 products (the 33 built-in HS codes plus the products from your handwritten notes) on U.S. buyers, suppliers seen, shipment records, value per kg, Europe market size and India share, and the margin and invoice value from your notes. Open a product for the score checks, top U.S. importers, top European countries and Europe buyer links. Europe buyer links open in your browser; the app does not scrape Europages.
- **TDB data** - upload a CSV, TSV or Excel export from your paid TDB account. Map the columns, import the file, then see potential buyers ranked by a clear score, monthly import trends, top products, buyer countries and suppliers. Filter by HS code, buyer country or text, open a buyer for details, and export the ranked buyers to CSV. An optional AI analyst can explain the data and answer questions.
- **Buyer leads** - search and filter by product group, priority and status. Open a buyer for contacts, website, supplier links, shipment counts and pitch angle.
- **Offer email** - pick a chilli, pepper, general spice or general product template. The draft fills the buyer name and product. Copy it or open it in your own mail app.
- **Pipeline** - set status (New, Contacted, Replied, Sample sent, Quotation sent, Won, Lost), notes and a follow-up date. Changes save to `data/pipeline.json` on this computer.
- **Market gaps** - 1,145 product-country targets ranked by import gap, India share and growth. Use the region filter to show Europe, the United States or other regions.
- **Export CSV** - download every lead with its saved status, notes and follow-up date.
- **Outreach playbook** - the 10-step routine, pre-send checklist, Europe buyer steps and data limits.

The app reads the CSV files in `reports/` for its built-in catalog. If those files are missing, run `python -m agent.run buyers` first. Live generated lists are saved in `data/generated_leads.json` and merged into the same workspace. The app does not send email, log in anywhere, bypass CAPTCHAs or buy data.

### How live lead generation works

1. **HS match** - product words map to HS codes with a curated alias list plus a lexical search over the official UN Comtrade HS reference (`data/cache/hs_codes.json`, downloaded once). A 6-digit code can also be entered directly. If no HS code matches, the app says so and suggests a simpler name or an HS code.
2. **Importer scan** - the app reads `https://importdoor.com/products/<HS6>` and parses the top 10 U.S. importers, shipment counts, supplier links, main origin countries, U.S. ports and import trend. The HTML is cached for 7 days in `data/cache/importdoor/`.
3. **Contact check** - for each importer, the app guesses and verifies the company domain, then reads the home and contact/about pages for public emails and phones. Lookups run in parallel (8 workers) and use a 14-day cache in `data/cache/contacts.json`; fetched pages are cached for 7 days in `data/cache/web_pages/`. Emails are kept only from the company's own domain, and phones only in US/Canada format.
4. **Score and save** - Priority A = public contact found and at least 25 shipment links seen. Priority B = a contact, or 100+ shipment links. Priority C = verify first, including names that look like warehouses or logistics firms. Contacts from websites are marked "verify before use".

Speed: a first search for a new product usually takes about 5-20 seconds (ImportDoor page plus website checks). A repeat search with cached data takes under 1 second. Tick **Fresh lookup** or press **Refresh** on a saved list to skip the caches. One job runs at a time, so the public sites are not flooded.

Live coverage is honest, not complete: ImportDoor publishes only the top 10 importers per HS code, many company websites hide email addresses or block automated requests, and some names are logistics providers. Each HS page has up to 10 U.S. buyers; run the alternative HS codes shown in the result to find more. Always verify a company and contact before outreach.

### Product score and Europe data

The **Product score** view uses local cached data only:

- **Your notes** - average profit margin (APM), average invoice value (AIV) in lakh INR, product type and the repeat/one-time matrix. These are the figures you wrote in your notes. They are not verified.
- **United States** - buyer count, suppliers seen and shipment records from the public ImportDoor page for the HS code. Supplier count is the distinct suppliers seen on that page, not a full market count.
- **Europe** - import value, India share, growth and value per kg for EU27 + United Kingdom + Switzerland + Norway + Iceland + Türkiye, from cached UN Comtrade data. The top five European countries for each HS code are shown in the product card.
- **Value per kg** - world import value divided by net weight, from UN Comtrade. It shows which products can carry value in a small trial order.
- **Fit score** - average of up to six checks, each 1 to 5: U.S. buyers, Europe market, supplier competition, value per kg, repeat movement and margin from your notes. It is a guide, not a forecast.

Europe importer names: EU customs records do not name importers publicly, so the app cannot list EU buyers like it lists U.S. importers. The product card gives the top European markets and links to public routes: Europages search, EU Access2Markets, Anuga, SIAL, Biofach and ITC Trade Map. The app never scrapes those sites.

The product score cache is in `data/cache/comtrade_weights.json` (value and net weight by reporter) and `data/cache/importdoor/` (U.S. supplier and shipment counts).

### TDB data upload and AI analyst

The **TDB data** view loads files that you export yourself from your paid TDB (The Dollar Business EX-IM) account. The app does not log in to TDB, scrape it or bypass any access control. Check that your TDB plan allows you to store and use the exported data.

1. **Upload** - choose a CSV, TSV or Excel (.xlsx) file up to 35 MB, or drag it onto the upload box. The app finds the header row and shows a preview.
2. **Map columns** - the app guesses the columns from common names (importer, supplier, HS code, product, date, value, quantity, country, port, email, phone, website, address). Change any mapping. Buyer / importer is required.
3. **Import** - rows are saved in `data/tdb.db` on this computer. You can load more than one dataset and remove a dataset at any time.
4. **Analyse** - the app groups shipments by buyer and shows:
   - **Potential buyers** with a 0-100 score from shipments, recency, supplier count, value and recent growth. Click a row for contact fields, top suppliers and products.
   - **Import trends** - shipments and value per month for the last 24 months in the view.
   - **Top products, buyer countries and suppliers**.
   - **Filters** for HS code, buyer country and text search, plus a CSV export of the ranked buyers.

The score is a guide from your file only. A company in trade data can be a buyer, a trader or a forwarder. Verify product fit and contact details before outreach.

**AI analyst (optional):** open **AI settings** in the TDB data view. Choose a preset (OpenAI, OpenRouter, Groq, local Ollama, or a custom OpenAI-compatible API), enter the base URL, model and API key, then save. The key is stored only in `data/ai_settings.json` on this computer and is never sent back to the browser. You can also set `EXPORTLEAD_AI_KEY`, `EXPORTLEAD_AI_URL` and `EXPORTLEAD_AI_MODEL` in the environment. Click **Test connection**, then **Analyze this data** or type a question and click **Ask AI**. Only a summary of the selected dataset (totals, trends, top buyers and products) goes to the AI provider when you click a button. AI answers can be wrong; check every name and number against your file. Local Ollama needs no key and keeps the data on this computer.

## Requirements

- Python 3.10 or newer (standard library only for the app)
- `pypdf` only if you want the agent to read Spices Board PDFs: `pip install pypdf`
- `openpyxl` for the Excel pack, shortlist and TDB Excel uploads: `pip install openpyxl`

## Run

From this folder:

```bash
python -m agent.run all              # run both parts and build the Excel pack (uses cache when available)
python -m agent.run opportunities    # market gaps only
python -m agent.run buyers           # importer lists only
python -m agent.run pack             # build the Excel pack from existing reports
python -m agent.run shortlist        # build the chilli & black pepper US buyer shortlist workbook
python -m agent.run all --refresh    # ignore cache and download again
```

The first opportunities run takes about 10-20 minutes on the free UN Comtrade public API because requests are spaced out to respect its rate limit. If the run stops part-way (for example on a network error), run it again: it skips everything already saved in `data/cache/` and continues. Later runs use the cache and are fast.

## Outputs (in `reports/`)

| File | What it contains |
|---|---|
| `India_Export_Opportunities_Pack.xlsx` | One Excel workbook with everything: summary, spice gaps, all target gaps, all pairs, product summary, US importers, US buyer links, Malaysia buyers, buyer sources. |
| `Chilli_BlackPepper_US_Shortlist.xlsx` | Focused US buyer shortlist for dried chilli and black pepper: buyer tiers, verified contacts, incumbent suppliers, market facts, offer emails, action plan and tracker. |
| `report.html` | Open this in a browser. Two tables: best products, best product-country pairs. |
| `REPORT.md` | The same report as Markdown. |
| `opportunities.csv` | Every product-country pair with market size, imports from India, gap, India share, import growth and score. |
| `product_summary.csv` | One row per product, ranked by "target gap" (gap in markets where India's share is 25% or less). |
| `us_importers.csv` | Named U.S. importers for each product, from public ImportDoor pages. |
| `us_buyer_supplier_pairs.csv` | Supplier -> U.S. importer links with shipment counts. |
| `spices_board_leads.csv` | Importer leads (company, email, phone) extracted from official Spices Board brochures. |
| `buyer_sources.md` | Links to the official brochures, directories, trade data tools and trade shows. |

## How the numbers work

- Source: UN Comtrade public preview API. Each row is the importing country's own reported imports (annual, USD, HS 6-digit, latest year with data among 2023-2025).
- **Gap** = imports from the world minus imports from India. It is money the country spends on suppliers other than India.
- **India share** = imports from India / total imports.
- **Import CAGR** = yearly growth of total imports from the earliest year with data to the latest.
- **Target market** = recent data (2024 or 2025), market of at least $2M and India share of 25% or less. Rows with older data stay in the CSV but are not flagged.
- **Score** = Gap x (1 + growth, clamped -25% to +60%) x (1 - 0.5 x India share). It is a ranking helper, not a prediction.

## Limits and honest notes

- The free Comtrade API returns preview data (max 500 rows per call, about 1 call per second). The agent caches every response in `data/cache/comtrade/`.
- Comtrade data is reported by each country. Some countries report late, use different values (FOB/CIF) or miss partner details. Always check a row before acting on it.
- "Gap" does not prove that buyers want to switch to India. It shows where demand is big and India is weak. Check tariffs, quality standards, quotas and prices for your product before you invest.
- The agent does not send emails, does not log in, and does not buy anything.
- Spices Board brochures are public government documents, but contact details can be old. Verify them. When you email buyers, follow anti-spam laws (for example CAN-SPAM in the US and GDPR in the EU) and keep messages relevant.
- ImportDoor pages are public summaries. The agent reads the public page only, one request per product, and saves the HTML in `data/cache/importdoor/`. For full contact details, use ImportDoor's own plan or a paid trade-data tool. ImportDoor assigns HS codes to cargo descriptions automatically, so a list can contain a few unrelated companies. Check each buyer before you contact it.
- Product score limits: APM and AIV come from your notes and are not verified. Supplier counts are the distinct suppliers seen on the ImportDoor page, not a full market count. Europe totals use the reporters cached from UN Comtrade; some countries report late. Value per kg can be distorted by mixed HS codes, re-exports and estimated weights. Europe buyer names are not in public EU customs records; use the links in the product card and verify each company.
- TDB data limits: the app does not know your exact TDB export layout, so check the column mapping and preview before import. Trade records can have spelling variants, agents, traders or forwarders, and values may be in different currencies or units. The buyer score is a simple ranking helper, not proof of interest. Uploaded files and the local database stay in `data/`; remove datasets you no longer need.
- AI limits: AI answers come from a summary of your data and can be wrong or incomplete. The app sends data only when you click an AI button. Your provider's terms and privacy rules apply. Do not upload data you are not allowed to share.
- EU-specific rules: before you quote an EU buyer, check the EU tariff, labelling rules, pesticide residue limits and due-diligence rules for your product on EU Access2Markets. For wood, coffee, cocoa, palm, soy and rubber, the EU Deforestation Regulation can apply.
- Low India share can have policy causes. For example, India restricted non-basmati rice exports, so the low Indian share for rice in some markets is a policy result, not proof of missing competitiveness. Vanilla and saffron show almost no Indian supply because India is not a major producer. Check the reason behind a gap before you invest.
- The free UN Comtrade API also has a call quota. When the quota is empty the API says when it refills. The agent waits and continues automatically, so a first full run can pause for a few minutes.

## Add or change products

Edit `agent/products.py`:

```python
{"hs": "090421", "name": "Chillies, dried (raw)", "category": "Spices"},
```

Use any 6-digit HS code (HS 2022). Delete the JSON files in `data/cache/comtrade/` or run with `--refresh` to fetch new data.

## Project layout

```
agent/
  products.py        product watchlist, years, country codes
  comtrade.py        UN Comtrade client (cache, rate limit, retries)
  opportunities.py   ranking, scoring, CSV/MD/HTML reports
  buyers.py          ImportDoor + Spices Board buyer finder
  pack.py            builds the Excel workbook from the reports
  shortlist.py       builds the chilli & black pepper US buyer shortlist workbook
  run.py             command line entry point
app/
  __main__.py        starts the app: python -m app
  server.py          local HTTP server (127.0.0.1) and small JSON API
  leads.py           joins the report CSVs into the lead catalog; merges live lists
  store.py           saves pipeline status, notes and follow-up dates
  hs_lookup.py       product name -> HS code lookup (official HS reference + aliases)
  product_score.py   product score: notes data + U.S. and Europe market data
  tdb.py             TDB upload, column mapping, SQLite storage, buyer analysis and CSV export
  ai.py              optional OpenAI-compatible AI settings and analyst client
  web_scrape.py      polite page fetch, company website/contact discovery, caches
  generator.py       background lead jobs, ImportDoor table parser, lead scoring
  static/
    index.html       app shell
    styles.css       interface styles
    app.js           filters, buyer profile, live generation, offer drafts and pipeline
start_exportlead.bat Windows double-click launcher
data/cache/          downloaded data (safe to delete; rebuilt on next run)
data/generated_leads.json  saved live lead lists (created on first generation)
data/pipeline.json   your saved pipeline (created on first save)
data/tdb.db          uploaded TDB datasets and shipments (created on first import)
data/ai_settings.json  AI base URL, model and key (created on first save)
reports/             generated reports
```
