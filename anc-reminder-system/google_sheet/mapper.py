from datetime import date
from typing import Any, Dict

import pandas as pd

from app.models import MotherRecord


COLUMN_ALIASES = {
    "district": "district",
    "block": "block",
    "phc": "phc",
    "village": "village",
    "mothername": "mother_name",
    "mother name": "mother_name",
    "mothersname": "mother_name",
    "ancmothername": "mother_name",
    "husbandname": "husband_name",
    "husband name": "husband_name",
    "phonenumber": "phone_number",
    "phone number": "phone_number",
    "mobile": "phone_number",
    "mobile number": "phone_number",
    "rchid": "rch_id",
    "rch id": "rch_id",
    "edd": "edd",
    "riskcategory": "risk_category",
    "risk category": "risk_category",
    "highrisk": "high_risk",
    "high risk": "high_risk",
    "hrp": "high_risk",
    "heartdisease": "heart_disease",
    "heart disease": "heart_disease",
    "heart disease mother": "heart_disease",
    "vhnname": "vhn_name",
    "vhn name": "vhn_name",
    "vhnmobile": "vhn_mobile_number",
    "vhn mobile": "vhn_mobile_number",
    "vhn mobile number": "vhn_mobile_number",
    "status": "status",
    "remarks": "remarks",
    "remindersent": "reminder_sent",
    "reminder sent": "reminder_sent",
    "reminderdate": "reminder_date",
    "reminder date": "reminder_date",
}


def normalize_header(header: str) -> str:
    cleaned = " ".join(str(header).strip().lower().replace("_", " ").split())
    compact = cleaned.replace(" ", "")
    return COLUMN_ALIASES.get(cleaned) or COLUMN_ALIASES.get(compact) or compact


def parse_edd(value: Any) -> date | None:
    if value is None or str(value).strip() == "":
        return None
    try:
        # dayfirst=True supports 25-08-2026 and 25/08/2026.
        parsed = pd.to_datetime(value, dayfirst=True, errors="coerce")
        if pd.isna(parsed):
            return None
        return parsed.date()
    except Exception:
        return None


def truthy(value: Any) -> bool:
    return str(value).strip().lower() in {"yes", "y", "true", "1", "hrp", "high", "ஆம்", "உண்டு"}


def row_to_mother(row: Dict[str, Any], source_sheet: str = "") -> MotherRecord:
    normalized = {}
    for k, v in row.items():
        if v is None or str(v).lower() == "nan":
            value = ""
        else:
            value = str(v).strip()
        normalized[normalize_header(k)] = value
    normalized["edd"] = parse_edd(normalized.get("edd"))
    normalized["source_sheet"] = source_sheet
    data = {k: normalized.get(k, "") for k in MotherRecord.model_fields.keys()}
    return MotherRecord(**data)
