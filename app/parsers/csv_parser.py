import os
import logging
import pandas as pd
from fastapi import HTTPException
from app.parsers.base_parser import BaseParser

logger = logging.getLogger("finance_agent")

class CSVParser(BaseParser):
    def parse(self, filepath: str, document_id: int, original_filename: str) -> dict:
        """
        Parses a CSV sheet, extracting rows and columns, format headers, and tabular representations.
        """
        logger.info(f"CSV Parser: started processing '{filepath}'")
        try:
            # Load with pandas to check correct encoding/structure
            df = pd.read_csv(filepath)
        except pd.errors.EmptyDataError:
            logger.error("CSV Parser: Empty CSV file.")
            raise HTTPException(
                status_code=400,
                detail="Empty CSV documents cannot be parsed."
            )
        except Exception as e:
            logger.error(f"CSV Parser failed: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Unable to parse CSV document: {e}"
            )

        headers = df.columns.tolist()
        rows = df.values.tolist()
        
        # Build standard 2D table grid representation: header + rows
        table = [headers] + [[str(val) if pd.notna(val) else "" for val in row] for row in rows]
        
        # Convert entire data frame to standard text string representation
        text = df.to_string(index=False)
        
        logger.info(f"CSV Parser: processed {len(rows)} rows.")
        return {
            "document_id": document_id,
            "document_name": original_filename,
            "document_type": "CSV",
            "pages": [
                {
                    "page_number": 1,
                    "sheet_name": None,
                    "text": text,
                    "tables": [table]
                }
            ],
            "metadata": {
                "file_size": os.path.getsize(filepath),
                "extension": ".csv"
            }
        }
