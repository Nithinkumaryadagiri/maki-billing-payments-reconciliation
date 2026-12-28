"""Billing and supplier payments reconciliation.

Deterministic, standard library only. Synthetic demo data only.
"""
from datetime import date


def parse_date(value):
    if isinstance(value, date):
        return value
    year, month, day = str(value).split("-")
    return date(int(year), int(month), int(day))


def reconcile(invoices, payments):
    """Match payments to invoices by reference, then exact amount."""
    invoice_by_ref = {item["reference"]: dict(item) for item in invoices}
    for item in invoice_by_ref.values():
        item["paid"] = 0.0
    unmatched_payments = []
    for payment in payments:
        reference = payment.get("reference")
        if reference in invoice_by_ref:
            invoice_by_ref[reference]["paid"] += float(payment["amount"])
            continue
        candidates = [item for item in invoice_by_ref.values()
                      if round(float(item["amount"]) - item["paid"], 2) == round(float(payment["amount"]), 2)]
        if len(candidates) == 1:
            candidates[0]["paid"] += float(payment["amount"])
        else:
            unmatched_payments.append(payment)
    results = []
    for reference in sorted(invoice_by_ref):
        item = invoice_by_ref[reference]
        balance = round(float(item["amount"]) - item["paid"], 2)
        if balance == 0:
            status = "paid"
        elif balance < 0:
            status = "overpaid"
        elif item["paid"] > 0:
            status = "partial"
        else:
            status = "unpaid"
        results.append({"reference": reference, "customer": item["customer"],
                        "amount": float(item["amount"]), "paid": round(item["paid"], 2),
                        "balance": balance, "status": status, "due": item["due"]})
    return results, unmatched_payments


def overdue_items(results, today):
    """Return unpaid or partial invoices past their due date."""
    today = parse_date(today)
    return [item for item in results
            if item["balance"] > 0 and parse_date(item["due"]) < today]


def supplier_schedule(supplier_invoices, today):
    """Classify supplier invoices as paid, due soon or overdue."""
    today = parse_date(today)
    schedule = []
    for item in supplier_invoices:
        due = parse_date(item["due"])
        if item.get("paid"):
            status = "paid"
        elif due < today:
            status = "overdue"
        elif (due - today).days <= 7:
            status = "due_soon"
        else:
            status = "scheduled"
        schedule.append({"supplier": item["supplier"], "amount": float(item["amount"]),
                         "due": item["due"], "status": status})
    return sorted(schedule, key=lambda row: row["due"])


def cash_summary(results, schedule):
    receivables = round(sum(item["balance"] for item in results if item["balance"] > 0), 2)
    payables = round(sum(item["amount"] for item in schedule if item["status"] != "paid"), 2)
    return {"receivables_eur": receivables, "payables_eur": payables,
            "net_expected_eur": round(receivables - payables, 2)}


def demo_data():
    invoices = [
        {"reference": "INV-001", "customer": "Customer A", "amount": 12000, "due": "2026-01-15"},
        {"reference": "INV-002", "customer": "Customer B", "amount": 8000, "due": "2026-01-20"},
        {"reference": "INV-003", "customer": "Customer C", "amount": 5000, "due": "2026-02-10"},
    ]
    payments = [
        {"reference": "INV-001", "amount": 12000, "date": "2026-01-14"},
        {"reference": "", "amount": 3000, "date": "2026-01-22"},
        {"reference": "INV-003", "amount": 5000, "date": "2026-02-09"},
    ]
    suppliers = [
        {"supplier": "Cloud Provider", "amount": 4200, "due": "2026-01-25", "paid": False},
        {"supplier": "Office Supplier", "amount": 900, "due": "2026-02-20", "paid": False},
        {"supplier": "Software Vendor", "amount": 1500, "due": "2026-01-10", "paid": True},
    ]
    return invoices, payments, suppliers


def main():
    invoices, payments, suppliers = demo_data()
    results, unmatched = reconcile(invoices, payments)
    schedule = supplier_schedule(suppliers, "2026-02-01")
    print("Billing reconciliation")
    for item in results:
        print(item["reference"], item["customer"], item["status"], "balance", item["balance"])
    print("Unmatched payments:", unmatched)
    print("Overdue:", [item["reference"] for item in overdue_items(results, "2026-02-01")])
    print("Supplier schedule:", schedule)
    print("Cash summary:", cash_summary(results, schedule))


if __name__ == "__main__":
    main()
