import json
from models import InvoiceData
from logic_engine import verify_invoice

def normalize_and_verify():
    print("Loading s1.json...")
    with open("s1.json", "r") as f:
        raw_json = json.load(f)

    print("Normalizing data...")
    if "invoice_metadata" in raw_json:
        meta = raw_json.get("invoice_metadata", {})
        totals = raw_json.get("totals", {})
        vendor = meta.get("vendor", {})
        
        vendor_name_in_file = vendor.get("entity_name", "")
        vendor_id = "Unknown"
        if "Apex Capital" in vendor_name_in_file:
                vendor_id = "V-101" 
        
        invoice_json = {
            "invoice_id": meta.get("invoice_id"),
            "vendor_id": vendor_id,
            "vendor_name": vendor_name_in_file,
            "invoice_date": meta.get("issue_date"),
            "billing_period": "Unknown (Derived)",
            "line_items": [
                {
                    "description": "Total Due (Assumed Management Fee)",
                    "amount": totals.get("total_due", 0.0)
                }
            ],
            "total_amount": totals.get("total_due", 0.0)
        }
    else:
        print("Not s1.json format")
        return

    print(f"Normalized Invoice: {invoice_json['invoice_id']} / {invoice_json['vendor_id']}")
    
    invoice = InvoiceData(**invoice_json)
    results = verify_invoice(invoice)
    
    print("\nVerification Results:")
    for r in results:
        print(f"Rule: {r.rule_name}")
        print(f"  Expected: {r.expected_value}")
        print(f"  Actual:   {r.actual_value}")
        print(f"  Status:   {r.status}")
        print(f"  Severity: {r.severity}")

if __name__ == "__main__":
    normalize_and_verify()
