import re
import json
import logging
import openai
from app.config.config import settings

logger = logging.getLogger("finance_agent")

FINANCIAL_KEYWORDS = [
    r"\brevenue\b", r"\bexpenses?\b", r"\bassets?\b", r"\bliabilit(y|ies)\b",
    r"\bprofits?\b", r"\bloss\b", r"\bcash\s+flow\b", r"\bgst\b",
    r"\binvoices?\b", r"\bbalances?\b", r"\bcredits?\b", r"\bdebits?\b",
    r"\baccount\s+number\b", r"\bbanks?\b", r"\btax(es)?\b", r"\bsales\b",
    r"\bpurchase\b", r"\breceivables?\b", r"\bpayables?\b", r"\bledgers?\b",
    r"\btransactions?\b", r"\bincomes?\b", r"\bfinancial\s+year\b", r"\bp\s*&\s*l\b"
]

REJECTION_KEYWORDS = [
    r"\bresume\b", r"\bcv\b", r"\bcurriculum\s+vitae\b", r"\bcover\s+letter\b",
    r"\bmedical\s+report\b", r"\bprescription\b", r"\bpassport\b",
    r"\bcollege\s+assignment\b", r"\bresearch\s+paper\b", r"\bquestion\s+paper\b",
    r"\bdriving\s+licence\b", r"\bdriving\s+license\b", r"\bpan\s+card\b", r"\baadhaar\b"
]

class DocumentValidator:
    @staticmethod
    def validate_document(text: str) -> dict:
        """
        Validates whether a parsed document text represents a financial document.
        Returns:
            dict: {
                "is_financial": bool,
                "confidence": float,
                "document_type": str
            }
        """
        if not text:
            logger.warning("DocumentValidator: Empty text provided. Classifying as Non-Financial.")
            return {
                "is_financial": False,
                "confidence": 1.0,
                "document_type": "Empty Document"
            }

        text_lower = text.lower()
        
        # 1. Count occurrences of financial and rejection keywords
        fin_matches = 0
        matched_fin_keywords = set()
        for pattern in FINANCIAL_KEYWORDS:
            matches = len(re.findall(pattern, text_lower))
            if matches > 0:
                fin_matches += matches
                matched_fin_keywords.add(pattern)

        rej_matches = 0
        for pattern in REJECTION_KEYWORDS:
            matches = len(re.findall(pattern, text_lower))
            if matches > 0:
                rej_matches += matches

        logger.info(f"DocumentValidator Heuristic: Financial matches={fin_matches} (distinct={len(matched_fin_keywords)}), Rejection matches={rej_matches}")

        # 2. If OpenAI key is configured, use LLM classification
        api_key = settings.OPENAI_API_KEY
        if api_key:
            try:
                client = openai.OpenAI(api_key=api_key)
                
                # Truncate text context to prevent token overflows
                content_sample = text[:4000]
                
                prompt = f"""
                You are a senior document classifier. Analyze the text content of the uploaded document and classify it.
                
                The application accepts ONLY financial documents such as:
                - Bank Statements
                - Profit & Loss Statements / Income Statements
                - Balance Sheets
                - Cash Flow Statements
                - Invoices
                - Purchase Orders
                - Sales Reports / GST Reports
                - Expense Reports / Accounts Receivable / Accounts Payable / Ledger Reports
                - Trial Balance / spreadsheets or CSV transactions history logs
                
                Reject documents such as:
                - Resumes, CVs, or Cover Letters
                - College Assignments, Research Papers, or Question Papers
                - Medical Reports or Prescriptions
                - Identifications: Passports, Aadhaar, PAN Cards, Driving Licenses
                - Books, stories, essays, articles, personal notes
                - General emails unrelated to finance, certificates, legal agreements (unless primarily financial statement logs)
                
                Document content sample:
                ---
                {content_sample}
                ---
                
                Respond in exactly the following JSON structure:
                {{
                  "is_financial": true or false,
                  "confidence": <float between 0.0 and 1.0 representing classification confidence>,
                  "document_type": "<specific type name, e.g. 'Bank Statement', 'Resume', 'Balance Sheet', 'Unsupported Document'>"
                }}
                
                Provide only raw JSON content, and no markdown wrapping or additional text.
                """
                
                completion = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=150,
                    temperature=0.0,
                    response_format={"type": "json_object"}
                )
                
                result_text = completion.choices[0].message.content.strip()
                logger.info(f"DocumentValidator AI response: {result_text}")
                
                res = json.loads(result_text)
                # Enforce structure
                if "is_financial" in res and "confidence" in res and "document_type" in res:
                    # Enforce low keywords guard
                    if res["is_financial"] and fin_matches == 0:
                        logger.warning("DocumentValidator AI override: AI classified as financial, but 0 financial keywords found. Overriding to Non-Financial.")
                        return {
                            "is_financial": False,
                            "confidence": 0.95,
                            "document_type": "Unsupported Document"
                        }
                    return {
                        "is_financial": bool(res["is_financial"]),
                        "confidence": float(res["confidence"]),
                        "document_type": str(res["document_type"])
                    }
                    
            except Exception as e:
                logger.error(f"DocumentValidator AI classification failed: {e}. Falling back to keyword heuristics.")
                
        # 3. Fallback Heuristics Classification
        # Check if rejection keywords are prominent
        if rej_matches > fin_matches:
            doc_type = "Resume / CV" if "resume" in text_lower or "cv" in text_lower else "Unsupported Document"
            return {
                "is_financial": False,
                "confidence": 0.85,
                "document_type": doc_type
            }
            
        # Financial check
        if len(matched_fin_keywords) >= 2 and fin_matches >= 3:
            # Determine likely doc type
            doc_type = "Financial Log / Spreadsheet"
            if "invoice" in text_lower:
                doc_type = "Invoice"
            elif "balance sheet" in text_lower:
                doc_type = "Balance Sheet"
            elif "profit" in text_lower and "loss" in text_lower:
                doc_type = "Profit & Loss Statement"
            elif "bank statement" in text_lower or "account number" in text_lower:
                doc_type = "Bank Statement"
                
            return {
                "is_financial": True,
                "confidence": min(0.70 + (fin_matches * 0.02), 0.95),
                "document_type": doc_type
            }
            
        # Default fallback is classification failure
        return {
            "is_financial": False,
            "confidence": 0.90,
            "document_type": "Unsupported Document"
        }
