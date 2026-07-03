import logging
from pathlib import Path
from typing import List

import pandas as pd

from app.models import MotherRecord
from config.settings import Settings, get_settings
from google_sheet.mapper import row_to_mother

logger = logging.getLogger(__name__)


class GoogleSheetClient:
    """Reads ANC mother records from Google Sheets or sample CSV fallback."""

    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    def read_all_mothers(self) -> List[MotherRecord]:
        if self.settings.GOOGLE_SPREADSHEET_ID and Path(self.settings.GOOGLE_SERVICE_ACCOUNT_FILE).exists():
            return self._read_from_google_sheet()
        logger.warning("Google Sheet settings/credentials missing. Using sample CSV fallback.")
        return self._read_from_sample_csv()

    def _read_from_google_sheet(self) -> List[MotherRecord]:
        from google.oauth2 import service_account
        from googleapiclient.discovery import build

        scopes = ["https://www.googleapis.com/auth/spreadsheets.readonly"]
        credentials = service_account.Credentials.from_service_account_file(
            self.settings.GOOGLE_SERVICE_ACCOUNT_FILE,
            scopes=scopes,
        )
        service = build("sheets", "v4", credentials=credentials)
        sheet_api = service.spreadsheets()

        mothers: list[MotherRecord] = []
        for worksheet in self.settings.worksheets:
            sheet_range = f"'{worksheet}'!{self.settings.GOOGLE_SHEET_RANGE}"
            result = sheet_api.values().get(
                spreadsheetId=self.settings.GOOGLE_SPREADSHEET_ID,
                range=sheet_range,
            ).execute()
            values = result.get("values", [])
            if not values:
                logger.info("No data found in worksheet: %s", worksheet)
                continue

            headers = values[0]
            data_rows = values[1:]
            for row in data_rows:
                padded = row + [""] * (len(headers) - len(row))
                mothers.append(row_to_mother(dict(zip(headers, padded)), source_sheet=worksheet))
        return mothers

    def _read_from_sample_csv(self) -> List[MotherRecord]:
        path = Path(self.settings.SAMPLE_DATA_FILE)
        if not path.exists():
            raise FileNotFoundError(f"Sample data not found: {path}")
        df = pd.read_csv(path, dtype=str).fillna("")
        return [row_to_mother(r, source_sheet=str(r.get("PHC", "Sample"))) for r in df.to_dict(orient="records")]
