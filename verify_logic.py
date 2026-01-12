import json
import sys
import os

# Ensure we can import from the current directory
sys.path.append(os.getcwd())

from models import InvoiceData
from logic_engine import verify_invoice

def run_verification():
    print("Loading sample invoice...")
    try:
        with open("invoice_sample.json", "r") as f:
            invoice_json = json.load(f)
    except FileNotFoundError:
        print("Error: invoice_sample.json not found.")
        return
    
    print("Parsing invoice data...")
    try:
        invoice = InvoiceData(**invoice_json)
    except Exception as e:
        print(f"Error parsing invoice: {e}")
        return
    
    print(f"Verifying invoice {invoice.invoice_id} for vendor {invoice.vendor_id}...")
    results = verify_invoice(invoice)
    
    print("Logging decision to audit trail...")
    from audit import log_decision
    log_decision(invoice.invoice_id, results)
    
    print("\nVerification Results:")
    for r in results:
        print(f"Rule: {r.rule_name}")
        print(f"  Expected: {r.expected_value}")
        print(f"  Actual:   {r.actual_value}")
        print(f"  Status:   {r.status}")
        print(f"  Severity: {r.severity}")
        print("-" * 20)

if __name__ == "__main__":
    run_verification()
