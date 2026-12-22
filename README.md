# FinSight — AI Expense & Policy Audit Demo

A lightweight Python simulation of the **FinSight** expense auditing workflow designed in Figma. It loads configurable policy rules from `policy_config.json` and evaluates sample receipts to demonstrate how automated checks and human-in-the-loop flagging work together.

## What It Does
- **OCR Confidence Check:** Flags receipts scoring below `min_confidence` (default `85%`) or containing blurry dates when `flag_blur_dates` is enabled.
- **Policy Cap Check:** Compares receipt amounts against INR category limits (`local_travel`, `team_meals`, `hotel_tier1`).
- **Clear Triage Output:** Classifies each receipt as `Auto-Approved`, `Flagged`, or `Cap Exceeded` with a reason.

## Files
- `policy_config.json` — Editable engine settings, OCR threshold, and INR spend caps.
- `auditor.py` — Rule engine and sample receipt dataset matching the FinSight UI prototype.

## Run Locally
```bash
python3 auditor.py
```

## UI Screens (Figma Prototype)

### 01. Upload Receipt
![Upload Receipt](assets/01-Upload.png)

### 02. AI Audit (Pass)
![AI Audit Pass](assets/02-audit-pass.png)

### 03. Policy Flag (Human Review)
![Policy Flag](assets/03-policy-flag.png)

### 04. Team Audit Queue
![Team Audit Queue](assets/04-audit-queue.png)

### 05. Policy & AI Settings
![Policy Settings](assets/05-settings.png)

