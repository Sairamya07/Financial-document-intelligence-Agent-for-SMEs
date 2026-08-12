import logging
from typing import Dict, Any, List
import openai
from app.agents.base_agent import BaseAgent

logger = logging.getLogger("finance_agent")

class GapDetectionAgent(BaseAgent):
    def analyze(self, document_id: int, original_filename: str, financial_values: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Identifies missing financial components and explains blocked business decisions.
        """
        logger.info(f"GapDetectionAgent: starting analysis for Document ID: {document_id}")
        
        # 1. Map available metrics
        vals = {item["field_name"]: item["field_value"] for item in financial_values if item["field_value"] is not None}
        
        # Check standard statement markers
        has_pl = any(k in vals for k in ["Revenue", "Sales", "Cost of Goods Sold", "Gross Profit", "Net Profit"])
        has_bs = any(k in vals for k in ["Assets", "Liabilities", "Equity", "Current Assets", "Current Liabilities"])
        has_cf = any(k in vals for k in ["Cash", "Depreciation", "Interest Expense"]) # Cash Flow proxies
        has_receivables = "Accounts Receivable" in vals
        has_payables = "Accounts Payable" in vals
        
        # 2. Check document type extensions
        doc_ext = original_filename.lower()
        is_transaction_csv = ".csv" in doc_ext
        
        gaps = []
        
        # Rule checking
        if not has_pl:
            gaps.append({
                "item": "Profit & Loss (P&L) Statement",
                "importance": "Tracks the revenues, costs, and expenses incurred during a specific period.",
                "blocked_decision": "The system cannot estimate net profit margin trends, cost ratios, or determine operational break-even limits."
            })
            
        if not has_bs:
            gaps.append({
                "item": "Balance Sheet Statement",
                "importance": "Synthesizes company assets, liabilities, and equity structure.",
                "blocked_decision": "Crucial solvency evaluations, debt leverage levels, and quick liquidity assets scaling calculations cannot be executed."
            })
            
        if not has_cf:
            gaps.append({
                "item": "Cash Flow Statement",
                "importance": "Monitors the actual cash movements from operating, investing, and financing channels.",
                "blocked_decision": "The system cannot calculate physical cash burn rates or estimate the runway period accurately."
            })
            
        if not has_receivables:
            gaps.append({
                "item": "Accounts Receivable Statement",
                "importance": "Details outstanding invoices due from clients/customers.",
                "blocked_decision": "Unable to calculate Days Sales Outstanding (DSO) or predict collections velocity."
            })
            
        if not has_payables:
            gaps.append({
                "item": "Accounts Payable Statement",
                "importance": "Details outstanding balances owed to suppliers and vendors.",
                "blocked_decision": "Unable to evaluate suppliers reliance, payment terms optimization, or schedule account liquidity requirements."
            })
            
        if not is_transaction_csv:
            gaps.append({
                "item": "Transaction History / Invoice Logs",
                "importance": "Supplies detailed ledger items mapping client cash flows.",
                "blocked_decision": "Cannot perform deep audit matching or audit compliance reconciliation."
            })

        response_gaps = []
        if self.api_key:
            try:
                client = openai.OpenAI(api_key=self.api_key)
                prompt = f"""
                You are a Gap Detection Agent inside a Financial Document Intelligence Agent.
                Review the following detected gaps: {gaps} representing missing information from '{original_filename}':
                Create a structured list explaining what is missing, why it matters, and which business decisions are blocked.
                CRITICAL:
                - Do NOT estimate or invent missing values.
                - Focus ONLY on explaining what is missing and why it blocks decisions.
                - Keep descriptions highly professional.
                """
                completion = client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=600,
                    temperature=0.2
                )
                # Parse to print or merge
                response_gaps = gaps # Keep local struct for safety inside frontend, merge LLM description if needed
                logger.info("GapDetectionAgent: LLM analysis succeeded.")
            except Exception as e:
                logger.error(f"GapDetectionAgent: LLM request failed. Error: {e}")
                
        logger.info(f"GapDetectionAgent: Complete. Detected {len(gaps)} gaps.")
        return {
            "gaps": gaps
        }
