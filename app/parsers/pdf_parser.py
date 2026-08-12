import os
import logging
import pdfplumber
from fastapi import HTTPException
from app.parsers.base_parser import BaseParser

logger = logging.getLogger("finance_agent")

class PDFParser(BaseParser):
    def parse(self, filepath: str, document_id: int, original_filename: str) -> dict:
        """
        Parses a PDF document page-by-page, extracting both plain text and grid tables.
        """
        logger.info(f"PDF Parser: started processing '{filepath}'")
        pages_data = []
        
        try:
            with pdfplumber.open(filepath) as pdf:
                total_pages = len(pdf.pages)
                logger.info(f"PDF Parser: found {total_pages} pages")
                
                for idx, page in enumerate(pdf.pages):
                    text = page.extract_text() or ""
                    tables = page.extract_tables() or []
                    
                    pages_data.append({
                        "page_number": idx + 1,
                        "sheet_name": None,
                        "text": text,
                        "tables": tables
                    })
                    logger.info(f"PDF Parser: processed page {idx + 1}/{total_pages}")
                    
        except pdfplumber.pdfparser.PDFPasswordIncorrect:
            logger.error("PDF Parser failed: Document password protected.")
            raise HTTPException(
                status_code=400,
                detail="Password-protected PDF files cannot be parsed."
            )
        except Exception as e:
            logger.error(f"PDF Parser failed: Corrupted or invalid format. {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Unable to parse corrupted or invalid PDF file: {e}"
            )

        logger.info(f"PDF Parser: complete. Extracted {len(pages_data)} pages.")
        return {
            "document_id": document_id,
            "document_name": original_filename,
            "document_type": "PDF",
            "pages": pages_data,
            "metadata": {
                "file_size": os.path.getsize(filepath),
                "extension": ".pdf"
            }
        }
