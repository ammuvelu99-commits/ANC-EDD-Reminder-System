from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pathlib import Path
from datetime import date, timedelta

import pandas as pd

PHCS = ["Athani PHC", "C.T. Palayam PHC", "Ennamangalam PHC", "Bargur PHC", "Osur PHC"]


def generate(output="data/sample_anc_mothers.csv"):
    today = date.today()
    rows = []
    for idx, phc in enumerate(PHCS, start=1):
        rows.append({
            "District": "Erode",
            "Block": "Anthiyur",
            "PHC": phc,
            "Village": f"Village {idx}",
            "Mother Name": f"Mother {idx}",
            "Husband Name": f"Husband {idx}",
            "Phone Number": f"+9190000000{idx}",
            "RCH ID": f"RCH{idx:05d}",
            "EDD": (today + timedelta(days=10)).strftime("%d-%m-%Y"),
            "Risk Category": "Heart Disease" if idx == 1 else "High Risk" if idx == 2 else "Normal",
            "High Risk": "Yes" if idx == 2 else "No",
            "Heart Disease": "Yes" if idx == 1 else "No",
            "VHN Name": f"VHN {idx}",
            "VHN Mobile Number": f"+9180000000{idx}",
            "Status": "Active",
            "Remarks": "Sample record",
            "Reminder Sent": "No",
            "Reminder Date": "",
        })
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(output, index=False)
    print(f"Sample data created: {output}")


if __name__ == "__main__":
    generate()
