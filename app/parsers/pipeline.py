import os
import re
import logging
from typing import Dict, Any, List, Tuple, Optional
from fastapi import HTTPException

from app.parsers.pdf_parser import PDFParser
from app.parsers.csv_parser import CSVParser
from app.parsers.excel_parser import ExcelParser
from app.parsers.image_parser import ImageParser
from app.parsers.base_parser import BaseParser

logger = logging.getLogger("finance_agent")

# Map target name to regex patterns (Comprehensive & intelligent)
FINANCIAL_PATTERNS = {
    "Revenue": [
        r"(?i)\b(total revenue|revenue|sales|sales revenue|income|operating income|turnover|operating revenue|total sales|total income)\b"
    ],
    "Sales": [
        r"(?i)(?<!cost of\s)(?<!cost\s)\b(sales|sales revenue|total sales)\b"
    ],
    "Cost of Goods Sold": [
        r"(?i)\b(cost of goods sold|cogs|cost of sales|cost of revenue)\b"
    ],
    "Gross Profit": [
        r"(?i)\b(gross profit|gross margin|gross profit margin)\b"
    ],
    "Operating Expenses": [
        r"(?i)\b(operating expenses|total operating expenses|opex|operating costs|total operating costs|operating expense|total expenses|(?<!interest\s)(?<!depreciation\s)(?<!non-operating\s)(?<!prepaid\s)expenses|(?<!interest\s)(?<!depreciation\s)(?<!non-operating\s)(?<!prepaid\s)expense)\b"
    ],
    "Net Profit": [
        r"(?i)\b(net profit|net income|net earnings|profit after tax|pat|(?<!gross\s)(?<!operating\s)profit|net profit margin)\b"
    ],
    "Cash": [
        r"(?i)\b(cash|cash and cash equivalents|cash balance|cash position|bank balance|cash at bank|liquid assets)\b"
    ],
    "Bank Balance": [
        r"(?i)\b(bank balance|cash at bank|bank balances)\b"
    ],
    "Assets": [
        r"(?i)\b(total assets|assets)\b"
    ],
    "Current Assets": [
        r"(?i)\b(total current assets|current assets)\b"
    ],
    "Fixed Assets": [
        r"(?i)\b(total fixed assets|fixed assets|non-current assets)\b"
    ],
    "Liabilities": [
        r"(?i)\b(total liabilities|liabilities)\b"
    ],
    "Current Liabilities": [
        r"(?i)\b(total current liabilities|current liabilities)\b"
    ],
    "Equity": [
        r"(?i)\b(total equity|shareholders. equity|equity|net worth)\b"
    ],
    "Accounts Receivable": [
        r"(?i)\b(accounts receivable|trade receivables|receivables|debtors)\b"
    ],
    "Accounts Payable": [
        r"(?i)\b(accounts payable|trade payables|payables|creditors)\b"
    ],
    "Inventory": [
        r"(?i)\b(inventory|inventories|stocks|stock in hand)\b"
    ],
    "Tax": [
        r"(?i)\b(tax|income tax|provision for income taxes|taxes)\b"
    ],
    "Interest Expense": [
        r"(?i)\b(interest expense|finance costs|interest paid)\b"
    ],
    "Depreciation": [
        r"(?i)\b(depreciation|depreciation and amortization|amortization)\b"
    ]
}

# Regex to capture currency and number strings like $ 5,200,000, 5200000, (25,000)
NUMERIC_CANDIDATE_REGEX = r"\(?\s*(?:₹|Rs\.?|INR|\$)?\s*-?\s*[0-9]+(?:[0-9,.\s]*[0-9])?\s*\)?"

def parse_number_string(raw_str: str) -> Optional[float]:
    # Check for negative brackets or minus
    is_negative = False
    clean_str = raw_str.strip()
    if clean_str.startswith("-"):
        is_negative = True
        clean_str = clean_str[1:]
    elif clean_str.startswith("(") and clean_str.endswith(")"):
        is_negative = True
        clean_str = clean_str[1:-1]
        
    # Strip common currency prefixes and noise
    prefixes = [r"₹", r"\$", r"rs\.", r"rs", r"inr"]
    for pref in prefixes:
        clean_str = re.sub(f"^{pref}", "", clean_str, flags=re.IGNORECASE).strip()
        
    # Remove commas and spaces
    clean_str = clean_str.replace(",", "").replace(" ", "")
    
    try:
        val = float(clean_str)
        if is_negative:
            val = -val
        return val
    except ValueError:
        return None

def extract_best_number_from_line(line: str, pat: str) -> Optional[float]:
    # Split the line by the matched pattern and search after the pattern first
    parts = re.split(pat, line, maxsplit=1)
    right_part = parts[1] if len(parts) > 1 else line
    
    candidates = re.findall(NUMERIC_CANDIDATE_REGEX, right_part)
    if not candidates:
        candidates = re.findall(NUMERIC_CANDIDATE_REGEX, line)
        
    valid_candidates = []
    for cand in candidates:
        val = parse_number_string(cand)
        if val is not None:
            valid_candidates.append((cand, val))
            
    if not valid_candidates:
        return None
        
    scored_candidates = []
    for idx, (cand, val) in enumerate(valid_candidates):
        score = 0
        cand_clean = cand.strip()
        
        if any(c in cand_clean for c in ["₹", "$", "Rs", "INR", "rs", "inr"]):
            score += 100
        if "," in cand_clean:
            score += 50
        if cand_clean.startswith("-") or (cand_clean.startswith("(") and cand_clean.endswith(")")):
            score += 20
        if re.match(r"^(19|20)\d{2}$", cand_clean.replace(" ", "")):
            score -= 80
        abs_val = abs(val)
        if abs_val > 1000:
            score += 10
            
        scored_candidates.append((score, idx, val))
        
    # Sort by score descending, then by index descending (prefer rightmost)
    scored_candidates.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return scored_candidates[0][2]

def extract_financial_value_from_text(text: str, patterns: list) -> Optional[Tuple[float, str]]:
    """
    Scans document text lines for matching regular expressions.
    Extracts the nearest numeric value found on matching lines.
    """
    lines = text.split("\n")
    for line in lines:
        for pat in patterns:
            if re.search(pat, line):
                val = extract_best_number_from_line(line, pat)
                if val is not None:
                    return val, "High"
    return None

def extract_financial_value_from_table(table: List[List[str]], patterns: list) -> Optional[float]:
    for row in table:
        row_cells = [str(cell).strip() for cell in row if cell is not None]
        matches_pattern = False
        matched_idx = -1
        for idx, cell in enumerate(row_cells):
            for pat in patterns:
                if re.search(pat, cell):
                    matches_pattern = True
                    matched_idx = idx
                    break
            if matches_pattern:
                break
        
        if matches_pattern:
            numeric_vals = []
            for idx, cell in enumerate(row_cells):
                if idx == matched_idx:
                    continue
                val = parse_number_string(cell)
                if val is not None:
                    score = 0
                    if any(c in cell for c in ["₹", "$", "Rs", "INR", "rs", "inr"]):
                        score += 100
                    if "," in cell:
                        score += 50
                    if re.match(r"^(19|20)\d{2}$", cell.replace(" ", "")):
                        score -= 80
                    numeric_vals.append((score, idx, val))
            
            if numeric_vals:
                numeric_vals.sort(key=lambda x: (x[0], x[1]), reverse=True)
                return numeric_vals[0][2]
    return None

def extract_field_value(page: dict, patterns: list) -> Optional[Tuple[float, str]]:
    # 1. Try table-based extraction if tables exist
    tables = page.get("tables", [])
    if tables:
        for table in tables:
            val = extract_financial_value_from_table(table, patterns)
            if val is not None:
                return val, "High"
                
    # 2. Fallback to text extraction
    page_text = page.get("text", "")
    if page_text:
        return extract_financial_value_from_text(page_text, patterns)
        
    return None

def aggregate_transactions(pages: List[dict]) -> Dict[str, float]:
    total_positive = 0.0
    total_negative = 0.0
    has_transactions = False
    
    for page in pages:
        tables = page.get("tables", [])
        for table in tables:
            if not table or len(table) < 2:
                continue
                
            headers = [str(h).strip().lower() for h in table[0]]
            
            # Find column indices
            amount_idx = -1
            debit_idx = -1
            credit_idx = -1
            
            for idx, h in enumerate(headers):
                if h in ["amount", "value", "net amount", "total amount", "tx amount", "balance"]:
                    amount_idx = idx
                elif h in ["debit", "dr", "payment", "withdrawal", "expense", "expenses", "amount debited"]:
                    debit_idx = idx
                elif h in ["credit", "cr", "deposit", "receipt", "income", "revenue", "amount credited"]:
                    credit_idx = idx
                    
            if amount_idx != -1 or debit_idx != -1 or credit_idx != -1:
                has_transactions = True
                for row in table[1:]:
                    row_cells = [str(cell).strip() for cell in row]
                    
                    def parse_cell(idx: int) -> float:
                        if idx >= 0 and idx < len(row_cells):
                            val = parse_number_string(row_cells[idx])
                            return val if val is not None else 0.0
                        return 0.0
                    
                    if amount_idx != -1:
                        val = parse_cell(amount_idx)
                        if val > 0:
                            total_positive += val
                        elif val < 0:
                            total_negative += abs(val)
                    else:
                        if debit_idx != -1:
                            total_negative += abs(parse_cell(debit_idx))
                        if credit_idx != -1:
                            total_positive += abs(parse_cell(credit_idx))
                            
    return {
        "has_transactions": has_transactions,
        "revenue": total_positive,
        "expenses": total_negative
    }

class ParsingPipeline:
    @staticmethod
    def get_parser(extension: str) -> BaseParser:
        ext = extension.lower()
        if ext == ".pdf":
            return PDFParser()
        elif ext == ".csv":
            return CSVParser()
        elif ext in [".xls", ".xlsx"]:
            return ExcelParser()
        elif ext in [".png", ".jpg", ".jpeg"]:
            return ImageParser()
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file extension '{extension}' for parsing."
            )

    @classmethod
    def parse_document(cls, filepath: str, document_id: int, original_filename: str) -> Dict[str, Any]:
        """
        Coordinates correct parser based on extension, and scans text/tables for financial data.
        """
        if not os.path.exists(filepath):
            raise HTTPException(
                status_code=404,
                detail=f"Uploaded file '{original_filename}' is missing from local storage."
            )

        _, ext = os.path.splitext(filepath)
        parser = cls.get_parser(ext)

        logger.info(f"Pipeline: Running parser {parser.__class__.__name__} for Document ID: {document_id}")
        parsed_data = parser.parse(filepath, document_id, original_filename)

        # Mine matching financial patterns from pages text and tables
        financial_values = []
        extracted_fields = {}
        
        for page in parsed_data.get("pages", []):
            page_num = page.get("page_number", 1)
            sheet_name = page.get("sheet_name")

            for field_name, patterns in FINANCIAL_PATTERNS.items():
                if field_name in extracted_fields:
                    continue
                val_res = extract_field_value(page, patterns)
                if val_res is not None:
                    val, confidence = val_res
                    extracted_fields[field_name] = {
                        "field_name": field_name,
                        "field_value": val,
                        "unit": "currency",
                        "currency": "INR",
                        "source_document": original_filename,
                        "page_number": page_num,
                        "sheet_name": sheet_name,
                        "confidence": confidence
                    }

        # Check if we should use transaction aggregation as refinement/fallback
        agg = aggregate_transactions(parsed_data.get("pages", []))
        if agg["has_transactions"]:
            logger.info(f"Pipeline: Detected transactional table. Aggregated revenue={agg['revenue']}, expenses={agg['expenses']}")
            
            if agg["revenue"] > 0 and (extracted_fields.get("Revenue") is None or extracted_fields["Revenue"]["field_value"] == 0):
                extracted_fields["Revenue"] = {
                    "field_name": "Revenue",
                    "field_value": agg["revenue"],
                    "unit": "currency",
                    "currency": "INR",
                    "source_document": original_filename,
                    "page_number": 1,
                    "sheet_name": None,
                    "confidence": "High"
                }
            if agg["expenses"] > 0 and (extracted_fields.get("Operating Expenses") is None or extracted_fields["Operating Expenses"]["field_value"] == 0):
                extracted_fields["Operating Expenses"] = {
                    "field_name": "Operating Expenses",
                    "field_value": agg["expenses"],
                    "unit": "currency",
                    "currency": "INR",
                    "source_document": original_filename,
                    "page_number": 1,
                    "sheet_name": None,
                    "confidence": "High"
                }
            
            # Re-calculate Net Profit
            net_profit_val = (extracted_fields["Revenue"]["field_value"] if "Revenue" in extracted_fields else 0.0) - \
                             abs(extracted_fields["Operating Expenses"]["field_value"] if "Operating Expenses" in extracted_fields else 0.0)
            if extracted_fields.get("Net Profit") is None or extracted_fields["Net Profit"]["field_value"] == 0:
                extracted_fields["Net Profit"] = {
                    "field_name": "Net Profit",
                    "field_value": net_profit_val,
                    "unit": "currency",
                    "currency": "INR",
                    "source_document": original_filename,
                    "page_number": 1,
                    "sheet_name": None,
                    "confidence": "High"
                }
                
        # If we have Revenue and Expenses, but no Net Profit, calculate it
        if "Revenue" in extracted_fields and "Operating Expenses" in extracted_fields and "Net Profit" not in extracted_fields:
            net_profit_val = extracted_fields["Revenue"]["field_value"] - abs(extracted_fields["Operating Expenses"]["field_value"])
            extracted_fields["Net Profit"] = {
                "field_name": "Net Profit",
                "field_value": net_profit_val,
                "unit": "currency",
                "currency": "INR",
                "source_document": original_filename,
                "page_number": 1,
                "sheet_name": None,
                "confidence": "High"
            }

        # Compile final financial records listing (pad missing ones with null)
        all_extracted = []
        for field_name in FINANCIAL_PATTERNS.keys():
            if field_name in extracted_fields:
                all_extracted.append(extracted_fields[field_name])
            else:
                all_extracted.append({
                    "field_name": field_name,
                    "field_value": None,
                    "unit": None,
                    "currency": "INR",
                    "source_document": original_filename,
                    "page_number": None,
                    "sheet_name": None,
                    "confidence": "Low"
                })

        parsed_data["financial_values"] = all_extracted
        return parsed_data
