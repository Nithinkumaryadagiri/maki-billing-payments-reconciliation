# Maki Billing Payments Reconciliation

Synthetic learning project. This repository uses synthetic demo data only and was built for learning and portfolio practice. It is not production finance software and contains no real company, customer or employee data.

## Purpose

Customer billing, supplier payments and cash reconciliation with overdue and unmatched item tracking.

## Features

- Matches customer invoices to receipts by reference first, then by amount and date window
- Tracks supplier invoices through approved, paid and overdue states with due date checks
- Separates exact matches, partial payments, overpayments and unmatched cash items
- Calculates receivables, payables and expected cash movement for weekly finance review
- Produces an action list with owners so billing and payment issues do not age silently

## How to run

```bash
python3 main.py
```

## How to test

```bash
python3 -m unittest test_main.py -v
```

## Architecture

```mermaid
flowchart LR
    A[Customer invoices] --> C[Reconciliation engine]
    B[Bank receipts] --> C
    D[Supplier invoices] --> E[Payment schedule]
    C --> F[Exceptions and actions]
    E --> F
    F --> G[Cash review summary]
```

Invoices and payments are normalised into simple records. Matching runs in strict order, reference match before amount match, so weak matches never hide stronger evidence. Remaining items become explicit exceptions.

## Files

- `main.py` contains the deterministic standard library implementation and demo.
- `test_main.py` contains three unit tests for the core logic.
- `ARCHITECTURE.md` explains design choices, data flow and limitations.
- `config.json` holds the small set of review thresholds and settings.

## Limitations

- Demo data is synthetic and small, so results show logic rather than real finance performance.
- Excel and Sheets remain the review surface for a finance team, this code supports clean inputs and checks.
- A real deployment would need access control, audit history, backups and finance owner approval.
