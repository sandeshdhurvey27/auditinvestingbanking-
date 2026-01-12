import json
from typing import List, Optional
from models import Contract, ContractTerms, InvoiceData, VerificationResult

CONTRACTS_DB_PATH = 'contracts_db.json'

def load_contract(vendor_id: str) -> Optional[Contract]:
    """Simulates RAG retrieval by reading contracts_db.json."""
    try:
        with open(CONTRACTS_DB_PATH, 'r') as f:
            contracts = json.load(f)
            
        for contract_data in contracts:
            if contract_data.get('vendor_id') == vendor_id:
                return Contract(**contract_data)
        return None
    except FileNotFoundError:
        print(f"Error: {CONTRACTS_DB_PATH} not found.")
        return None
    except json.JSONDecodeError:
        print(f"Error: Failed to decode {CONTRACTS_DB_PATH}.")
        return None

def calculate_expected_fee(contract_terms: ContractTerms) -> float:
    """
    Calculates the expected management fee.
    Logic: (Committed Capital * Rate) / 4
    """
    # Assuming the rate is provided as a decimal (e.g., 0.02 for 2%)
    # If it was 2.0, we would divide by 100. Based on my db population, it is 0.02.
    expected_annual_fee = contract_terms.committed_capital * contract_terms.management_fee_rate
    expected_quarterly_fee = expected_annual_fee / 4
    return expected_quarterly_fee

def verify_invoice(invoice: InvoiceData) -> List[VerificationResult]:
    """
    Orchestrates the verification process.
    """
    results = []
    
    # 1. Load Contract
    contract = load_contract(invoice.vendor_id)
    
    if not contract:
        # Fail immediately if contract not found
        results.append(VerificationResult(
            rule_name="Contract Existence Check",
            expected_value=1.0, # Dummy
            actual_value=0.0,   # Dummy
            delta=1.0,
            status="FAIL",
            severity="CRITICAL"
        ))
        return results

    # 2. Check Line Items for Management Fee
    # Simplified logic: find the line item that looks like a management fee or just sum them up?
    # The prompt implies comparing "the calculated expected fee against the invoice's line item amount."
    # I'll search for a line item with a large amount or specific description, or just assume the first big one.
    # For PoC, let's assume the highest value line item is the management fee.
    
    mgmt_fee_line_item = None
    max_amount = -1.0
    for item in invoice.line_items:
        if item.amount > max_amount:
            max_amount = item.amount
            mgmt_fee_line_item = item
            
    if not mgmt_fee_line_item:
         results.append(VerificationResult(
            rule_name="Line Item Check",
            expected_value=1.0,
            actual_value=0.0,
            delta=1.0,
            status="FAIL",
            severity="HIGH"
        ))
         return results

    # 3. Calculate Expected Fee
    expected_fee = calculate_expected_fee(contract.contract_terms)
    
    # 4. Compare
    delta = abs(expected_fee - mgmt_fee_line_item.amount)
    status = "PASS" if delta < 0.01 else "FAIL" # Floating point tolerance
    severity = "LOW" if status == "PASS" else "HIGH"

    results.append(VerificationResult(
        rule_name="Management Fee Verification",
        expected_value=expected_fee,
        actual_value=mgmt_fee_line_item.amount,
        delta=mgmt_fee_line_item.amount - expected_fee,
        status=status,
        severity=severity
    ))

    return results
