import json
import re

from collections import defaultdict

# Load policy rules from JSON
with open("policy_config.json", "r") as f:
    policy = json.load(f)

# Sample receipts matching Screen 04 (Team Audit Queue)
receipts = [
    {
        "id": "#UBR-994821",
        "employee": "Dhwani P.",
        "date": "2026-12-12",
        "vendor": "Uber India",
        "category": "local_travel",
        "amount": 840.00,
        "confidence": 0.62,
        "blurry_date": True,
    },
    {
        "id": "#IND-44210",
        "employee": "Dhwani P.",
        "date": "2026-12-12",
        "vendor": "IndiGo Airlines",
        "category": "flight",
        "amount": 6420.00,
        "confidence": 0.98,
        "blurry_date": False,
    },
    {
        "id": "#TAJ-11082",
        "employee": "Aarav M.",
        "date": "2026-12-12",
        "vendor": "Taj Coromandel",
        "category": "hotel_tier1",
        "amount": 4200.00,
        "confidence": 0.94,
        "blurry_date": False,
    },
    {
        "id": "#BT-88319",
        "employee": "Dhwani P.",
        "date": "2026-12-12",
        "vendor": "Blue Tokai",
        "category": "team_meals",
        "amount": 480.00,
        "confidence": 0.99,
        "blurry_date": False,
    },
]

def audit_receipt(receipt, rules, daily_totals):
    min_conf = rules["min_confidence"]
    caps = rules["caps_inr"]
    daily_cap = rules.get("daily_cap_inr")

    # Check 1: OCR confidence or blurry date
    if receipt["confidence"] < min_conf or (rules["flag_blur_dates"] and receipt["blurry_date"]):
        return "Flagged", "Low OCR clarity or blurry date — human review required"

    # Check 2: Category policy cap (including flights)
    cap = caps.get(receipt["category"])
    if cap is None:
        return "Flagged", f"Unknown category '{receipt['category']}' — human review required"
    if receipt["amount"] > cap:
        return "Cap Exceeded", f"Rs. {receipt['amount']} exceeds Rs. {cap} {receipt['category']} cap"

    # Check 3: Daily spend cap per employee & date
    day_key = (receipt["employee"], receipt["date"])
    new_total = daily_totals[day_key] + receipt["amount"]
    if daily_cap is not None and new_total > daily_cap:
        return "Cap Exceeded", f"Daily total Rs. {new_total} exceeds Rs. {daily_cap} daily cap"

    # Record spend and auto-approve
    daily_totals[day_key] = new_total
    
    if not rules.get("auto_approve", True):
        return "Pending Manual Review", "Auto-approve is turned off in policy settings"

    # Record spend and auto-approve
    daily_totals[day_key] = new_total
    return "Auto-Approved", "Meets OCR threshold and policy limits"



# Optional: Real image OCR helper using Tesseract (requires: pip install pytesseract pillow)
def extract_receipt_ocr(image_path):
    """Reads a real receipt image and returns text, avg confidence (0.0-1.0), parsed amount, date, and blurry_date flag."""
    import pytesseract
    from PIL import Image

    img = Image.open(image_path)
    data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
    text = pytesseract.image_to_string(img).strip()

    # Fixed: handles both int and str "-1" entries safely
    confs = [float(c) for c in data["conf"] if float(c) >= 0]
    avg_conf = (sum(confs) / len(confs) / 100) if confs else 0.0

    # Basic date extraction (e.g., 12/12/2026, 12-12-2026, or 12 Dec 2026)
    date_match = re.search(
        r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4})\b",
        text,
        re.IGNORECASE,
    )
    parsed_date = date_match.group(1) if date_match else None
    blurry_date = parsed_date is None

    # Basic amount extraction (picks the largest Rs./INR/Total number found)
    amount_matches = re.findall(
        r"(?:Rs\.?|INR|Total[:\s]*)\s*([0-9]+(?:,[0-9]{2,3})*(?:\.[0-9]{1,2})?)",
        text,
        re.IGNORECASE,
    )
    amounts = [float(a.replace(",", "")) for a in amount_matches]
    parsed_amount = max(amounts) if amounts else 0.0

    return {
        "text": text,
        "confidence": round(avg_conf, 2),
        "amount": parsed_amount,
        "date": parsed_date,
        "blurry_date": blurry_date,
    }


# Run audit and print results
if __name__ == "__main__":
    daily_totals = defaultdict(float)
    print(f"Running {policy['engine']} (Min Confidence: {int(policy['min_confidence'] * 100)}%, Daily Cap: Rs. {policy['daily_cap_inr']})\n")
    for r in receipts:
        status, reason = audit_receipt(r, policy, daily_totals)
        print(f"{r['id']} | {r['vendor']:<16} | Rs. {r['amount']:<8} | {int(r['confidence']*100)}% | {status} ({reason})")
