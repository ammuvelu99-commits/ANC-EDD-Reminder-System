from datetime import date, datetime
from pathlib import Path
from typing import Iterable

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from app.models import ReminderCandidate
from config.settings import Settings, get_settings


REPORT_COLUMNS = [
    "Mother Name",
    "Village",
    "PHC",
    "EDD",
    "Days Remaining",
    "Risk Type",
    "VHN",
    "Phone Number",
    "Remarks",
]


def candidates_to_dataframe(candidates: Iterable[ReminderCandidate]) -> pd.DataFrame:
    rows = []
    for c in candidates:
        m = c.mother
        rows.append(
            {
                "Mother Name": m.mother_name,
                "Village": m.village,
                "PHC": m.phc,
                "EDD": m.edd.strftime("%d-%m-%Y") if m.edd else "",
                "Days Remaining": c.days_remaining,
                "Risk Type": c.risk_type,
                "VHN": m.vhn_name,
                "Phone Number": m.vhn_mobile_number or m.phone_number,
                "Remarks": m.remarks,
            }
        )
    return pd.DataFrame(rows, columns=REPORT_COLUMNS)


class ReportService:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self.reports_dir = Path(self.settings.REPORTS_DIR)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def generate_excel(self, candidates: list[ReminderCandidate], report_date: date) -> Path:
        df = candidates_to_dataframe(candidates)
        output = self.reports_dir / f"anc_reminder_report_{report_date.isoformat()}.xlsx"

        wb = Workbook()
        ws = wb.active
        ws.title = "Reminder Report"
        ws.merge_cells("A1:I1")
        ws["A1"] = "ANC Mother Delivery Reminder Report"
        ws["A1"].font = Font(bold=True, size=16, color="FFFFFF")
        ws["A1"].fill = PatternFill("solid", fgColor="1F4E78")
        ws["A1"].alignment = Alignment(horizontal="center")

        ws.merge_cells("A2:I2")
        ws["A2"] = f"Report Date: {report_date.strftime('%d-%m-%Y')} | Generated: {datetime.now().strftime('%d-%m-%Y %I:%M %p')}"
        ws["A2"].alignment = Alignment(horizontal="center")

        header_fill = PatternFill("solid", fgColor="D9EAF7")
        thin = Side(style="thin", color="B7B7B7")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        for col_idx, col_name in enumerate(REPORT_COLUMNS, 1):
            cell = ws.cell(row=4, column=col_idx, value=col_name)
            cell.font = Font(bold=True)
            cell.fill = header_fill
            cell.border = border
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        for r_idx, row in enumerate(df.itertuples(index=False), 5):
            for c_idx, value in enumerate(row, 1):
                cell = ws.cell(row=r_idx, column=c_idx, value=value)
                cell.border = border
                cell.alignment = Alignment(vertical="top", wrap_text=True)

        widths = [22, 18, 18, 14, 16, 22, 18, 18, 35]
        for idx, width in enumerate(widths, 1):
            ws.column_dimensions[chr(64 + idx)].width = width
        ws.freeze_panes = "A5"
        wb.save(output)
        return output

    def generate_pdf(self, candidates: list[ReminderCandidate], report_date: date) -> Path:
        df = candidates_to_dataframe(candidates)
        output = self.reports_dir / f"anc_reminder_report_{report_date.isoformat()}.pdf"
        doc = SimpleDocTemplate(str(output), pagesize=landscape(A4), rightMargin=0.7 * cm, leftMargin=0.7 * cm, topMargin=0.7 * cm, bottomMargin=0.7 * cm)
        styles = getSampleStyleSheet()
        story = [
            Paragraph("ANC Mother Delivery Reminder Report", styles["Title"]),
            Paragraph(f"Report Date: {report_date.strftime('%d-%m-%Y')}", styles["Normal"]),
            Spacer(1, 0.3 * cm),
        ]

        table_data = [REPORT_COLUMNS] + df.fillna("").astype(str).values.tolist()
        table = Table(table_data, repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FBFF")]),
                ]
            )
        )
        story.append(table)
        doc.build(story)
        return output
