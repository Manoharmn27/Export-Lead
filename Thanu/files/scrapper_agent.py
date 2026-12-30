import asyncio
import csv
import hashlib
import os
import re
from collections import deque
from urllib.parse import urljoin, urlparse, unquote

import httpx
from bs4 import BeautifulSoup


class ScraperAgent:

    SUPPORTED_EXTENSIONS = {
        ".csv",
        ".xlsx",
        ".xls",
        ".pdf",
        ".zip",
        ".json",
    }

    SPICE_KEYWORDS = [
        "spice", "spices", "turmeric", "haldi",
        "pepper", "black pepper", "white pepper",
        "chilli", "chili", "red chilli",
        "ginger", "cardamom", "cinnamon",
        "clove", "cumin", "coriander",
        "nutmeg", "mace", "saffron",
        "garlic", "gherkin", "egg powder",
    ]

    DATA_KEYWORDS = [
        "trade", "export", "import", "shipment",
        "buyer", "supplier", "dataset", "data",
        "records", "customs", "statistics", "report",
    ]

    def __init__(
        self,
        max_pages=30,
        max_depth=3,
        delay_seconds=1,
        download_dir="data_downloads",
        max_file_size_mb=50,
    ):

        self.max_pages = max_pages
        self.max_depth = max_depth
        self.delay_seconds = delay_seconds

        self.download_dir = download_dir

        self.max_file_size = (
            max_file_size_mb * 1024 * 1024
        )

        os.makedirs(self.download_dir, exist_ok=True)

        self.visited_urls = set()
        self.discovered_pages = []
        self.discovered_files = []
        self.downloaded_files = []

    # ==================================================
    # URL HELPERS
    # ==================================================

    @staticmethod
    def normalize_url(url):

        parsed = urlparse(url)

        return parsed._replace(
            fragment=""
        ).geturl().rstrip("/")

    @staticmethod
    def get_extension(url):

        path = urlparse(url).path.lower()

        return os.path.splitext(path)[1]

    @staticmethod
    def clean_filename(filename):

        filename = unquote(filename)

        filename = re.sub(
            r'[<>:"/\\|?*]',
            "_",
            filename,
        )

        filename = filename.strip(" .")

        if not filename:
            filename = "downloaded_file"

        return filename[:180]

    @staticmethod
    def same_domain(url, original_domain):

        host = urlparse(url).netloc.lower()
        original = original_domain.lower()

        host = host.removeprefix("www.")
        original = original.removeprefix("www.")

        return host == original

    # ==================================================
    # RELEVANCE DETECTION
    # ==================================================

    @staticmethod
    def contains_keywords(text, keywords):

        text = str(text).lower()

        return any(
            keyword.lower() in text
            for keyword in keywords
        )

    def is_spice_related(self, text):

        return self.contains_keywords(
            text,
            self.SPICE_KEYWORDS,
        )

    def is_data_related(self, text):

        return self.contains_keywords(
            text,
            self.DATA_KEYWORDS,
        )

    def is_relevant_file(
        self,
        filename,
        link_text,
        context,
        page_title,
        page_url,
    ):

        combined_text = " ".join([
            filename,
            link_text,
            context,
            page_title,
            page_url,
        ])

        if self.is_spice_related(combined_text):
            return True

        if (
            self.is_spice_related(page_title)
            or self.is_spice_related(page_url)
            or self.is_spice_related(context)
        ):

            if self.is_data_related(combined_text):
                return True

            return True

        return False

    # ==================================================
    # EXTRACT HTML CONTENT
    # ==================================================

    @staticmethod
    def extract_page_content(html):

        soup = BeautifulSoup(
            html,
            "html.parser",
        )

        for tag in soup([
            "script",
            "style",
            "noscript",
            "svg",
            "iframe",
        ]):
            tag.decompose()

        title = ""

        if soup.title:
            title = soup.title.get_text(
                strip=True
            )

        # Meta description
        description = ""

        meta = soup.find(
            "meta",
            attrs={"name": "description"},
        )

        if meta:
            description = meta.get("content", "")

        # Main content extraction
        main_content = (
            soup.find("main")
            or soup.find("article")
            or soup.find("body")
            or soup
        )

        page_text = main_content.get_text(
            separator=" ",
            strip=True,
        )

        page_text = re.sub(
            r"\s+",
            " ",
            page_text,
        ).strip()

        # ----------------------------------------------
        # EXTRACT LINKS
        # ----------------------------------------------

        links = []

        for anchor in soup.find_all(
            "a",
            href=True,
        ):

            href = anchor["href"]

            link_text = anchor.get_text(
                " ",
                strip=True,
            )

            parent_text = ""

            if anchor.parent:

                parent_text = anchor.parent.get_text(
                    " ",
                    strip=True,
                )

            links.append({
                "href": href,
                "text": link_text,
                "context": parent_text[:1000],
            })

        # ----------------------------------------------
        # EXTRACT HTML TABLES
        # ----------------------------------------------

        tables = []

        for table_index, table in enumerate(
            soup.find_all("table"),
            start=1,
        ):

            rows = []

            for tr in table.find_all("tr"):

                cells = tr.find_all(
                    ["th", "td"],
                    recursive=False,
                )

                row = [
                    cell.get_text(
                        " ",
                        strip=True,
                    )
                    for cell in cells
                ]

                if row:
                    rows.append(row)

            if rows:

                tables.append({
                    "table_number": table_index,
                    "rows": rows,
                })

        return {
            "title": title,
            "description": description,
            "text": page_text,
            "links": links,
            "tables": tables,
        }

    # ==================================================
    # SAVE CSV FILE
    # ==================================================

    def save_csv(
        self,
        filename,
        headers,
        rows,
        source_url,
    ):

        filename = self.clean_filename(
            filename
        )

        unique_id = hashlib.sha256(
            source_url.encode()
        ).hexdigest()[:12]

        save_filename = (
            f"web_{unique_id}_{filename}"
        )

        save_path = os.path.join(
            self.download_dir,
            save_filename,
        )

        try:

            with open(
                save_path,
                "w",
                newline="",
                encoding="utf-8-sig",
            ) as csv_file:

                writer = csv.writer(csv_file)

                if headers:
                    writer.writerow(headers)

                writer.writerows(rows)

            file_info = {
                "file_id": unique_id,
                "filename": filename,
                "saved_filename": save_filename,
                "file_path": os.path.abspath(
                    save_path
                ),
                "path": os.path.abspath(
                    save_path
                ),
                "file_url": source_url,
                "source_page": source_url,
                "file_type": ".csv",
                "size_bytes": os.path.getsize(
                    save_path
                ),
                "status": "downloaded",
            }

            self.downloaded_files.append(
                file_info
            )

            print(
                f"[SAVED CSV] {save_filename}"
            )

            return file_info

        except Exception as exc:

            print(
                f"[CSV ERROR] {exc}"
            )

            return None

    # ==================================================
    # SAVE EXTRACTED WEBPAGE CONTENT
    # ==================================================

    def save_pages_csv(self):

        if not self.discovered_pages:
            return None

        headers = [
            "page_url",
            "page_title",
            "description",
            "content",
            "depth",
        ]

        rows = []

        for page in self.discovered_pages:

            rows.append([
                page.get("url", ""),
                page.get("title", ""),
                page.get("description", ""),
                page.get("text", ""),
                page.get("depth", ""),
            ])

        return self.save_csv(
            filename="website_extracted_content.csv",
            headers=headers,
            rows=rows,
            source_url="website_extracted_content",
        )

    # ==================================================
    # SAVE HTML TABLES AS CSV
    # ==================================================

    def save_page_tables(
        self,
        extracted,
        page_url,
        page_title,
    ):

        saved_tables = []

        for table in extracted.get(
            "tables",
            [],
        ):

            rows = table["rows"]

            if not rows:
                continue

            # First row assumed header
            headers = rows[0]

            data_rows = rows[1:]

            # Normalize row lengths
            max_columns = max(
                [len(headers)]
                + [
                    len(row)
                    for row in data_rows
                ]
            )

            headers = list(headers)

            while len(headers) < max_columns:

                headers.append(
                    f"column_{len(headers) + 1}"
                )

            normalized_rows = []

            for row in data_rows:

                row = list(row)

                while len(row) < max_columns:
                    row.append("")

                normalized_rows.append(row)

            if not normalized_rows:
                continue

            filename = (
                f"table_{table['table_number']}.csv"
            )

            table_source = (
                f"{page_url}#table-{table['table_number']}"
            )

            saved = self.save_csv(
                filename=filename,
                headers=headers,
                rows=normalized_rows,
                source_url=table_source,
            )

            if saved:

                saved["page_title"] = page_title

                saved_tables.append(saved)

        return saved_tables

    # ==================================================
    # FILE DISCOVERY
    # ==================================================

    def register_file(
        self,
        file_url,
        source_page,
        filename,
        link_text="",
        context="",
    ):

        file_id = hashlib.sha256(
            file_url.encode()
        ).hexdigest()[:16]

        if any(
            item["file_id"] == file_id
            for item in self.discovered_files
        ):
            return None

        file_info = {
            "file_id": file_id,
            "filename": filename,
            "file_url": file_url,
            "source_page": source_page,
            "link_text": link_text,
            "context": context,
            "file_type": self.get_extension(
                file_url
            ),
            "status": "discovered",
        }

        self.discovered_files.append(
            file_info
        )

        return file_info

    # ==================================================
    # DOWNLOAD FILES
    # ==================================================

    async def download_file(
        self,
        client,
        file_info,
    ):

        file_url = file_info["file_url"]

        file_id = file_info["file_id"]

        filename = self.clean_filename(
            file_info["filename"]
        )

        save_filename = (
            f"{file_id}_{filename}"
        )

        save_path = os.path.join(
            self.download_dir,
            save_filename,
        )

        print(
            f"[DOWNLOAD] {filename}"
        )

        try:

            async with client.stream(
                "GET",
                file_url,
            ) as response:

                response.raise_for_status()

                content_length = (
                    response.headers.get(
                        "content-length"
                    )
                )

                if content_length:

                    if int(content_length) > self.max_file_size:

                        file_info["status"] = "too_large"

                        print(
                            "[SKIP] File exceeds size limit"
                        )

                        return None

                total_size = 0

                with open(
                    save_path,
                    "wb",
                ) as output_file:

                    async for chunk in response.aiter_bytes():

                        total_size += len(chunk)

                        if total_size > self.max_file_size:

                            output_file.close()

                            if os.path.exists(save_path):
                                os.remove(save_path)

                            file_info["status"] = "too_large"

                            return None

                        output_file.write(chunk)

            downloaded_info = {
                "file_id": file_id,
                "filename": filename,
                "saved_filename": save_filename,
                "file_path": os.path.abspath(
                    save_path
                ),
                "path": os.path.abspath(
                    save_path
                ),
                "file_url": file_url,
                "source_page": file_info["source_page"],
                "file_type": file_info["file_type"],
                "size_bytes": total_size,
                "status": "downloaded",
            }

            file_info["status"] = "downloaded"

            self.downloaded_files.append(
                downloaded_info
            )

            print(
                f"[SUCCESS] {filename}"
            )

            return downloaded_info

        except Exception as exc:

            if os.path.exists(save_path):
                os.remove(save_path)

            file_info["status"] = "failed"
            file_info["error"] = str(exc)

            print(
                f"[DOWNLOAD ERROR] {filename}: {exc}"
            )

            return None

    # ==================================================
    # CRAWLER
    # ==================================================

    async def crawl(self, start_url):

        original_domain = urlparse(
            start_url
        ).netloc

        queue = deque([
            (start_url, 0)
        ])

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/131.0 Safari/537.36"
            )
        }

        async with httpx.AsyncClient(
            timeout=30,
            follow_redirects=True,
            headers=headers,
        ) as client:

            while (
                queue
                and len(self.visited_urls)
                < self.max_pages
            ):

                current_url, depth = queue.popleft()

                current_url = self.normalize_url(
                    current_url
                )

                if current_url in self.visited_urls:
                    continue

                if not self.same_domain(
                    current_url,
                    original_domain,
                ):
                    continue

                self.visited_urls.add(
                    current_url
                )

                print(
                    f"\n[CRAWLER] Visiting: {current_url}"
                )

                try:

                    response = await client.get(
                        current_url
                    )

                    response.raise_for_status()

                    content_type = (
                        response.headers.get(
                            "content-type",
                            "",
                        ).lower()
                    )

                    # --------------------------------------
                    # DIRECT FILE URL
                    # --------------------------------------

                    extension = self.get_extension(
                        current_url
                    )

                    if extension in self.SUPPORTED_EXTENSIONS:

                        filename = os.path.basename(
                            urlparse(current_url).path
                        )

                        filename = self.clean_filename(
                            filename
                        )

                        file_info = self.register_file(
                            current_url,
                            current_url,
                            filename,
                        )

                        if file_info:

                            await self.download_file(
                                client,
                                file_info,
                            )

                        continue

                    # --------------------------------------
                    # HTML PAGE
                    # --------------------------------------

                    if "text/html" not in content_type:

                        print(
                            "[SKIP] Not an HTML page"
                        )

                        continue

                    extracted = (
                        self.extract_page_content(
                            response.content
                        )
                    )

                    page_info = {
                        "url": str(response.url),
                        "title": extracted["title"],
                        "description": extracted["description"],
                        "text": extracted["text"],
                        "depth": depth,
                        "text_length": len(
                            extracted["text"]
                        ),
                    }

                    self.discovered_pages.append(
                        page_info
                    )

                    print(
                        "[PAGE]",
                        extracted["title"],
                    )

                    print(
                        "[DEBUG] Content length:",
                        len(extracted["text"]),
                    )

                    print(
                        "[DEBUG] Links found:",
                        len(extracted["links"]),
                    )

                    print(
                        "[DEBUG] Tables found:",
                        len(extracted["tables"]),
                    )

                    # --------------------------------------
                    # SAVE HTML TABLES TO CSV
                    # --------------------------------------

                    self.save_page_tables(
                        extracted=extracted,
                        page_url=current_url,
                        page_title=extracted["title"],
                    )

                    # --------------------------------------
                    # PROCESS LINKS
                    # --------------------------------------

                    for link in extracted["links"]:

                        next_url = self.normalize_url(
                            urljoin(
                                current_url,
                                link["href"],
                            )
                        )

                        extension = self.get_extension(
                            next_url
                        )

                        # ------------------------------
                        # DATA FILE LINK
                        # ------------------------------

                        if extension in self.SUPPORTED_EXTENSIONS:

                            filename = os.path.basename(
                                urlparse(next_url).path
                            )

                            filename = self.clean_filename(
                                filename
                            )

                            relevant = self.is_relevant_file(
                                filename,
                                link["text"],
                                link["context"],
                                extracted["title"],
                                current_url,
                            )

                            if not relevant:

                                print(
                                    "[SKIP] Not relevant:",
                                    filename,
                                )

                                continue

                            file_info = self.register_file(
                                next_url,
                                current_url,
                                filename,
                                link["text"],
                                link["context"],
                            )

                            if file_info:

                                await self.download_file(
                                    client,
                                    file_info,
                                )

                            continue

                        # ------------------------------
                        # INTERNAL WEBSITE PAGES
                        # ------------------------------

                        if depth >= self.max_depth:
                            continue

                        if not self.same_domain(
                            next_url,
                            original_domain,
                        ):
                            continue

                        parsed = urlparse(
                            next_url
                        )

                        if parsed.scheme not in (
                            "http",
                            "https",
                        ):
                            continue

                        if next_url not in self.visited_urls:

                            queue.append(
                                (
                                    next_url,
                                    depth + 1,
                                )
                            )

                    print(
                        "[DEBUG] Queue:",
                        len(queue),
                    )

                    await asyncio.sleep(
                        self.delay_seconds
                    )

                except Exception as exc:

                    print(
                        f"[CRAWL ERROR] {current_url}: {exc}"
                    )

        # ==============================================
        # SAVE ALL VISITED WEBPAGE CONTENT INTO CSV
        # ==============================================

        webpage_csv = self.save_pages_csv()

        # ==============================================
        # FINAL RESULTS
        # ==============================================

        return {
            "status": "completed",

            "pages_crawled": len(
                self.discovered_pages
            ),

            "files_discovered": len(
                self.discovered_files
            ),

            "files_downloaded": len(
                self.downloaded_files
            ),

            "pages": self.discovered_pages,

            "discovered_files": self.discovered_files,

            "downloaded_files": self.downloaded_files,

            "webpage_content_csv": webpage_csv,
        }

    # ==================================================
    # AGENT ENTRY POINT
    # ==================================================

    async def run(self, start_url):

        print("=" * 60)

        print(
            "INVICTUS CORE - NODE 3"
        )

        print(
            "WEBSITE CRAWLING + CONTENT EXTRACTION AGENT"
        )

        print("=" * 60)

        results = await self.crawl(
            start_url
        )

        print("\n" + "=" * 60)

        print(
            "CRAWLING COMPLETED"
        )

        print(
            "Pages crawled:",
            results["pages_crawled"],
        )

        print(
            "Files discovered:",
            results["files_discovered"],
        )

        print(
            "Files downloaded/generated:",
            results["files_downloaded"],
        )

        for file in results["downloaded_files"]:

            print(
                " -",
                file["filename"],
            )

        print("=" * 60)

        return results