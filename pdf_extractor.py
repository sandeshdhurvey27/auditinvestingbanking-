import google.generativeai as genai
import json
import typing_extensions as typing

# Define the schema for structured output
class InvoiceLineItem(typing.TypedDict):
    description: str
    amount: float

class InvoiceDataSchema(typing.TypedDict):
    invoice_id: str
    vendor_id: str
    vendor_name: str
    invoice_date: str
    billing_period: str
    line_items: list[InvoiceLineItem]
    total_amount: float

def extract_invoice_data(pdf_file, api_key: str) -> dict:
    """
    Extracts invoice data from a PDF file using Gemini.
    """
    if not api_key:
        raise ValueError("Gemini API Key is required.")

    genai.configure(api_key=api_key)

    # upload_file expects a path, but Streamlit gives a BytesIO like object.
    # We might need to save it temporarily or pass the bytes directly if supported.
    # Gemini 1.5 Pro supports PDF via File API.
    # We need to save the uploaded file to disk to use genai.upload_file
    
    import tempfile
    import os

    # Create a temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(pdf_file.getvalue())
        tmp_file_path = tmp_file.name

    try:
        # Upload the file to Gemini
        sample_file = genai.upload_file(path=tmp_file_path, display_name="Uploaded Invoice")
        
        # Select the model
        model = genai.GenerativeModel(model_name="gemini-1.5-flash") # Flash is faster/cheaper for this
        
        # Prompt
        prompt = "Extract the invoice data from this document. Return the result in JSON format matching this schema."

        # Generate content
        response = model.generate_content(
            [sample_file, prompt],
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=InvoiceDataSchema
            )
        )
        
        # Parse result
        result_json = json.loads(response.text)
        return result_json

    finally:
        # Clean up
        if os.path.exists(tmp_file_path):
            os.remove(tmp_file_path)
