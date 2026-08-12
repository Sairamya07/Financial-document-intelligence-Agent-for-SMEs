import logging
from typing import Dict, Any, List
import openai
from app.agents.base_agent import BaseAgent

logger = logging.getLogger("finance_agent")

class CurrentStateAgent(BaseAgent):
    def analyze(self, document_id: int, original_filename: str, financial_values: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Understands the company's current financial health.
        """
        logger.info(f"CurrentStateAgent: starting analysis for Document ID: {document_id}")
        
        # 1. Parse structured values into helper dict for easy querying
        vals = {item["field_name"]: item["field_value"] for item in financial_values if item["field_value"] is not None}
        
        # Gather key elements
        revenue = vals.get("Revenue") or vals.get("Sales")
        cogs = vals.get("Cost of Goods Sold")
        net_profit = vals.get("Net Profit")
        opex = vals.get("Operating Expenses")
        gross_profit = vals.get("Gross Profit")
        cash = vals.get("Cash") or vals.get("Bank Balance")
        curr_assets = vals.get("Current Assets")
        curr_liabilities = vals.get("Current Liabilities")
        total_assets = vals.get("Assets")
        total_liabilities = vals.get("Liabilities")
        
        # 2. Derive business ratios where possible
        operating_margin = None
        if revenue and net_profit:
            operating_margin = (net_profit / revenue) * 100
            
        working_capital = None
        if curr_assets is not None and curr_liabilities is not None:
            working_capital = curr_assets - curr_liabilities
            
        liquidity_ratio = None
        if curr_assets is not None and curr_liabilities and curr_liabilities > 0:
            liquidity_ratio = curr_assets / curr_liabilities

        # If LLM API Key is provided, call OpenAI
        response_text = ""
        if self.api_key:
            try:
                client = openai.OpenAI(api_key=self.api_key)
                prompt = f"""
                You are a Current State Analysis Agent inside a Financial Document Intelligence Agent.
                Analyze the following financial metrics extracted from the document '{original_filename}':
                Metrics: {vals}
                
                Compute core margins and ratios (Working Capital, Liquidity Ratios).
                Write a concise, professional, business-friendly summary of the company's financial condition.
                Explain trends in profitability, liquidity, and general stability.
                CRITICAL:
                - Do NOT offer investment advice or recommendations.
                - Rely ONLY on the provided values. Do not hallucinate data.
                - Keep the response brief (2-3 paragraphs).
                """
                completion = client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=600,
                    temperature=0.2
                )
                response_text = completion.choices[0].message.content
                logger.info("CurrentStateAgent: LLM analysis succeeded.")
            except Exception as e:
                logger.error(f"CurrentStateAgent: LLM request failed, running fallback. Error: {e}")
                
        if not response_text:
            # Fallback rule-based description
            summary_parts = []
            if revenue:
                rev_fmt = f"₹{revenue:,.2f}" if revenue > 100 else f"${revenue:,.2f}"
                summary_parts.append(f"The company recorded a top-line Revenue of {rev_fmt} in the period.")
            if net_profit:
                np_fmt = f"₹{net_profit:,.2f}" if net_profit > 100 else f"${net_profit:,.2f}"
                pct = f"{operating_margin:.1f}%" if operating_margin else "healthy"
                summary_parts.append(f"Net Profit was logged at {np_fmt}, demonstrating a net margin of {pct}.")
            if gross_profit:
                gp_fmt = f"₹{gross_profit:,.2f}" if gross_profit > 100 else f"${gross_profit:,.2f}"
                summary_parts.append(f"Gross profit stands at {gp_fmt}.")
            if opex:
                op_fmt = f"₹{opex:,.2f}" if opex > 100 else f"${opex:,.2f}"
                summary_parts.append(f"Operating Expenses (OpEx) were managed at {op_fmt}.")
            if cash:
                cs_fmt = f"₹{cash:,.2f}" if cash > 100 else f"${cash:,.2f}"
                summary_parts.append(f"Cash reserves and liquid bank balances sit at {cs_fmt}, aiding short-term operational solvency.")
            if working_capital is not None:
                wc_fmt = f"₹{working_capital:,.2f}" if working_capital > 100 else f"${working_capital:,.2f}"
                summary_parts.append(f"Working Capital stands at {wc_fmt}.")
            if liquidity_ratio is not None:
                summary_parts.append(f"The current liquidity ratio stands at {liquidity_ratio:.2f}x.")
                
            if not summary_parts:
                response_text = "No clear financial metrics (Revenue, Profit, Cash) were found in the uploaded document text to outline the current state."
            else:
                response_text = " ".join(summary_parts) + " Overall, the company maintains stable operational margins with the active financials available."

        logger.info("CurrentStateAgent: Completed.")
        return {
            "summary": response_text,
            "metrics": {
                "Revenue": revenue,
                "Net Profit": net_profit,
                "Gross Profit": gross_profit,
                "Operating Expenses": opex,
                "Cash Position": cash,
                "Working Capital": working_capital,
                "Liquidity Ratio": liquidity_ratio,
                "Total Assets": total_assets,
                "Total Liabilities": total_liabilities,
                "Current Assets": curr_assets,
                "Current Liabilities": curr_liabilities
            }
        }
