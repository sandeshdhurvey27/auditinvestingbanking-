# Agentic RAG Verification Engine

This project is a Proof of Concept (PoC) for an automated invoice verification system. It uses an "Agentic RAG" approach to validate investment invoices against contract terms.

## Features

-   **Contract Verification**: Automatically compares invoice claims against `contracts_db.json`.
-   **Logic Engine**: Mathematically verifies fees based on committed capital and rates (no LLM guessing for math).
-   **PDF Support**: Uses **Gemini 1.5 Flash** to extract structured data from PDF invoices.
-   **Flexible Schema**: Automatically adapts to different JSON invoice formats (e.g., nested metadata).
-   **Audit Trail**: Logs all decisions to `audit_log.json`.

## Project Structure

-   `app.py`: Main Streamlit dashboard.
-   `logic_engine.py`: Core business logic for contract comparisons.
-   `pdf_extractor.py`: Gemini integration for PDF parsing.
-   `models.py`: Pydantic data models.
-   `contracts_db.json`: The source of truth for contract terms.

## Setup

1.  **Clone the repository**
2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run the application**:
    ```bash
    streamlit run app.py
    ```

## Usage

1.  **Select an Invoice**: Upload a JSON or PDF invoice via the sidebar.
    -   *Sample files provided: `invoice_sample.json`, `s1.json`*
2.  **PDFs**: If uploading a PDF, enter your **Gemini API Key** in the sidebar.
3.  **Review**: Check the "Truth Table" for discrepancies.
4.  **Decision**: Click "Approve" or "Reject" to log the decision.

## Logic Explanation

The engine verifies the **Quarterly Management Fee** using the formula:
```
(Committed Capital * Rate) / 4
```
*Example: ($100M * 2%) / 4 = $500,000*
