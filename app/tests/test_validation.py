import unittest
from app.services.document_validator import DocumentValidator

class TestDocumentValidation(unittest.TestCase):
    def test_validation_financial_document(self):
        financial_text = """
        ABC Corporation
        Profit and Loss Statement
        For the Year Ended December 31, 2025
        
        Revenue: $1,250,000
        Operating Expenses: $850,000
        Net Income / Net Profit: $400,000
        
        Cash Flow from operations has increased due to higher sales volume.
        Balance sheet assets total $2,000,000 with liabilities of $500,000.
        """
        result = DocumentValidator.validate_document(financial_text)
        self.assertTrue(result["is_financial"])
        self.assertIn(result["document_type"], ["Profit & Loss Statement", "Financial Log / Spreadsheet", "Balance Sheet"])

    def test_validation_non_financial_resume(self):
        resume_text = """
        John Doe Resume
        Senior Software Engineer
        Contact: john.doe@email.com
        
        PROFESSIONAL SUMMARY
        Experienced full stack software engineer with 5 years of building React and Python apps.
        
        EXPERIENCE
        TechCorp Inc. - Senior Engineer
        - Architected microservices and database schemas
        - Built front-end components
        
        EDUCATION
        B.S. in Computer Science, University of Technology
        """
        result = DocumentValidator.validate_document(resume_text)
        self.assertFalse(result["is_financial"])
        self.assertEqual(result["document_type"], "Resume / CV")

    def test_validation_empty_or_random(self):
        result_empty = DocumentValidator.validate_document("")
        self.assertFalse(result_empty["is_financial"])
        self.assertEqual(result_empty["document_type"], "Empty Document")
        
        result_random = DocumentValidator.validate_document("Hello world, this is a random shopping list. Apples, oranges, bananas, bread.")
        self.assertFalse(result_random["is_financial"])
        self.assertEqual(result_random["document_type"], "Unsupported Document")

if __name__ == '__main__':
    unittest.main()
