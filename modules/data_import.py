import zipfile
import io
import re
from pathlib import PurePosixPath, Path

import pandas as pd

from modules.phone_utils import normalize_indian_phone


# Original source headers used by the app.
COLUMN_MAP = {
    "full_name": "Name",
    "phone_number": "Contact Number",
    "city": "City",
    "select_country": "Country",
    "ad_name": "Ad Name",
    "campaign_name": "Campaign Name",
    "created_time": "Date",
    "platform": "Platform",
}

# Accept common alternate headers found in downloaded lead spreadsheets.
HEADER_ALIASES = {
    "full_name": {"full_name", "fullname", "name", "lead_name"},
    "phone_number": {
        "phone_number", "phonenumber", "phone_no", "phone_number_",
        "phone", "mobile", "mobile_number", "contact_number",
    },
    "city": {"city", "location", "town"},
    "select_country": {"select_country", "country", "country_name"},
    "ad_name": {"ad_name", "adname"},
    "campaign_name": {"campaign_name", "campaignname", "campaign"},
    "created_time": {
        "created_time", "createdtime", "date", "created_date",
        "lead_date", "timestamp",
    },
    "platform": {"platform", "source_platform"},
}


def _clean_header(value):
    value = str(value).strip().lower()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_")


def format_lead_date(value):
    if pd.isna(value) or not str(value).strip():
        return ""

    parsed = pd.to_datetime(str(value).strip(), errors="coerce", dayfirst=True)
    if pd.isna(parsed):
        return ""

    return parsed.strftime("%d/%m/%y")


def validate_lead_row(row):
    issues = []

    for field in ("Name", "City", "Country"):
        if not str(row.get(field, "")).strip():
            issues.append(f"Missing {field}")

    phone = str(row.get("Contact Number", "")).strip()
    normalized_phone = normalize_indian_phone(phone)

    if not phone:
        issues.append("Missing Contact Number")
    elif not normalized_phone:
        issues.append("Invalid Indian Mobile Number")

    if not str(row.get("Date", "")).strip():
        issues.append("Missing Date")

    return ("Warning", "; ".join(issues)) if issues else ("Valid", "No issues")


def read_csv_file(raw):
    try:
        return pd.read_csv(
            io.BytesIO(raw), sep="\t", encoding="utf-16", dtype=str
        )
    except (UnicodeError, pd.errors.ParserError, LookupError):
        pass

    try:
        return pd.read_csv(
            io.BytesIO(raw), sep=None, engine="python",
            encoding="utf-8-sig", dtype=str
        )
    except (UnicodeError, pd.errors.ParserError, LookupError):
        pass

    return pd.read_csv(io.BytesIO(raw), dtype=str, encoding="latin-1")


def _read_spreadsheet(raw, extension):
    if extension == ".csv":
        return read_csv_file(raw)
    if extension == ".xlsx":
        return pd.read_excel(io.BytesIO(raw), dtype=str, engine="openpyxl")
    if extension == ".xls":
        return pd.read_excel(io.BytesIO(raw), dtype=str, engine="xlrd")
    raise ValueError(f"Unsupported file type: {extension}")


def _find_source_columns(df):
    """Map recognized header aliases to app fields; infer date from a date-like column."""
    source_by_field = {}
    normalized_headers = {
        column: _clean_header(column) for column in df.columns
    }

    for field, aliases in HEADER_ALIASES.items():
        for original, cleaned in normalized_headers.items():
            if cleaned in aliases:
                source_by_field[field] = original
                break

    # Infer only fields with reliable value patterns when headers are unknown.
    # Phone: values must normalize as Indian mobile numbers in most sampled rows.
    for field, scorer in (
        ("phone_number", lambda values: sum(
            bool(normalize_indian_phone(value)) for value in values
        ) / max(len(values), 1)),
        ("created_time", lambda values: pd.to_datetime(
            pd.Series(values), errors="coerce", dayfirst=True
        ).notna().mean()),
    ):
        if field in source_by_field:
            continue
        best_column, best_score = None, 0.0
        for original in df.columns:
            if original in source_by_field.values():
                continue
            values = df[original].dropna().astype(str).head(30).tolist()
            if not values:
                continue
            score = scorer(values)
            if score > best_score:
                best_column, best_score = original, score
        threshold = 0.70
        if best_column is not None and best_score >= threshold:
            source_by_field[field] = best_column

    # Name is inferred only from mostly alphabetic, non-numeric text values.
    if "full_name" not in source_by_field:
        best_column, best_score = None, 0.0
        for original in df.columns:
            if original in source_by_field.values():
                continue
            values = df[original].dropna().astype(str).head(30).tolist()
            if not values:
                continue
            eligible = [
                value for value in values
                if re.search(r"[A-Za-z]", value)
                and not re.search(r"@|https?://", value)
                and not normalize_indian_phone(value)
                and not pd.notna(pd.to_datetime(value, errors="coerce", dayfirst=True))
            ]
            score = len(eligible) / len(values)
            if score > best_score:
                best_column, best_score = original, score
        if best_column is not None and best_score >= 0.80:
            source_by_field["full_name"] = best_column

    return source_by_field


def _prepare_dataframe(df, source_file, source_folder=""):
    df = df.copy()
    df.columns = [str(column).strip() for column in df.columns]
    source_columns = _find_source_columns(df)

    # Name and phone are essential. City/country may be absent in some exports;
    # keep them blank and flag them rather than rejecting the whole file.
    required_fields = ("full_name", "phone_number")
    missing = [
        COLUMN_MAP[field]
        for field in required_fields
        if field not in source_columns
    ]
    if missing:
        raise ValueError(
            "Could not identify required columns: "
            f"{missing}. Expected fields include Name/Full Name, "
            "Contact Number/Phone No. Missing City or Country columns "
            "will be left blank with validation warnings."
        )

    result = pd.DataFrame(index=df.index)
    for source_field, target_field in COLUMN_MAP.items():
        source_column = source_columns.get(source_field)
        if source_column is None:
            result[target_field] = ""
        else:
            result[target_field] = (
                df[source_column].fillna("").astype(str).str.strip()
            )

    result["Contact Number"] = (
        result["Contact Number"]
        .str.replace(r"^p:", "", regex=True, case=False)
        .str.strip()
    )
    result["Date"] = result["Date"].apply(format_lead_date)
    result["Source Folder"] = source_folder
    result["Source File"] = source_file
    result["Source Row"] = range(2, len(result) + 2)

    business_columns = list(COLUMN_MAP.values())
    blank_rows = (
        result[business_columns]
        .fillna("")
        .apply(lambda column: column.astype(str).str.strip())
        .eq("")
        .all(axis=1)
    )
    skipped = int(blank_rows.sum())
    result = result.loc[~blank_rows].copy()

    result["Normalized Contact Number"] = (
        result["Contact Number"].apply(normalize_indian_phone)
    )
    validation = result.apply(validate_lead_row, axis=1)
    result["Validation Status"] = validation.apply(lambda item: item[0])
    result["Validation Issues"] = validation.apply(lambda item: item[1])

    messages = []
    if skipped:
        messages.append(f"{skipped} completely blank rows skipped.")

    optional_fields = ("ad_name", "campaign_name", "created_time", "platform")
    missing_optional = [
        COLUMN_MAP[field]
        for field in optional_fields
        if field not in source_columns
    ]
    if missing_optional:
        messages.append(
            "Optional columns not found; left blank: "
            + ", ".join(missing_optional)
        )

    return result, messages


def read_zip_preview(uploaded_zip):
    all_data = []
    errors = []

    try:
        with zipfile.ZipFile(uploaded_zip) as archive:
            for item in archive.infolist():
                if item.is_dir():
                    continue

                path = PurePosixPath(item.filename)
                if path.is_absolute() or ".." in path.parts:
                    errors.append(f"Unsafe file path skipped: {item.filename}")
                    continue

                extension = path.suffix.lower()
                if extension not in (".csv", ".xlsx", ".xls"):
                    continue

                try:
                    raw = archive.read(item)
                    df = _read_spreadsheet(raw, extension)
                    result, messages = _prepare_dataframe(
                        df, path.name, str(path.parent)
                    )
                    errors.extend(
                        f"{item.filename}: {message}" for message in messages
                    )
                    if not result.empty:
                        all_data.append(result)
                except Exception as exc:
                    errors.append(f"{item.filename}: {exc}")

    except zipfile.BadZipFile:
        errors.append("Invalid ZIP file.")
    except Exception as exc:
        errors.append(str(exc))

    combined = (
        pd.concat(all_data, ignore_index=True)
        if all_data else pd.DataFrame()
    )
    return combined, errors


def read_uploaded_preview(uploaded_file):
    filename = Path(getattr(uploaded_file, "name", "uploaded_file")).name
    extension = Path(filename).suffix.lower()

    if extension == ".zip":
        return read_zip_preview(uploaded_file)

    if extension not in (".csv", ".xlsx", ".xls"):
        return pd.DataFrame(), [
            "Unsupported file type. Please upload ZIP, CSV, XLSX or XLS."
        ]

    try:
        raw = uploaded_file.getvalue()
        df = _read_spreadsheet(raw, extension)
        result, messages = _prepare_dataframe(df, filename, "")
        return result, messages
    except ImportError:
        if extension == ".xls":
            return pd.DataFrame(), [
                "Reading .xls files requires xlrd. Run: pip install xlrd"
            ]
        raise
    except Exception as exc:
        return pd.DataFrame(), [f"{filename}: {exc}"]
