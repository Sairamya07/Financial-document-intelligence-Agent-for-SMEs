import os
import logging
from PIL import Image
from fastapi import HTTPException
from app.parsers.base_parser import BaseParser

logger = logging.getLogger("finance_agent")

class ImageParser(BaseParser):
    def parse(self, filepath: str, document_id: int, original_filename: str) -> dict:
        """
        Validates the uploaded image file (PNG, JPEG) and extracts basic properties.
        """
        logger.info(f"Image Parser: started processing '{filepath}'")
        
        try:
            with Image.open(filepath) as img:
                img_format = img.format
                img_size = img.size
                
            logger.info(f"Image Parser: successfully validated '{original_filename}'. Format: {img_format}, Size: {img_size}")
            
        except Exception as e:
            logger.error(f"Image Parser failed: Invalid or corrupted image. {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Unable to parse corrupted or invalid image file: {e}"
            )

        # Images are represented as a single page with metadata description
        pages_data = [{
            "page_number": 1,
            "sheet_name": None,
            "text": f"Image financial document: '{original_filename}'. Format: {img_format}. Resolution: {img_size[0]}x{img_size[1]}px.",
            "tables": []
        }]

        return {
            "document_id": document_id,
            "document_name": original_filename,
            "document_type": "Image",
            "pages": pages_data,
            "metadata": {
                "file_size": os.path.getsize(filepath),
                "extension": os.path.splitext(filepath)[1].lower(),
                "format": img_format,
                "dimensions": f"{img_size[0]}x{img_size[1]}"
            }
        }
