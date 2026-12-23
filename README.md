# FinSight — AI Expense & Policy Auditor

> Reads receipts, checks them against company policy, and asks a human when unsure.

FinSight is an end-to-end **human-in-the-loop** expense auditing concept pairing a 6-screen Figma UI prototype with a configurable Python rule engine (`auditor.py` + `policy_config.json`).

---

## Core Workflow (6 Figma Screens)

1. **01. Upload Receipt** (`assets/01-Upload.png`) — Entry point for submitting receipts with updated category policy references (including `Rs. 650` meal cap).
2. **02. AI Audit (Pass)** (`assets/02-audit-pass.png`) — High-confidence receipt clearing OCR and policy checks for auto-approval.
3. **03. Policy Flag (Human Review)** (`assets/03-policy-flag.png`) — Side-by-side review screen for uncertain receipts (e.g., Uber India `#UBR-994821`, `Rs. 840`, `62%` OCR clarity / blurry date).
4. **03b. Over-Cap Review** (`assets/03b-over-cap-review.png`) — Dedicated exception flow for over-limit claims (e.g., Taj Coromandel `#TAJ-11082`, `Rs. 4,200` vs. `Rs. 4,000` cap) with an **Override / Decision Reason** field, **Approve with Exception**, and **Reject Expense** actions.
5. **04. Team Audit Queue** (`assets/04-audit-queue.png`) — Centralized triage dashboard showing an **88.0%** auto-approval rate (`125 / 142` receipts) and filterable states: `All (142)` · `Auto-Approved (125)` · `Flagged (12)` · `Cap Exceeded (5)`.
6. **05. Policy & AI Settings** (`assets/05-settings.png`) — Admin control panel synced with `policy_config.json` to configure OCR confidence (`85%`), blurry-date flagging, category caps (Local Travel, Team Meals, Hotel Tier 1, Flights), and Daily Spend Cap (`Rs. 10,000`).

---

## Policy Engine (`policy_config.json` + `auditor.py`)

Every rule in `policy_config.json` is wired into `auditor.py`:

* `min_confidence` (`0.85`): Routes receipts below 85% OCR confidence to human review.
* `flag_blur_dates` (`true`): Flags blurry or unreadable receipt dates regardless of overall score.
* `caps_inr`: Enforces INR category limits (`local_travel`: 1000.0, `team_meals`: 650.0, `hotel_tier1`: 4000.0, `flight`: 8000.0).
* `daily_cap_inr` (`10000.0`): Tracks cumulative spend per employee and date to catch split receipts.
* `auto_approve` (`true`): When turned off, routes passing receipts to `Pending Manual Review`.

### OCR Status
* An optional **`extract_receipt_ocr(image_path)`** helper using `pytesseract` and `Pillow` is written in `auditor.py` to read receipt text, compute word-level confidence scores, and parse basic amounts and dates. **Status:** *OCR function written, testing in progress.*

---

## Run Locally

```bash
python3 auditor.py
