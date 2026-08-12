import unittest
from app.agents.current_state_agent import CurrentStateAgent
from app.agents.gap_detection_agent import GapDetectionAgent
from app.agents.forward_flags_agent import ForwardFlagsAgent

class TestAgents(unittest.TestCase):
    def test_current_state_agent_fallback(self):
        agent = CurrentStateAgent()
        financial_values = [
            {"field_name": "Revenue", "field_value": 150000.0, "source_document": "test.csv", "page_number": 1, "confidence": "High"},
            {"field_name": "Net Profit", "field_value": 50000.0, "source_document": "test.csv", "page_number": 1, "confidence": "High"},
            {"field_name": "Current Assets", "field_value": 200000.0, "source_document": "test.csv", "page_number": 1, "confidence": "High"},
            {"field_name": "Current Liabilities", "field_value": 80000.0, "source_document": "test.csv", "page_number": 1, "confidence": "High"}
        ]
        result = agent.analyze(1, "test.csv", financial_values)
        
        self.assertEqual(result["metrics"]["Revenue"], 150000.0)
        self.assertEqual(result["metrics"]["Net Profit"], 50000.0)
        self.assertEqual(result["metrics"]["Liquidity Ratio"], 2.5)

    def test_gap_detection_agent_detects_gaps(self):
        agent = GapDetectionAgent()
        financial_values = [
            {"field_name": "Accounts Payable", "field_value": 5000.0, "source_document": "test.csv", "page_number": 1, "confidence": "High"}
        ]
        result = agent.analyze(1, "test.csv", financial_values)
        
        gaps = result["gaps"]
        items = [g["item"] for g in gaps]
        self.assertTrue("Balance Sheet Statement" in items)

    def test_forward_flags_agent_risk_warnings(self):
        agent = ForwardFlagsAgent()
        financial_values = [
            {"field_name": "Revenue", "field_value": 10000.0, "source_document": "test.csv", "page_number": 1, "confidence": "High"},
            {"field_name": "Operating Expenses", "field_value": 12000.0, "source_document": "test.csv", "page_number": 1, "confidence": "High"}
        ]
        result = agent.analyze(1, "test.csv", financial_values)
        
        flags = result["flags"]
        self.assertGreater(len(flags), 0)

if __name__ == '__main__':
    unittest.main()
