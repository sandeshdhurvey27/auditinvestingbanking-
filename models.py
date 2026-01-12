from pydantic import BaseModel
from typing import List, Optional

class ContractTerms(BaseModel):
    committed_capital: float
    management_fee_rate: float
    fee_frequency: str

class Contract(BaseModel):
    vendor_id: str
    vendor_name: str
    contract_terms: ContractTerms

class InvoiceLineItem(BaseModel):
    description: str
    amount: float

class InvoiceData(BaseModel):
    invoice_id: str
    vendor_id: str
    vendor_name: str
    invoice_date: str
    billing_period: str
    line_items: List[InvoiceLineItem]
    total_amount: float

class VerificationResult(BaseModel):
    rule_name: str
    expected_value: float
    actual_value: float
    delta: float
    status: str  # "PASS" or "FAIL"
    severity: str # "HIGH", "MEDIUM", "LOW"
