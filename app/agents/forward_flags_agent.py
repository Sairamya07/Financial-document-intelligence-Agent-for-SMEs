import logging
from typing import Dict, Any, List
import openai
from app.agents.base_agent import BaseAgent

logger = logging.getLogger("finance_agent")

class ForwardFlagsAgent(BaseAgent):
    def analyze(self, document_id: int, original_filename: str, financial_values: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Scans financial metrics for critical risk flags and provides evidence traceability.
        """
        logger.info(f"ForwardFlagsAgent: starting risk scan for Document ID: {document_id}")
        
        # Helper to find original values with metadata trace (source document, page_number)
        def get_source_trace(name: str):
            for item in financial_values:
                if item["field_name"] == name and item["field_value"] is not None:
                    return {
                        "document": item["source_document"],
                        "page": item["page_number"] or 1,
                        "value": f"{name}: {item['field_value']}"
                    }
            return None

        vals = {item["field_name"]: item["field_value"] for item in financial_values if item["field_value"] is not None}
        
        revenue = vals.get("Revenue") or vals.get("Sales")
        opex = vals.get("Operating Expenses")
        cash = vals.get("Cash") or vals.get("Bank Balance")
        curr_assets = vals.get("Current Assets")
        curr_liabilities = vals.get("Current Liabilities")
        total_assets = vals.get("Assets")
        total_liabilities = vals.get("Liabilities")
        receivables = vals.get("Accounts Receivable")
        payables = vals.get("Accounts Payable")
        
        flags = []
        
        # Rule 1: High Opex relative to revenues
        if opex and revenue and opex > (revenue * 0.7):
            trace = get_source_trace("Operating Expenses")
            flags.append({
                "flag": "High Operational Costs",
                "description": f"Operating expenses make up {((opex/revenue)*100):.1f}% of total revenues, which may compress margins.",
                "evidence": {
                    "document": trace["document"] if trace else original_filename,
                    "page": trace["page"] if trace else 1,
                    "value": f"Operating Expenses: {opex}",
                    "reason": f"OpEx ({opex}) represents a highly substantial portion of revenue ({revenue})."
                }
            })
            
        # Rule 2: Low Cash Position
        if cash and opex and cash < opex:
            trace = get_source_trace("Cash") or get_source_trace("Bank Balance")
            flags.append({
                "flag": "Low Expenses Cash Runway",
                "description": "Cash position is currently lower than total operating expenses, representing a short capital runway.",
                "evidence": {
                    "document": trace["document"] if trace else original_filename,
                    "page": trace["page"] if trace else 1,
                    "value": f"Cash/Bank: {cash}",
                    "reason": f"Available liquid capital cash of {cash} covers less than full operating opex ({opex})."
                }
            })
            
        # Rule 3: Low Liquidity Ratio
        if curr_assets is not None and curr_liabilities and curr_assets < curr_liabilities:
            trace = get_source_trace("Current Assets")
            flags.append({
                "flag": "Working Capital Deficit",
                "description": "Current Liabilities exceed Current Assets. This creates liquidity bottlenecks.",
                "evidence": {
                    "document": trace["document"] if trace else original_filename,
                    "page": trace["page"] if trace else 1,
                    "value": f"Current Assets: {curr_assets}",
                    "reason": f"Current assets ({curr_assets}) are insufficient to cover short-term liabilities ({curr_liabilities})."
                }
            })
            
        # Rule 4: Liabilities outscaling total assets
        if total_liabilities and total_assets and total_liabilities > total_assets:
            trace = get_source_trace("Liabilities")
            flags.append({
                "flag": "Negative Insolvency Leverage",
                "description": "Total liabilities exceed assets, generating high debt vulnerability ratios.",
                "evidence": {
                    "document": trace["document"] if trace else original_filename,
                    "page": trace["page"] if trace else 1,
                    "value": f"Liabilities: {total_liabilities}",
                    "reason": f"Total debt obligations ({total_liabilities}) outscale total asset base ({total_assets})."
                }
            })
            
        # Rule 5: High Accounts Receivable relative to Revenue
        if receivables and revenue and receivables > (revenue * 0.4):
            trace = get_source_trace("Accounts Receivable")
            flags.append({
                "flag": "Slow Customer Collections Cash Trap",
                "description": f"Outstanding customer receivables account for {((receivables/revenue)*100):.1f}% of revenues. This indicates cash locked in invoices.",
                "evidence": {
                    "document": trace["document"] if trace else original_filename,
                    "page": trace["page"] if trace else 1,
                    "value": f"Receivables: {receivables}",
                    "reason": f"Accounts receivable ({receivables}) represent a high portion of sales revenue ({revenue}), threatening working capital cash flows."
                }
            })

        logger.info(f"ForwardFlagsAgent: Complete. Found {len(flags)} risk flags.")
        return {
            "flags": flags
        }
