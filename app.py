import streamlit as st
import pandas as pd
import json
from models import InvoiceData
from logic_engine import verify_invoice
from audit import log_decision

# Set page configuration
st.set_page_config(page_title="Agentic RAG Verification Engine", layout="wide")

# Sidebar
st.sidebar.title("Configuration")
api_key = st.sidebar.text_input("Gemini API Key", type="password")

st.sidebar.title("Upload Invoice")
uploaded_file = st.sidebar.file_uploader("Choose an invoice (JSON or PDF)", type=["json", "pdf"])

invoice_json = None

# Load default if nothing uploaded
if not uploaded_file:
    # Try to load the sample file from disk for demo purposes
    try:
        with open("invoice_sample.json", "r") as f:
            invoice_json = json.load(f)
        st.sidebar.info("Loaded default sample invoice.")
    except FileNotFoundError:
        st.sidebar.warning("Upload an invoice to begin.")
else:
    if uploaded_file.type == "application/json":
        raw_json = json.load(uploaded_file)
        
        # Schema Normalization
        # Check if it's the `s1.json` format (nested invoice_metadata)
        if "invoice_metadata" in raw_json:
            try:
                meta = raw_json.get("invoice_metadata", {})
                totals = raw_json.get("totals", {})
                vendor = meta.get("vendor", {})
                
                # Normalize to InvoiceData model
                # Logic: If line items are missing, assume the total amount is the management fee (common in simple PoCs)
                # Billing Period: derived or "Unknown"
                
                # Vendor ID: The logic engine needs "V-101". 
                # We can do a simple lookup or pass what we have.
                # Ideally, we'd lookup vendor_id from contracts_db based on name "Apex Capital Partners".
                # For this PoC, I'll hardcode the mapping if name matches.
                vendor_name_in_file = vendor.get("entity_name", "")
                vendor_id = "Unknown"
                if "Apex Capital" in vendor_name_in_file:
                     vendor_id = "V-101" # Mapping to our known vendor
                
                invoice_json = {
                    "invoice_id": meta.get("invoice_id"),
                    "vendor_id": vendor_id,
                    "vendor_name": vendor_name_in_file,
                    "invoice_date": meta.get("issue_date"),
                    "billing_period": "Unknown (Derived)", # s1.json doesn't have it
                    "line_items": [
                        {
                            "description": "Total Due (Assumed Management Fee)",
                            "amount": totals.get("total_due", 0.0)
                        }
                    ],
                    "total_amount": totals.get("total_due", 0.0)
                }
                st.info("Detected alternate JSON schema. Normalized data for verification.")
            except Exception as e:
                st.error(f"Error validating alternate schema: {e}")
                invoice_json = None
        else:
            # Standard format
            invoice_json = raw_json

    elif uploaded_file.type == "application/pdf":
        if not api_key:
            st.error("Please provide a Gemini API Key to process PDF files.")
        else:
            with st.spinner("Extracting data from PDF using Gemini..."):
                try:
                    from pdf_extractor import extract_invoice_data
                    invoice_json = extract_invoice_data(uploaded_file, api_key)
                    st.success("Data extracted successfully!")
                    
                    # Show extracted data for verification
                    with st.expander("View Extracted JSON"):
                        st.json(invoice_json)
                        
                except Exception as e:
                    st.error(f"Failed to extract data: {e}")
                    invoice_json = None

# Main Section
st.title("Agentic RAG Verification Engine")

if invoice_json:
    try:
        # Parse Invoice
        invoice = InvoiceData(**invoice_json)
        
        # Verify
        results = verify_invoice(invoice)
        
        # Create Data for Truth Table
        data = []
        for r in results:
            data.append({
                "Rule": r.rule_name,
                "Expected Value": f"${r.expected_value:,.2f}",
                "Actual Value": f"${r.actual_value:,.2f}",
                "Delta": f"${r.delta:,.2f}",
                "Status": r.status,
                "Severity": r.severity
            })
        
        df = pd.DataFrame(data)
        
        # Display Truth Table
        st.subheader("Truth Table")
        
        # Highlight FAIL rows
        def highlight_fail(row):
            return ['background-color: #ffcccc' if row.Status == 'FAIL' else '' for _ in row]

        st.dataframe(df.style.apply(highlight_fail, axis=1))
        
        # Agent Reasoning
        st.subheader("Agent Reasoning")
        if any(r.status == "FAIL" for r in results):
             # Find the management fee result for specific messaging
             mgmt_result = next((r for r in results if r.rule_name == "Management Fee Verification"), None)
             if mgmt_result:
                 st.markdown(f"""
                 > **Discrepancy Detected:**
                 > The contract specifies a **2.0% annual rate** on **$100M committed capital**.
                 > Expected Quarterly fee is **${mgmt_result.expected_value:,.2f}**.
                 > Invoice claims **${mgmt_result.actual_value:,.2f}**.
                 """)
             else:
                 st.markdown("> **Issues Detected:** Review the Truth Table for details.")
        else:
            st.success("All checks passed. Invoice matches contract terms.")

        # Buttons
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Approve", type="primary"):
                log_decision(invoice.invoice_id, results)
                st.success(f"Invoice {invoice.invoice_id} Approved! Decision logged.")
        
        with col2:
            if st.button("Reject", type="secondary"):
                log_decision(invoice.invoice_id, results) # Log the results anyway, or maybe add a rejected flag?
                st.error(f"Invoice {invoice.invoice_id} Rejected! Decision logged.")

    except Exception as e:
        st.error(f"Error processing invoice: {e}")

else:
    st.write("Please upload an invoice to verify.")
