import json
import datetime
import os
from typing import List, Dict, Any
from models import VerificationResult

AUDIT_LOG_PATH = 'audit_log.json'

def log_decision(invoice_id: str, results: List[VerificationResult]):
    """
    Appends a JSON entry to a local file audit_log.json.
    """
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "invoice_id": invoice_id,
        "results": [result.dict() for result in results]
    }
    
    # Read existing logs or start new
    logs = []
    if os.path.exists(AUDIT_LOG_PATH):
        try:
            with open(AUDIT_LOG_PATH, 'r') as f:
                content = f.read()
                if content:
                    logs = json.loads(content)
        except json.JSONDecodeError:
            print("Warning: audit_log.json is corrupted. Starting fresh.")
    
    logs.append(entry)
    
    with open(AUDIT_LOG_PATH, 'w') as f:
        json.dump(logs, f, indent=4)
