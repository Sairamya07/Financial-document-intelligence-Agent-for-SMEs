import unittest
import tempfile
import os
from app.parsers.csv_parser import CSVParser
from app.parsers.excel_parser import ExcelParser

class TestParsers(unittest.TestCase):
    def test_csv_parser_valid(self):
        csv_data = "Transaction Date,Description,Amount\n2026-01-01,Revenue Sale,120000\n2026-01-02,Expenses Vendor,-95000\n"
        with tempfile.NamedTemporaryFile(suffix=".csv", mode="w", delete=False) as f:
            f.write(csv_data)
            temp_path = f.name

        try:
            parser = CSVParser()
            data = parser.parse(temp_path, 1, "test.csv")
            self.assertEqual(data["document_type"], "CSV")
            self.assertEqual(len(data["pages"]), 1)
            self.assertIn("Revenue Sale", data["pages"][0]["text"])
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
    def test_image_parser_valid(self):
        from PIL import Image
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            temp_path = f.name
        try:
            img = Image.new('RGB', (100, 100), color='red')
            img.save(temp_path, "PNG")
            
            from app.parsers.image_parser import ImageParser
            parser = ImageParser()
            data = parser.parse(temp_path, 1, "test.png")
            self.assertEqual(data["document_type"], "Image")
            self.assertEqual(len(data["pages"]), 1)
            self.assertIn("Resolution: 100x100px", data["pages"][0]["text"])
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

if __name__ == '__main__':
    unittest.main()
