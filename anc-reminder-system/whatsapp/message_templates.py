from app.models import ReminderCandidate


def build_anc_message(candidate: ReminderCandidate) -> str:
    mother = candidate.mother
    edd_text = mother.edd.strftime("%d-%m-%Y") if mother.edd else "Not available"
    risk_text = candidate.risk_type or mother.risk_category or "Normal"
    return f"""ANC Mother Delivery Reminder

PHC: {mother.phc}
Mother Name: {mother.mother_name}
Village: {mother.village}
EDD: {edd_text}
Days Remaining: {candidate.days_remaining}
Risk Category: {risk_text}
VHN: {mother.vhn_name}
VHN Mobile: {mother.vhn_mobile_number}
Remarks: {mother.remarks}

Please ensure follow-up, counselling, and referral if required.

Thank you."""
