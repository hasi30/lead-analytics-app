
import sqlite3
import hashlib
import re
from pathlib import Path
from datetime import datetime

from modules.phone_utils import normalize_indian_phone

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "master_data.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                contact_number TEXT,
                city TEXT,
                country TEXT,
                ad_name TEXT,
                campaign_name TEXT,
                lead_date TEXT,
                platform TEXT,
                source_zip TEXT,
                source_folder TEXT,
                source_file TEXT,
                source_row INTEGER,
                imported_at TEXT,
                import_type TEXT DEFAULT 'master'
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS import_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                zip_name TEXT NOT NULL,
                sha256 TEXT NOT NULL UNIQUE,
                imported_at TEXT NOT NULL,
                record_count INTEGER NOT NULL,
                import_type TEXT DEFAULT 'master'
            )
        """)

        # Backward-compatible schema migration for existing databases.
        lead_columns = {row[1] for row in conn.execute("PRAGMA table_info(leads)")}
        if "import_type" not in lead_columns:
            conn.execute("ALTER TABLE leads ADD COLUMN import_type TEXT DEFAULT 'master'")
        history_columns = {row[1] for row in conn.execute("PRAGMA table_info(import_history)")}
        if "import_type" not in history_columns:
            conn.execute("ALTER TABLE import_history ADD COLUMN import_type TEXT DEFAULT 'master'")


def import_leads(data, zip_name, zip_bytes, import_type="master"):
    file_hash = hashlib.sha256(zip_bytes).hexdigest()
    imported_at = datetime.now().isoformat(timespec="seconds")

    initialize_database()

    with get_connection() as conn:

        # Exact same ZIP already imported?
        existing = conn.execute(
            "SELECT id FROM import_history WHERE sha256 = ?",
            (file_hash,)
        ).fetchone()

        if existing:
            return {
                "status": "duplicate_file",
                "message": "Indha exact ZIP file already imported."
            }

        # Same filename, but different contents?
        same_name = conn.execute(
            "SELECT id FROM import_history WHERE zip_name = ?",
            (zip_name,)
        ).fetchone()

        rows = []

        for _, row in data.iterrows():
            normalized_phone = normalize_indian_phone(
                row.get("Contact Number", "")
            )
            if not normalized_phone:
                continue

            rows.append((
                row.get("Name", ""),
                normalized_phone,
                row.get("City", ""),
                row.get("Country", ""),
                row.get("Ad Name", ""),
                row.get("Campaign Name", ""),
                row.get("Date", ""),
                row.get("Platform", ""),
                zip_name,
                row.get("Source Folder", ""),
                row.get("Source File", ""),
                int(row.get("Source Row", 0)),
                imported_at,
                import_type
            ))

        # All records and import history save together
        conn.executemany("""
            INSERT INTO leads (
                name, contact_number, city, country,
                ad_name, campaign_name, lead_date, platform,
                source_zip, source_folder, source_file,
                source_row, imported_at, import_type
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, rows)

        conn.execute("""
            INSERT INTO import_history (
                zip_name, sha256, imported_at, record_count, import_type
            )
            VALUES (?, ?, ?, ?, ?)
        """, (zip_name, file_hash, imported_at, len(rows), import_type))

        return {
            "status": "success",
            "count": len(rows),
            "same_name": same_name is not None
        }


# Smart Duplicate Report
def get_duplicate_report():
    initialize_database()

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                id,
                contact_number,
                lead_date,
                source_row,
                source_file
            FROM leads
            WHERE contact_number IS NOT NULL
              AND TRIM(contact_number) != ''
            ORDER BY id ASC
        """).fetchall()

    grouped = {}

    for row in rows:
        normalized = normalize_indian_phone(
            row["contact_number"]
        )

        if not normalized:
            continue

        if normalized not in grouped:
            grouped[normalized] = []

        grouped[normalized].append(dict(row))

    report = []

    for normalized, occurrences in grouped.items():

        if len(occurrences) <= 1:
            continue

        last = occurrences[-1]

        original_formats = list(dict.fromkeys(
            item["contact_number"]
            for item in occurrences
        ))

        report.append({
            "Repeated Number": last["contact_number"],
            "Normalized Number": normalized,
            "Number Formats": ", ".join(original_formats),
            "Total Occurrences": len(occurrences),
            "Extra Repeats": len(occurrences) - 1,
            "Last Repeated Date": last["lead_date"],
            "Last Master DB Row": last["id"],
            "Original Source Row": last["source_row"],
            "Source File": last["source_file"]
        })

    report.sort(
        key=lambda item: item["Total Occurrences"],
        reverse=True
    )

    return report


if __name__ == "__main__":
    initialize_database()
    print("Database ready:", DB_PATH)


def get_all_leads():
    initialize_database()

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                id AS "Master Row",
                name AS "Name",
                contact_number AS "Contact Number",
                city AS "City",
                country AS "Country",
                ad_name AS "Ad Name",
                campaign_name AS "Campaign Name",
                lead_date AS "Date",
                platform AS "Platform",
                source_zip AS "Source ZIP",
                source_folder AS "Source Folder",
                source_file AS "Source File",
                source_row AS "Source Row",
                imported_at AS "Imported At"
            FROM leads
            ORDER BY id DESC
        """).fetchall()

    import pandas as pd
    return pd.DataFrame([dict(row) for row in rows])


def get_dashboard_stats():
    from datetime import date

    initialize_database()

    today = date.today()
    today_text = today.strftime("%d/%m/%y")
    month_text = today.strftime("%m/%y")

    with get_connection() as conn:
        total = conn.execute(
            "SELECT COUNT(*) FROM leads"
        ).fetchone()[0]

        today_count = conn.execute(
            "SELECT COUNT(*) FROM leads WHERE lead_date = ?",
            (today_text,)
        ).fetchone()[0]

        month_count = conn.execute(
            "SELECT COUNT(*) FROM leads WHERE substr(lead_date, 4, 5) = ?",
            (month_text,)
        ).fetchone()[0]

        unique_numbers = conn.execute("""
            SELECT COUNT(DISTINCT contact_number)
            FROM leads
            WHERE TRIM(COALESCE(contact_number, '')) != ''
        """).fetchone()[0]

        facebook = conn.execute("""
            SELECT COUNT(*) FROM leads
            WHERE LOWER(platform) = 'fb'
        """).fetchone()[0]

        instagram = conn.execute("""
            SELECT COUNT(*) FROM leads
            WHERE LOWER(platform) = 'ig'
        """).fetchone()[0]

    return {
        "total": total,
        "today": today_count,
        "month": month_count,
        "unique": unique_numbers,
        "facebook": facebook,
        "instagram": instagram
    }


def get_monthly_report():
    import pandas as pd

    initialize_database()

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                substr(lead_date, 7, 2) || '-' ||
                substr(lead_date, 4, 2) AS month_key,
                COUNT(*) AS total_leads,
                SUM(CASE WHEN LOWER(platform) = 'fb' THEN 1 ELSE 0 END)
                    AS facebook_leads,
                SUM(CASE WHEN LOWER(platform) = 'ig' THEN 1 ELSE 0 END)
                    AS instagram_leads
            FROM leads
            WHERE lead_date != ''
            GROUP BY month_key
            ORDER BY
                substr(lead_date, 7, 2) DESC,
                substr(lead_date, 4, 2) DESC
        """).fetchall()

    report = pd.DataFrame([dict(row) for row in rows])

    if not report.empty:
        report["month_year"] = report["month_key"].apply(
            lambda value: datetime.strptime(
                value, "%y-%m"
            ).strftime("%B %Y")
        )

        report = report.drop(columns=["month_key"])

    return report


def get_location_report():
    import pandas as pd

    initialize_database()

    with get_connection() as conn:

        country_rows = conn.execute("""
            SELECT
                country AS Country,
                COUNT(*) AS Total_Leads
            FROM leads
            WHERE TRIM(COALESCE(country, '')) != ''
            GROUP BY country
            ORDER BY Total_Leads DESC
        """).fetchall()

        city_rows = conn.execute("""
            SELECT
                city AS City,
                country AS Country,
                COUNT(*) AS Total_Leads
            FROM leads
            WHERE TRIM(COALESCE(city, '')) != ''
            GROUP BY city, country
            ORDER BY Total_Leads DESC
        """).fetchall()

    country_report = pd.DataFrame(
        [dict(row) for row in country_rows]
    )

    city_report = pd.DataFrame(
        [dict(row) for row in city_rows]
    )

    return country_report, city_report


def get_upload_history():
    import pandas as pd

    initialize_database()

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                id AS "Import ID",
                zip_name AS "ZIP File Name",
                imported_at AS "Import Date & Time",
                record_count AS "Total Records"
            FROM import_history
            ORDER BY id DESC
        """).fetchall()

    return pd.DataFrame([dict(row) for row in rows])


def create_database_backup():
    BACKUP_DIR = BASE_DIR / "backups"
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"master_data_backup_{timestamp}.db"

    initialize_database()

    source = sqlite3.connect(DB_PATH)
    destination = sqlite3.connect(backup_path)

    try:
        source.backup(destination)
    finally:
        destination.close()
        source.close()

    return backup_path


def restore_database_backup(uploaded_file):
    temp_path = BASE_DIR / "database" / "restore_temp.db"

    with open(temp_path, "wb") as file:
        file.write(uploaded_file.getvalue())

    try:
        connection = sqlite3.connect(temp_path)

        try:
            result = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()

            if not result or result[0] != "ok":
                raise ValueError(
                    "Invalid or corrupted backup database."
                )

            tables = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }

            required_tables = {"leads", "import_history"}

            if not required_tables.issubset(tables):
                raise ValueError(
                    "Backup file does not contain the required tables."
                )

        finally:
            connection.close()

        # Current database-ku automatic backup
        create_database_backup()

        source = sqlite3.connect(temp_path)
        destination = sqlite3.connect(DB_PATH)

        try:
            source.backup(destination)
        finally:
            destination.close()
            source.close()

        return True

    finally:
        if temp_path.exists():
            temp_path.unlink()


def clear_test_data():
    """Back up the current database, then clear leads and ZIP import history.

    Use only before importing real/main data. This clears ALL current records;
    it does not attempt to guess which imports are test data.
    Returns backup path and deleted row counts.
    """
    initialize_database()

    # Always create a recoverable backup before destructive changes.
    backup_path = create_database_backup()

    with get_connection() as conn:
        leads_count = conn.execute(
            "SELECT COUNT(*) FROM leads"
        ).fetchone()[0]
        history_count = conn.execute(
            "SELECT COUNT(*) FROM import_history"
        ).fetchone()[0]

        conn.execute("BEGIN IMMEDIATE")
        conn.execute("DELETE FROM leads")
        conn.execute("DELETE FROM import_history")
        conn.execute(
            "DELETE FROM sqlite_sequence WHERE name IN ('leads', 'import_history')"
        )

    return {
        "backup_path": backup_path,
        "leads_deleted": leads_count,
        "imports_deleted": history_count,
    }




def get_leads_by_type(import_type="master"):
    import pandas as pd
    initialize_database()
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id AS "Master Row", name AS "Name",
                contact_number AS "Contact Number", city AS "City",
                country AS "Country", ad_name AS "Ad Name",
                campaign_name AS "Campaign Name", lead_date AS "Date",
                platform AS "Platform", source_zip AS "Source ZIP",
                source_folder AS "Source Folder", source_file AS "Source File",
                source_row AS "Source Row", imported_at AS "Imported At",
                import_type AS "Import Type"
            FROM leads WHERE import_type = ? ORDER BY id DESC
        """, (import_type,)).fetchall()
    return pd.DataFrame([dict(row) for row in rows])


def get_daily_analysis():
    import pandas as pd
    initialize_database()
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT COUNT(*) AS total,
              COUNT(DISTINCT contact_number) AS unique_numbers,
              SUM(CASE WHEN LOWER(platform) IN ('fb','facebook') THEN 1 ELSE 0 END) AS facebook,
              SUM(CASE WHEN LOWER(platform) IN ('ig','instagram') THEN 1 ELSE 0 END) AS instagram,
              SUM(CASE WHEN TRIM(COALESCE(contact_number,'')) = '' THEN 1 ELSE 0 END) AS invalid
            FROM leads WHERE import_type = 'daily'
        """).fetchone()
        by_day = conn.execute("""
            SELECT COALESCE(NULLIF(lead_date,''), substr(imported_at,1,10)) AS day,
                   COUNT(*) AS total_leads
            FROM leads WHERE import_type='daily'
            GROUP BY day ORDER BY day DESC
        """).fetchall()
    return dict(rows), pd.DataFrame([dict(r) for r in by_day])


def get_daily_duplicate_report():
    """Compare daily rows against master history and identify daily repeats."""
    import pandas as pd
    initialize_database()
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, contact_number, lead_date, imported_at, source_file,
                   source_zip, source_row, import_type
            FROM leads WHERE TRIM(COALESCE(contact_number,'')) != ''
            ORDER BY id ASC
        """).fetchall()
    grouped = {}
    for raw in rows:
        row = dict(raw)
        normalized = normalize_indian_phone(row.get('contact_number',''))
        if not normalized:
            continue
        grouped.setdefault(normalized, {'master': [], 'daily': []})[row['import_type'] or 'master'].append(row)
    report=[]
    for number, buckets in grouped.items():
        master_count=len(buckets['master'])
        daily_count=len(buckets['daily'])
        if daily_count == 0 or (master_count == 0 and daily_count <= 1):
            continue
        daily_rows=buckets['daily']
        last=daily_rows[-1]
        report.append({
            'Normalized Number': number,
            'Contact Number': last['contact_number'],
            'Daily Occurrences': daily_count,
            'Master History Occurrences': master_count,
            'Total Occurrences': master_count + daily_count,
            'Duplicate Type': 'Both historical and daily repeat' if master_count and daily_count > 1 else ('Already in Master History' if master_count else 'Repeated within Daily Uploads'),
            'Last Repeated Date': last.get('lead_date') or last.get('imported_at',''),
            'Last Source File': last.get('source_file',''),
            'Daily Source Files': ', '.join(dict.fromkeys(x.get('source_file','') for x in daily_rows if x.get('source_file'))),
            'Daily Occurrence History': pd.DataFrame(daily_rows)
        })
    report.sort(key=lambda x:(x['Total Occurrences'],x['Daily Occurrences']), reverse=True)
    return report
