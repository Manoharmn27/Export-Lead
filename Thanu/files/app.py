from pathlib import Path
from typing import Any
import inspect
import json
import uuid
import html
import asyncio

import pandas as pd

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, HttpUrl, Field

# --------------------------------------------------
# IMPORT YOUR PROJECT FILES (handles common filenames)
# --------------------------------------------------

try:
    from scrapper_agent import ScraperAgent
except ImportError:
    from scrapper_agent import ScraperAgent

try:
    from filters import FilterEngine
except ImportError:
    from filters import FilterEngine

from node3_agents import (
    SnapshotWormAgent,
    CurrencyStripperAgent,
)

# --------------------------------------------------
# APP CONFIGURATION
# --------------------------------------------------

app = FastAPI(
    title="Invictus Core - Node 3",
    description="Website crawling, trade-data discovery, filtering and audit",
    version="3.1.0",
)

DOWNLOAD_DIR = Path("data_downloads").resolve()
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

file_registry: dict[str, dict] = {}
filtered_registry: dict[str, pd.DataFrame] = {}
filtered_metadata: dict[str, dict] = {}

worm_store: dict[str, bytes] = {}

snapshot_agent = SnapshotWormAgent(worm_store=worm_store)


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class CrawlRequest(BaseModel):
    url: HttpUrl


class FilterRequest(BaseModel):
    file_id: str
    filters: dict[str, Any] = Field(default_factory=dict)
    page: int = 1
    page_size: int = 15


# --------------------------------------------------
# FILE REGISTRATION
# --------------------------------------------------

def register_file(file_path: Path, filename: str | None = None):
    file_path = file_path.resolve()

    if not file_path.exists() or not file_path.is_file():
        raise ValueError("File does not exist.")

    file_id = str(uuid.uuid4())

    file_info = {
        "file_id": file_id,
        "filename": filename or file_path.name,
        "path": str(file_path),
        "size_bytes": file_path.stat().st_size,
        "extension": file_path.suffix.lower(),
    }

    file_registry[file_id] = file_info

    return {
        key: value
        for key, value in file_info.items()
        if key != "path"
    }


def register_downloaded_files(results: dict) -> list:
    registered = []

    files = results.get("downloaded_files", [])

    for item in files:

        if isinstance(item, str):
            file_path = Path(item)
            file_name = file_path.name

        elif isinstance(item, dict):
            file_path = Path(
                item.get("path")
                or item.get("filepath")
                or item.get("file_path")
                or item.get("local_path")
                or ""
            )

            file_name = (
                item.get("filename")
                or item.get("name")
                or file_path.name
            )

        else:
            continue

        try:
            file_path = file_path.resolve()

            if not file_path.is_relative_to(DOWNLOAD_DIR):
                continue

            if not file_path.exists() or not file_path.is_file():
                continue

            registered.append(register_file(file_path, file_name))

        except (OSError, ValueError):
            continue

    return registered


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.get("/", response_class=HTMLResponse)
async def home():

    return """
<!DOCTYPE html>
<html>
<head>
<title>Invictus Core - Node 3</title>

<meta name="viewport" content="width=device-width, initial-scale=1">

<style>

body {
    font-family: Arial, sans-serif;
    background: #101827;
    color: white;
    padding: 20px;
}

.container {
    max-width: 1200px;
    margin: auto;
    background: #1e293b;
    padding: 25px;
    border-radius: 12px;
}

input, select {
    padding: 10px;
    margin: 5px;
    border-radius: 5px;
    border: none;
    max-width: 95%;
}

button {
    padding: 10px 16px;
    margin: 5px;
    background: #3b82f6;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
}

button:hover {
    background: #2563eb;
}

button:disabled {
    background: #64748b;
    cursor: not-allowed;
}

table {
    border-collapse: collapse;
    margin-top: 15px;
    width: 100%;
}

.table-wrapper {
    overflow-x: auto;
}

th, td {
    padding: 9px;
    border: 1px solid #475569;
    text-align: left;
    white-space: nowrap;
}

th {
    background: #334155;
}

.section {
    margin-top: 25px;
    padding: 15px;
    background: #0f172a;
    border-radius: 8px;
}

.status {
    color: #93c5fd;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

a {
    color: #93c5fd;
}

pre {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.filter-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 5px;
}

</style>
</head>

<body>

<div class="container">

<h1>Invictus Core — Node 3</h1>

<!-- STAGE 1 -->

<div class="section">

<h2>Stage 1: Website Crawling</h2>

<input
    id="url"
    style="width:75%"
    placeholder="Enter website URL (https://example.com)"
>

<button onclick="crawl()">Start Agent</button>

<pre id="crawlResults" class="status"></pre>

</div>


<!-- STAGE 2 -->

<div class="section">

<h2>Stage 2: Upload or Select Data</h2>

<h3>Upload CSV / Excel / JSON</h3>

<input
    type="file"
    id="uploadFile"
    accept=".csv,.xlsx,.xls,.json"
>

<button onclick="uploadFile()">Upload File</button>

<pre id="uploadStatus" class="status"></pre>

<hr>

<h3>Downloaded Files</h3>

<select id="fileSelect">
    <option value="">Select a file</option>
</select>

<button onclick="refreshFiles()">Refresh Files</button>

<div id="filesList"></div>

</div>


<!-- STAGE 3 -->

<div class="section">

<h2>Stage 3: Trade Data Filters</h2>

<p>Enter only the filters you want to apply.</p>

<div class="filter-grid">

<input id="hs_code" placeholder="HS Code">

<input id="product" placeholder="Product Description">

<input id="seller_country" placeholder="Seller Country">

<input id="buyer_country" placeholder="Buyer Country">

<input id="seller_city" placeholder="Seller City">

<input id="buyer_city" placeholder="Buyer City">

<input id="quantity_operator" placeholder="Quantity operator: >, >=, <, <=">

<input id="quantity_value" type="number" placeholder="Quantity (kg)">

<input id="unit_price_operator" placeholder="Unit price operator">

<input id="unit_price_value" type="number" placeholder="Unit Price">

<input id="value_operator" placeholder="Trade value operator">

<input id="value_value" type="number" placeholder="Trade Value">

</div>

<button onclick="applyFilters()">Apply Filters</button>

<pre id="filterStatus" class="status"></pre>

</div>


<!-- STAGE 4 -->

<div class="section">

<h2>Stage 4: Validated Results</h2>

<div id="summary"></div>

<div id="tableContainer" class="table-wrapper"></div>

<button id="previousButton" onclick="previousPage()">Previous</button>

<span id="pageInfo"></span>

<button id="nextButton" onclick="nextPage()">Next</button>

<br><br>

<button onclick="downloadCSV()">Download Filtered CSV</button>

<button onclick="viewJSON()">View JSON</button>

<button onclick="viewAudit()">View Audit</button>

<pre id="jsonResults"></pre>

<pre id="auditResults"></pre>

</div>

</div>


<script>

let currentFileId = null;
let currentResultId = null;
let currentPage = 1;
let pageSize = 15;
let totalPages = 1;


// --------------------------------------------------
// CRAWL WEBSITE
// --------------------------------------------------

async function crawl() {

    const url = document.getElementById("url").value.trim();

    if (!url) {
        alert("Enter a website URL.");
        return;
    }

    document.getElementById("crawlResults").textContent =
        "Agent is crawling the website. Please wait...";

    try {

        const response = await fetch("/crawl", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({url})
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Crawling failed");
        }

        document.getElementById("crawlResults").textContent =
            JSON.stringify(data, null, 2);

        await refreshFiles();

    } catch (error) {

        document.getElementById("crawlResults").textContent =
            "Error: " + error.message;
    }
}


// --------------------------------------------------
// UPLOAD FILE
// --------------------------------------------------

async function uploadFile() {

    const input = document.getElementById("uploadFile");

    if (!input.files.length) {
        alert("Choose a file first.");
        return;
    }

    const file = input.files[0];

    const formData = new FormData();

    formData.append("file", file);

    document.getElementById("uploadStatus").textContent =
        "Uploading file...";

    try {

        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed");
        }

        document.getElementById("uploadStatus").textContent =
            JSON.stringify(data, null, 2);

        input.value = "";

        await refreshFiles();

        document.getElementById("fileSelect").value =
            data.file.file_id;

    } catch (error) {

        document.getElementById("uploadStatus").textContent =
            "Error: " + error.message;
    }
}


// --------------------------------------------------
// REFRESH FILE LIST
// --------------------------------------------------

async function refreshFiles() {

    try {

        const response = await fetch("/files");

        const data = await response.json();

        const select = document.getElementById("fileSelect");

        select.innerHTML =
            '<option value="">Select a file</option>';

        let html = "";

        data.files.forEach(file => {

            const option = document.createElement("option");

            option.value = file.file_id;

            option.textContent = file.filename;

            select.appendChild(option);

            html += `
                <p>
                    <b>${escapeHTML(file.filename)}</b>
                    (${(file.size_bytes / 1024).toFixed(2)} KB)
                    <a href="/download/${file.file_id}">
                        Download Original
                    </a>
                </p>
            `;
        });

        document.getElementById("filesList").innerHTML = html;

    } catch (error) {

        document.getElementById("filesList").textContent =
            "Unable to load files: " + error.message;
    }
}


// --------------------------------------------------
// ESCAPE HTML
// --------------------------------------------------

function escapeHTML(value) {

    return String(value ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}


// --------------------------------------------------
// COLLECT FILTERS
// --------------------------------------------------

function getFilters() {

    const filters = {};

    const fields = [
        "hs_code",
        "product",
        "seller_country",
        "buyer_country",
        "seller_city",
        "buyer_city"
    ];

    fields.forEach(field => {

        const value = document.getElementById(field).value.trim();

        if (value) {
            filters[field] = value;
        }
    });

    const numericFields = [
        ["quantity_kg", "quantity_operator", "quantity_value"],
        ["unit_price", "unit_price_operator", "unit_price_value"],
        ["value", "value_operator", "value_value"]
    ];

    numericFields.forEach(([field, operatorId, valueId]) => {

        const operator =
            document.getElementById(operatorId).value.trim();

        const value =
            document.getElementById(valueId).value;

        if (value !== "") {

            filters[field] = {
                operator: operator || "eq",
                value: Number(value)
            };
        }
    });

    return filters;
}


// --------------------------------------------------
// APPLY FILTERS
// --------------------------------------------------

async function applyFilters() {

    const fileId = document.getElementById("fileSelect").value;

    if (!fileId) {
        alert("Please select or upload a file first.");
        return;
    }

    currentFileId = fileId;
    currentPage = 1;

    document.getElementById("filterStatus").textContent =
        "Filtering data and performing Node 3 validation...";

    document.getElementById("auditResults").textContent = "";
    document.getElementById("jsonResults").textContent = "";

    try {

        const response = await fetch("/filter", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                file_id: fileId,
                filters: getFilters(),
                page: currentPage,
                page_size: pageSize
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Filtering failed");
        }

        currentResultId = data.result_id;
        totalPages = data.total_pages;

        document.getElementById("filterStatus").textContent =
            "Filtering and Node 3 validation completed successfully.";

        displayResults(data);

    } catch (error) {

        document.getElementById("filterStatus").textContent =
            "Error: " + error.message;
    }
}


// --------------------------------------------------
// DISPLAY RESULTS
// --------------------------------------------------

function displayResults(data) {

    document.getElementById("summary").innerHTML = `
        <h3>Total rows in original file: ${data.total_rows}</h3>

        <h3>Rows matching filters: ${data.original_matching_rows}</h3>

        <h3>Clean matching rows: ${data.matching_rows}</h3>

        <h3>Quarantined rows: ${data.quarantined_rows}</h3>

        <h3>Snapshot verified: ${data.snapshot_verified}</h3>

        <h3>Page: ${data.page} / ${data.total_pages}</h3>
    `;

    const columns = data.columns || [];
    const rows = data.results || [];

    if (rows.length === 0) {

        document.getElementById("tableContainer").innerHTML =
            "<p>No matching records found.</p>";

        document.getElementById("pageInfo").textContent = "";

        updatePageButtons();

        return;
    }

    let html = "<table><thead><tr>";

    columns.forEach(column => {
        html += `<th>${escapeHTML(column)}</th>`;
    });

    html += "</tr></thead><tbody>";

    rows.forEach(row => {

        html += "<tr>";

        columns.forEach(column => {

            const value = row[column];

            html += `<td>${escapeHTML(value)}</td>`;
        });

        html += "</tr>";
    });

    html += "</tbody></table>";

    document.getElementById("tableContainer").innerHTML = html;

    document.getElementById("pageInfo").textContent =
        `Page ${data.page} of ${data.total_pages}`;

    updatePageButtons();
}


// --------------------------------------------------
// PAGE BUTTON STATE
// --------------------------------------------------

function updatePageButtons() {

    document.getElementById("previousButton").disabled =
        currentPage <= 1;

    document.getElementById("nextButton").disabled =
        currentPage >= totalPages;
}


// --------------------------------------------------
// PAGINATION
// --------------------------------------------------

async function changePage(page) {

    if (!currentFileId || !currentResultId) return;

    if (page < 1 || page > totalPages) return;

    currentPage = page;

    try {

        const response = await fetch("/filter", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                file_id: currentFileId,
                filters: getFilters(),
                page: currentPage,
                page_size: pageSize
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Pagination failed");
        }

        currentResultId = data.result_id;

        displayResults(data);

    } catch (error) {

        alert(error.message);
    }
}


function previousPage() {
    changePage(currentPage - 1);
}


function nextPage() {
    changePage(currentPage + 1);
}


// --------------------------------------------------
// DOWNLOAD CSV
// --------------------------------------------------

function downloadCSV() {

    if (!currentResultId) {
        alert("Apply filters first.");
        return;
    }

    window.location.href =
        "/filter/download/" + currentResultId;
}


// --------------------------------------------------
// JSON OUTPUT
// --------------------------------------------------

async function viewJSON() {

    if (!currentResultId) {
        alert("Apply filters first.");
        return;
    }

    try {

        const response = await fetch(
            "/filter/json/" + currentResultId
        );

        const data = await response.json();

        document.getElementById("jsonResults").textContent =
            JSON.stringify(data, null, 2);

    } catch (error) {

        alert("Unable to retrieve JSON.");
    }
}


// --------------------------------------------------
// NODE 3 AUDIT
// --------------------------------------------------

async function viewAudit() {

    if (!currentResultId) {
        alert("Apply filters first.");
        return;
    }

    try {

        const response = await fetch(
            "/audit/" + currentResultId
        );

        const data = await response.json();

        document.getElementById("auditResults").textContent =
            JSON.stringify(data, null, 2);

    } catch (error) {

        alert("Unable to retrieve audit.");
    }
}


// LOAD FILES ON PAGE START

refreshFiles();

</script>

</body>
</html>
"""


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
async def health():

    return {
        "status": "running",
        "agent": "Invictus Core Node 3",
        "version": "3.1.0",
    }


# --------------------------------------------------
# WEBSITE CRAWLING
# --------------------------------------------------

@app.post("/crawl")
async def crawl_website(request: CrawlRequest):

    url = str(request.url)

    try:

        agent = ScraperAgent()

        result = agent.crawl(url)

        # Handles asynchronous and synchronous crawlers
        if inspect.isawaitable(result):
            result = await result

        if not isinstance(result, dict):
            result = {
                "status": "completed",
                "result": str(result),
            }

        downloadable_files = register_downloaded_files(result)

        return {
            "status": result.get("status", "completed"),
            "website": url,
            "pages_crawled": result.get("pages_crawled", 0),
            "files_discovered": result.get("files_discovered", 0),
            "files_downloaded": len(downloadable_files),
            "files": downloadable_files,
            "message": (
                "Crawling completed. "
                "Select a downloaded file to filter it."
            ),
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Crawling failed: {str(e)}",
        )


# --------------------------------------------------
# MANUAL FILE UPLOAD
# --------------------------------------------------

@app.post("/upload")
async def upload_data_file(file: UploadFile = File(...)):

    allowed_extensions = {
        ".csv",
        ".xlsx",
        ".xls",
        ".json",
    }

    filename = Path(file.filename or "uploaded_file").name

    extension = Path(filename).suffix.lower()

    if extension not in allowed_extensions:

        raise HTTPException(
            status_code=400,
            detail="Unsupported file. Upload CSV, XLSX, XLS or JSON.",
        )

    try:

        contents = await file.read()

        if not contents:

            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty.",
            )

        # 100 MB maximum
        if len(contents) > 100 * 1024 * 1024:

            raise HTTPException(
                status_code=413,
                detail="File exceeds the 100 MB upload limit.",
            )

        unique_name = f"{uuid.uuid4()}_{filename}"

        destination = DOWNLOAD_DIR / unique_name

        destination.write_bytes(contents)

        file_info = register_file(destination, filename)

        return {
            "status": "uploaded",
            "message": "File uploaded successfully.",
            "file": file_info,
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Upload failed: {str(e)}",
        )

    finally:
        await file.close()


# --------------------------------------------------
# LIST FILES
# --------------------------------------------------

@app.get("/files")
async def get_files():

    files = []

    for file_id, item in file_registry.items():

        files.append({
            key: value
            for key, value in item.items()
            if key != "path"
        })

    return {
        "total_files": len(files),
        "files": files,
    }


# --------------------------------------------------
# DOWNLOAD ORIGINAL FILE
# --------------------------------------------------

@app.get("/download/{file_id}")
async def download_original_file(file_id: str):

    if file_id not in file_registry:

        raise HTTPException(
            status_code=404,
            detail="File not found.",
        )

    file_info = file_registry[file_id]

    file_path = Path(file_info["path"]).resolve()

    if not file_path.is_relative_to(DOWNLOAD_DIR):

        raise HTTPException(
            status_code=403,
            detail="Access denied.",
        )

    if not file_path.exists():

        raise HTTPException(
            status_code=404,
            detail="File no longer exists.",
        )

    return FileResponse(
        path=file_path,
        filename=file_info["filename"],
        media_type="application/octet-stream",
    )


# --------------------------------------------------
# FILTER + NODE 3 VALIDATION
# --------------------------------------------------

@app.post("/filter")
async def filter_data(request: FilterRequest):

    if request.file_id not in file_registry:

        raise HTTPException(
            status_code=404,
            detail="Selected file not found.",
        )

    if request.page < 1:

        raise HTTPException(
            status_code=400,
            detail="Page must be 1 or greater.",
        )

    if request.page_size < 1 or request.page_size > 500:

        raise HTTPException(
            status_code=400,
            detail="Page size must be between 1 and 500.",
        )

    file_info = file_registry[request.file_id]

    file_path = Path(file_info["path"]).resolve()

    try:

        # ------------------------------------------
        # 1. SNAPSHOT ORIGINAL FILE
        # ------------------------------------------

        raw_bytes = file_path.read_bytes()

        snapshot_hash = snapshot_agent.lock_snapshot(
            source_url=f"local://{file_info['filename']}",
            raw_bytes=raw_bytes,
        )

        snapshot_verified = snapshot_agent.verify_snapshot(
            snapshot_hash,
        )

        if not snapshot_verified:

            raise ValueError(
                "Original file snapshot verification failed."
            )

        # ------------------------------------------
        # 2. FILTER DATA
        # ------------------------------------------

        engine = FilterEngine()

        result = engine.filter_file(
            file_path=file_path,
            filters=request.filters,
        )

        filtered_df = result["results"].copy()

        original_matching_rows = len(filtered_df)

        # ------------------------------------------
        # 3. REMOVE FINANCIAL COLUMNS
        # ------------------------------------------

        financial_column_patterns = [
            "price",
            "unit value",
            "trade value",
            "invoice value",
            "customs value",
            "declared value",
            "total amount",
            "currency",
            "incoterm",
            "fob",
            "cif",
            "cfr",
            "exw",
        ]

        columns_to_remove = []

        for column in filtered_df.columns:

            normalized_column = str(column).lower().strip()

            if any(
                pattern in normalized_column
                for pattern in financial_column_patterns
            ):

                columns_to_remove.append(column)

        filtered_df.drop(
            columns=columns_to_remove,
            inplace=True,
            errors="ignore",
        )

        # ------------------------------------------
        # 4. CURRENCY LEAK VALIDATION
        # ------------------------------------------

        clean_rows = []

        quarantined_rows = 0

        for record in filtered_df.to_dict(orient="records"):

            try:

                CurrencyStripperAgent.assert_clean(record)

                clean_rows.append(record)

            except ValueError:

                quarantined_rows += 1

        clean_df = pd.DataFrame(
            clean_rows,
            columns=filtered_df.columns,
        )

        # ------------------------------------------
        # 5. SAVE RESULT AND AUDIT
        # ------------------------------------------

        result_id = str(uuid.uuid4())

        filtered_registry[result_id] = clean_df.copy()

        filtered_metadata[result_id] = {
            "filename": file_info["filename"],
            "snapshot_sha256": snapshot_hash,
            "snapshot_verified": snapshot_verified,
            "original_rows": result["total_rows"],
            "original_matching_rows": original_matching_rows,
            "clean_matching_rows": len(clean_df),
            "quarantined_rows": quarantined_rows,
            "removed_financial_columns": [
                str(column)
                for column in columns_to_remove
            ],
            "filters_applied": request.filters,
        }

        # ------------------------------------------
        # 6. PAGINATION
        # ------------------------------------------

        total_rows = result["total_rows"]

        matching_rows = len(clean_df)

        total_pages = max(
            1,
            (matching_rows + request.page_size - 1)
            // request.page_size,
        )

        if request.page > total_pages:

            raise HTTPException(
                status_code=400,
                detail=f"Page exceeds total pages ({total_pages}).",
            )

        start = (request.page - 1) * request.page_size

        end = start + request.page_size

        page_df = clean_df.iloc[start:end]

        page_records = json.loads(
            page_df.to_json(
                orient="records",
                date_format="iso",
            )
        )

        # ------------------------------------------
        # 7. RESPONSE
        # ------------------------------------------

        return {
            "status": "success",
            "result_id": result_id,
            "filename": file_info["filename"],

            "total_rows": total_rows,
            "original_matching_rows": original_matching_rows,
            "matching_rows": matching_rows,
            "quarantined_rows": quarantined_rows,

            "page": request.page,
            "page_size": request.page_size,
            "total_pages": total_pages,

            "columns": list(clean_df.columns),
            "detected_columns": result.get("detected_columns", {}),

            "snapshot_sha256": snapshot_hash,
            "snapshot_verified": snapshot_verified,

            "removed_financial_columns": [
                str(column)
                for column in columns_to_remove
            ],

            "results": page_records,
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=f"Filtering / Node 3 validation failed: {str(e)}",
        )


# --------------------------------------------------
# DOWNLOAD FILTERED CSV
# --------------------------------------------------

@app.get("/filter/download/{result_id}")
async def download_filtered_csv(result_id: str):

    if result_id not in filtered_registry:

        raise HTTPException(
            status_code=404,
            detail="Filtered result not found.",
        )

    df = filtered_registry[result_id]

    output_path = DOWNLOAD_DIR / f"filtered_{result_id}.csv"

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",
    )

    return FileResponse(
        path=output_path,
        filename="filtered_trade_data.csv",
        media_type="text/csv",
    )


# --------------------------------------------------
# FILTERED JSON
# --------------------------------------------------

@app.get("/filter/json/{result_id}")
async def get_filtered_json(result_id: str):

    if result_id not in filtered_registry:

        raise HTTPException(
            status_code=404,
            detail="Filtered result not found.",
        )

    df = filtered_registry[result_id]

    records = json.loads(
        df.to_json(
            orient="records",
            date_format="iso",
        )
    )

    metadata = filtered_metadata.get(result_id, {})

    return {
        "matching_rows": len(records),
        "columns": list(df.columns),
        "snapshot_sha256": metadata.get("snapshot_sha256"),
        "snapshot_verified": metadata.get("snapshot_verified"),
        "quarantined_rows": metadata.get("quarantined_rows", 0),
        "results": records,
    }


# --------------------------------------------------
# NODE 3 AUDIT
# --------------------------------------------------

@app.get("/audit/{result_id}")
async def audit_result(result_id: str):

    if result_id not in filtered_registry:

        raise HTTPException(
            status_code=404,
            detail="Result not found.",
        )

    metadata = filtered_metadata.get(result_id)

    if not metadata:

        raise HTTPException(
            status_code=404,
            detail="Audit metadata not found.",
        )

    digest = metadata["snapshot_sha256"]

    verified = snapshot_agent.verify_snapshot(digest)

    return {
        "result_id": result_id,
        "filename": metadata["filename"],
        "sha256": digest,
        "snapshot_verified": verified,
        "original_rows": metadata["original_rows"],
        "rows_matching_filters": metadata["original_matching_rows"],
        "clean_rows_returned": metadata["clean_matching_rows"],
        "quarantined_rows": metadata["quarantined_rows"],
        "financial_columns_removed": metadata[
            "removed_financial_columns"
        ],
        "filters_applied": metadata.get("filters_applied", {}),
        "audit_status": "PASS" if verified else "FAIL",
    }