import os
import logging
import pandas as pd
from fastapi import HTTPException
from app.parsers.base_parser import BaseParser

logger = logging.getLogger("finance_agent")

class ExcelParser(BaseParser):
    def parse(self, filepath: str, document_id: int, original_filename: str) -> dict:
        """
        Parses an Excel document, iterating through worksheets, extracting cell tables,
        and preserving sheet names.
        """
        logger.info(f"Excel Parser: started processing '{filepath}'")
        pages_data = []
        _, ext = os.path.splitext(filepath)
        ext = ext.lower()
        
        try:
            # Open the workbook via pandas ExcelFile
            xls = pd.ExcelFile(filepath)
            sheet_names = xls.sheet_names
            logger.info(f"Excel Parser: found sheets: {sheet_names}")
            
            for idx, sheet_name in enumerate(sheet_names):
                df = pd.read_excel(xls, sheet_name=sheet_name)
                
                headers = df.columns.tolist()
                rows = df.values.tolist()
                
                # Build standard 2D table grid representation: header + rows
                table = [headers] + [[str(val) if pd.notna(val) else "" for val in row] for row in rows]
                
                # Convert this worksheet to a text string representation
                text = df.to_string(index=False)
                
                pages_data.append({
                    "page_number": idx + 1,
                    "sheet_name": sheet_name,
                    "text": text,
                    "tables": [table]
                })
                logger.info(f"Excel Parser: processed worksheet '{sheet_name}' ({idx + 1}/{len(sheet_names)})")
                
        except Exception as e:
            logger.error(f"Excel Parser failed: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Unable to parse Excel document: {e}"
            )

        logger.info(f"Excel Parser: complete. Extracted {len(pages_data)} worksheets.")
        return {
            "document_id": document_id,
            "document_name": original_filename,
            "document_type": ext.upper()[1:],
            "pages": pages_data,
            "metadata": {
                "file_size": os.path.getsize(filepath),
                "extension": ext
            }
        }
