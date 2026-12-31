"""Download the Online Retail II dataset from UCI ML Repository into data/raw/."""

import csv
import io
from pathlib import Path
import zipfile
import openpyxl
import requests

from src.db import RAW_DATA_DIR


UCI_DATASET_URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
RAW_XLSX_FILENAME = "online_retail_II.xlsx"
RAW_CSV_FILENAME = "online_retail_ii.csv"


def download_online_retail_ii(target_dir: Path = RAW_DATA_DIR) -> Path:
    """Download UCI Online Retail II Excel workbook, combine sheets, and save as CSV."""
    target_dir.mkdir(parents=True, exist_ok=True)
    xlsx_path = target_dir / RAW_XLSX_FILENAME
    csv_path = target_dir / RAW_CSV_FILENAME

    if not xlsx_path.exists():
        response = requests.get(UCI_DATASET_URL, timeout=120)
        response.raise_for_status()

        with zipfile.ZipFile(io.BytesIO(response.content)) as zf:
            xlsx_names = [name for name in zf.namelist() if name.lower().endswith(".xlsx")]
            if not xlsx_names:
                raise FileNotFoundError("No .xlsx file found inside UCI Online Retail II archive.")
            xlsx_path.write_bytes(zf.read(xlsx_names[0]))

    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    try:
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            header_written = False
            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                rows = ws.iter_rows(values_only=True)
                header = next(rows, None)
                if header is None:
                    continue
                if not header_written:
                    writer.writerow([*header, "SourceSheet"])
                    header_written = True
                for row in rows:
                    if any(cell is not None for cell in row):
                        writer.writerow([*row, sheet_name])
    finally:
        wb.close()

    return csv_path


if __name__ == "__main__":
    output_path = download_online_retail_ii()
    print(f"Saved combined Online Retail II dataset to {output_path}")
