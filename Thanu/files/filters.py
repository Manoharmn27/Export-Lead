from pathlib import Path
from typing import Any

import pandas as pd
import re
import os


class FilterEngine:
    """
    Filters trade-data CSV, Excel and JSON files.

    Supports:
    - HS Code
    - Product description
    - Seller country
    - Buyer country
    - Seller city
    - Buyer city
    - Quantity / Weight
    - Value
    - Unit price

    Filtering is performed using Pandas.
    """

    COLUMN_ALIASES = {
        "hs_code": [
            "hs code", "hscode", "hs_code", "hs",
            "commodity code", "harmonized code",
            "harmonised code", "tariff code",
            "product code", "customs code",
            "hs number", "hsn", "hsn code",
        ],

        "product": [
            "product", "product description",
            "description", "commodity",
            "goods description", "item description",
            "trade description", "commodity description",
            "goods", "product name", "item",
            "material", "product details",
        ],

        "seller_country": [
            "seller country", "exporter country",
            "export country", "origin country",
            "country of origin", "shipper country",
            "supplier country", "source country",
            "seller nation", "exporter",
        ],

        "buyer_country": [
            "buyer country", "importer country",
            "import country", "destination country",
            "country of destination",
            "consignee country", "recipient country",
            "buyer nation", "importer",
        ],

        "seller_city": [
            "seller city", "exporter city",
            "export city", "origin city",
            "shipper city", "supplier city",
            "seller location", "exporter location",
            "origin port", "port of loading",
        ],

        "buyer_city": [
            "buyer city", "importer city",
            "import city", "destination city",
            "consignee city", "recipient city",
            "buyer location", "destination port",
            "port of discharge",
        ],

        "quantity_kg": [
            "quantity kg", "quantity (kg)",
            "net weight kg", "net weight",
            "weight kg", "weight (kg)",
            "quantity", "qty", "trade quantity",
            "volume", "weight", "kilograms",
            "kg", "net mass", "gross weight",
        ],

        "value": [
            "value", "trade value",
            "total value", "shipment value",
            "invoice value", "customs value",
            "declared value", "amount",
            "total amount", "export value",
            "import value", "fob value",
            "cif value",
        ],

        "unit_price": [
            "unit price", "price per unit",
            "price/kg", "price per kg",
            "unit value", "usd per kg",
            "value per kg", "unit cost",
            "rate per kg", "price",
            "average price",
        ],
    }

    def __init__(self):
        self.df = None
        self.original_df = None
        self.column_mapping = {}

    # ==================================================
    # NORMALIZATION
    # ==================================================

    @staticmethod
    def normalize_text(value: Any) -> str:

        if pd.isna(value):
            return ""

        value = str(value).strip().lower()

        value = re.sub(
            r"\s+",
            " ",
            value,
        )

        return value

    @staticmethod
    def normalize_column_name(value: Any) -> str:

        value = str(value).strip().lower()

        value = re.sub(
            r"[^a-z0-9]+",
            " ",
            value,
        )

        return re.sub(
            r"\s+",
            " ",
            value,
        ).strip()

    @staticmethod
    def normalize_hs(value: Any) -> str:

        if pd.isna(value):
            return ""

        value = str(value).strip()

        # Excel sometimes converts codes into decimal values
        value = re.sub(
            r"\.0$",
            "",
            value,
        )

        # Keep digits only
        return re.sub(
            r"\D",
            "",
            value,
        )

    @staticmethod
    def to_number(value: Any):

        if pd.isna(value):
            return None

        if isinstance(value, (int, float)):
            return float(value)

        text = str(value).strip()

        if not text:
            return None

        # Handle negative values in brackets
        if text.startswith("(") and text.endswith(")"):
            text = "-" + text[1:-1]

        # Remove thousands separators
        text = text.replace(",", "")

        # Remove currency symbols and other text
        text = re.sub(
            r"[^\d.\-]",
            "",
            text,
        )

        if text in {
            "",
            "-",
            ".",
            "-.",
        }:
            return None

        try:
            return float(text)

        except (ValueError, TypeError):
            return None

    # ==================================================
    # FILE LOADING
    # ==================================================

    def load_file(
        self,
        file_path: str | Path,
    ) -> pd.DataFrame:

        file_path = Path(file_path)

        if not file_path.exists():

            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        extension = file_path.suffix.lower()

        if extension == ".csv":

            df = self._read_csv(
                file_path
            )

        elif extension in {
            ".xlsx",
            ".xls",
        }:

            df = pd.read_excel(
                file_path
            )

        elif extension == ".json":

            df = pd.read_json(
                file_path
            )

        else:

            raise ValueError(
                f"Unsupported file format: {extension}. "
                "Supported formats: CSV, XLSX, XLS, JSON."
            )

        if df.empty:

            raise ValueError(
                "The uploaded file contains no rows."
            )

        # Remove completely empty columns
        df = df.dropna(
            axis=1,
            how="all",
        )

        # Remove accidental unnamed columns
        df = df.loc[
            :,
            ~df.columns.astype(str).str.match(
                r"^Unnamed",
                case=False,
            ),
        ]

        self.original_df = df.copy()

        self.df = df.copy()

        self.column_mapping = (
            self.detect_columns(df)
        )

        return df

    @staticmethod
    def _read_csv(
        file_path: Path,
    ) -> pd.DataFrame:

        encodings = [
            "utf-8-sig",
            "utf-8",
            "latin1",
        ]

        for encoding in encodings:

            try:

                return pd.read_csv(
                    file_path,
                    encoding=encoding,
                    low_memory=False,
                    sep=None,
                    engine="python",
                )

            except UnicodeDecodeError:
                continue

        return pd.read_csv(
            file_path,
            encoding="latin1",
            low_memory=False,
        )

    # ==================================================
    # COLUMN DETECTION
    # ==================================================

    def detect_columns(
        self,
        df: pd.DataFrame,
    ) -> dict:

        mapping = {}

        normalized_columns = {
            self.normalize_column_name(column): column
            for column in df.columns
        }

        for field, aliases in (
            self.COLUMN_ALIASES.items()
        ):

            normalized_aliases = [
                self.normalize_column_name(alias)
                for alias in aliases
            ]

            # ------------------------------------------
            # STEP 1: EXACT MATCH
            # ------------------------------------------

            for alias in normalized_aliases:

                if alias in normalized_columns:

                    mapping[field] = (
                        normalized_columns[alias]
                    )

                    break

            if field in mapping:
                continue

            # ------------------------------------------
            # STEP 2: SAFE PARTIAL MATCH
            # ------------------------------------------

            # Prefer longer aliases to avoid vague matches
            normalized_aliases.sort(
                key=len,
                reverse=True,
            )

            for column_normalized, original_column in (
                normalized_columns.items()
            ):

                for alias in normalized_aliases:

                    # Match full word phrases
                    if (
                        alias
                        and len(alias) >= 4
                        and alias in column_normalized
                    ):

                        mapping[field] = (
                            original_column
                        )

                        break

                if field in mapping:
                    break

        return mapping

    # ==================================================
    # COLUMN ACCESS
    # ==================================================

    def _get_column(
        self,
        field: str,
    ):

        column = self.column_mapping.get(
            field
        )

        if column is None:

            raise ValueError(
                f"Cannot apply '{field}' filter. "
                "Required column was not found. "
                f"Available columns: {list(self.df.columns)}"
            )

        return column

    # ==================================================
    # TEXT FILTER
    # ==================================================

    def _text_filter(
        self,
        df: pd.DataFrame,
        field: str,
        value: str,
        exact: bool = False,
    ) -> pd.DataFrame:

        column = self._get_column(
            field
        )

        target = self.normalize_text(
            value
        )

        if not target:
            return df

        series = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        if exact:

            return df[
                series == target
            ]

        return df[
            series.str.contains(
                re.escape(target),
                na=False,
            )
        ]

    # ==================================================
    # HS CODE FILTER
    # ==================================================

    def _hs_filter(
        self,
        df: pd.DataFrame,
        hs_code: str,
    ) -> pd.DataFrame:

        column = self._get_column(
            "hs_code"
        )

        target = self.normalize_hs(
            hs_code
        )

        if not target:

            return df

        series = df[column].apply(
            self.normalize_hs
        )

        # Match exact or longer codes beginning
        # with the requested HS code.
        return df[
            series.str.startswith(
                target,
                na=False,
            )
        ]

    # ==================================================
    # NUMERIC CONDITIONS
    # ==================================================

    @staticmethod
    def _parse_condition(
        condition: Any,
    ):

        """
        Examples:

        1000
        '>1000'
        '>=1000'
        '<500'
        {'operator': 'gt', 'value': 1000}
        {'operator': 'between', 'value': [100, 500]}
        """

        if isinstance(
            condition,
            (int, float),
        ):

            return "eq", condition

        if isinstance(
            condition,
            dict,
        ):

            operator = str(
                condition.get(
                    "operator",
                    "eq",
                )
            ).lower().strip()

            value = condition.get(
                "value"
            )

            aliases = {
                ">": "gt",
                ">=": "gte",
                "<": "lt",
                "<=": "lte",
                "=": "eq",
                "==": "eq",
                "greater_than": "gt",
                "greater_than_or_equal": "gte",
                "less_than": "lt",
                "less_than_or_equal": "lte",
                "equal": "eq",
            }

            operator = aliases.get(
                operator,
                operator,
            )

            if operator == "between":

                if not isinstance(
                    value,
                    (list, tuple),
                ) or len(value) != 2:

                    raise ValueError(
                        "'between' requires two values."
                    )

                low = FilterEngine.to_number(
                    value[0]
                )

                high = FilterEngine.to_number(
                    value[1]
                )

                if low is None or high is None:

                    raise ValueError(
                        "Invalid values for between condition."
                    )

                if low > high:

                    raise ValueError(
                        "The lower value cannot be "
                        "greater than the upper value."
                    )

                return "between", [low, high]

            parsed_value = (
                FilterEngine.to_number(value)
            )

            if parsed_value is None:

                raise ValueError(
                    f"Invalid numeric value: {value}"
                )

            return operator, parsed_value

        if isinstance(
            condition,
            str,
        ):

            match = re.match(
                r"^\s*(>=|<=|>|<|=|==)\s*(-?[\d,.]+)\s*$",
                condition,
            )

            if match:

                operator = match.group(1)

                value = FilterEngine.to_number(
                    match.group(2)
                )

                operator_map = {
                    ">": "gt",
                    ">=": "gte",
                    "<": "lt",
                    "<=": "lte",
                    "=": "eq",
                    "==": "eq",
                }

                return (
                    operator_map[operator],
                    value,
                )

            parsed = (
                FilterEngine.to_number(
                    condition
                )
            )

            if parsed is not None:

                return "eq", parsed

        raise ValueError(
            f"Invalid numeric filter condition: {condition}"
        )

    # ==================================================
    # NUMERIC FILTER
    # ==================================================

    def _numeric_filter(
        self,
        df: pd.DataFrame,
        field: str,
        condition: Any,
    ) -> pd.DataFrame:

        column = self._get_column(
            field
        )

        operator, value = (
            self._parse_condition(
                condition
            )
        )

        series = pd.to_numeric(
            df[column].apply(
                self.to_number
            ),
            errors="coerce",
        )

        if operator == "gt":

            return df[
                series > value
            ]

        elif operator == "gte":

            return df[
                series >= value
            ]

        elif operator == "lt":

            return df[
                series < value
            ]

        elif operator == "lte":

            return df[
                series <= value
            ]

        elif operator == "eq":

            return df[
                series == value
            ]

        elif operator == "between":

            low, high = value

            return df[
                (series >= low)
                &
                (series <= high)
            ]

        else:

            raise ValueError(
                f"Unsupported numeric operator: {operator}"
            )

    # ==================================================
    # MAIN FILTER FUNCTION
    # ==================================================

    def apply_filters(
        self,
        filters: dict,
        df: pd.DataFrame | None = None,
    ) -> pd.DataFrame:

        if df is None:

            if self.df is None:

                raise ValueError(
                    "Load a file before applying filters."
                )

            df = self.df.copy()

        result = df.copy()

        if not filters:
            return result

        # ----------------------------------------------
        # HS CODE
        # ----------------------------------------------

        if filters.get("hs_code"):

            result = self._hs_filter(
                result,
                filters["hs_code"],
            )

        # ----------------------------------------------
        # PRODUCT
        # ----------------------------------------------

        if filters.get("product"):

            result = self._text_filter(
                result,
                "product",
                filters["product"],
            )

        # ----------------------------------------------
        # SELLER COUNTRY
        # ----------------------------------------------

        if filters.get("seller_country"):

            result = self._text_filter(
                result,
                "seller_country",
                filters["seller_country"],
                exact=True,
            )

        # ----------------------------------------------
        # BUYER COUNTRY
        # ----------------------------------------------

        if filters.get("buyer_country"):

            result = self._text_filter(
                result,
                "buyer_country",
                filters["buyer_country"],
                exact=True,
            )

        # ----------------------------------------------
        # SELLER CITY
        # ----------------------------------------------

        if filters.get("seller_city"):

            result = self._text_filter(
                result,
                "seller_city",
                filters["seller_city"],
            )

        # ----------------------------------------------
        # BUYER CITY
        # ----------------------------------------------

        if filters.get("buyer_city"):

            result = self._text_filter(
                result,
                "buyer_city",
                filters["buyer_city"],
            )

        # ----------------------------------------------
        # QUANTITY
        # ----------------------------------------------

        if filters.get(
            "quantity_kg"
        ) is not None:

            result = self._numeric_filter(
                result,
                "quantity_kg",
                filters["quantity_kg"],
            )

        # ----------------------------------------------
        # VALUE
        # ----------------------------------------------

        if filters.get(
            "value"
        ) is not None:

            result = self._numeric_filter(
                result,
                "value",
                filters["value"],
            )

        # ----------------------------------------------
        # UNIT PRICE
        # ----------------------------------------------

        if filters.get(
            "unit_price"
        ) is not None:

            result = self._numeric_filter(
                result,
                "unit_price",
                filters["unit_price"],
            )

        return result

    # ==================================================
    # FULL FILTER PIPELINE
    # ==================================================

    def filter_file(
        self,
        file_path: str | Path,
        filters: dict,
    ) -> dict:

        df = self.load_file(
            file_path
        )

        filtered_df = self.apply_filters(
            filters,
            df,
        )

        return {
            "total_rows": len(df),

            "matching_rows": len(
                filtered_df
            ),

            "columns": list(
                df.columns
            ),

            "detected_columns": (
                self.column_mapping
            ),

            "results": filtered_df,
        }


# ======================================================
# STANDALONE TEST
# ======================================================

if __name__ == "__main__":

    engine = FilterEngine()

    test_filters = {
        "hs_code": "0904",
        "seller_country": "India",
        "quantity_kg": {
            "operator": "gte",
            "value": 1000,
        },
    }

    test_file = "sample.csv"

    if os.path.exists(test_file):

        result = engine.filter_file(
            test_file,
            test_filters,
        )

        print(
            "Total rows:",
            result["total_rows"],
        )

        print(
            "Matching rows:",
            result["matching_rows"],
        )

        print(
            result["results"].head(15)
        )