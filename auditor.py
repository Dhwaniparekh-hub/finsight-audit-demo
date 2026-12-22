import json

# Load policy rules from JSON
with open("policy_config.json", "r") as f:
    policy = json.load(f)

# Sample receipts matching Screen 04 (Team Audit Queue)
receipts = [
    {
        "id": "#UBR-994821",
        "vendor": "Uber India",
        "category": "local_travel",
        "amount": 840.00,
        "confidence": 0.62,
        "blurry_date": True,
    },
    {
        "id": "#IND-44210",
        "vendor": "IndiGo Airlines",
        "category": "flight",
        "amount": 6420.00,
        "confidence": 0.98,
        "blurry_date": False,
    },
    {
        "id": "#TAJ-11082",
        "vendor": "Taj Coromandel",
        "category": "hotel_tier1",
        "amount": 4200.00,
        "confidence": 0.94,
        "blurry_date": False,
    },
    {
        "id": "#BT-88319",
        "vendor": "Blue Tokai",
        "category": "team_meals",
        "amount": 480.00,
        "confidence": 0.99,
        "blurry_date": False,
    },
]

def audit_receipt(receipt, rules):
    min_conf = rules["min_confidence"]
    caps = rules["caps_inr"]

    # Check 1: OCR confidence or blurry date
    if receipt["confidence"] < min_conf or (rules["flag_blur_dates"] and receipt["blurry_date"]):
        return "Flagged", "Low OCR clarity or blurry date — human review required"

    # Check 2: Policy cap check
    cap = caps.get(receipt["category"])
    if cap is not None and receipt["amount"] > cap:
        return "Cap Exceeded", f"Rs. {receipt['amount']} exceeds Rs. {cap} cap"

    # Passed both checks
    return "Auto-Approved", "Meets OCR threshold and policy limits"

# Run audit and print results
print(f"Running {policy['engine']} (Min Confidence: {int(policy['min_confidence'] * 100)}%)\n")
for r in receipts:
    status, reason = audit_receipt(r, policy)
    print(f"{r['id']} | {r['vendor']:<16} | Rs. {r['amount']:<8} | {int(r['confidence']*100)}% | {status} ({reason})")
