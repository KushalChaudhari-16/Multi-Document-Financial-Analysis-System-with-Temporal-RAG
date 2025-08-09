import fitz
from PIL import Image
import pytesseract
import io
from typing import Dict, List

class PDFExtractor:
    """Simplified PDF extraction focusing on essential content"""
    
    def extract_content(self, pdf_path: str) -> Dict:
        """Extract text, tables, and images from PDF"""
        doc = fitz.open(pdf_path)
        content = {
            "text_pages": [],
            "tables": [],
            "images": []
        }
        
        for page_num, page in enumerate(doc, 1):
            # Extract text with positions
            text_dict = page.get_text("dict")
            page_text = self._extract_page_text(text_dict, page_num)
            content["text_pages"].append(page_text)
            
            # Extract tables
            try:
                tables = page.find_tables()
                for i, table in enumerate(tables):
                    df = table.to_pandas()
                    content["tables"].append({
                        "page": page_num,
                        "index": i,
                        "data": df.to_dict('records'),
                        "bbox": list(table.bbox)
                    })
            except:
                pass
            
            # Extract images with OCR
            images = page.get_images()
            for i, img in enumerate(images):
                try:
                    image_data = self._extract_image_ocr(doc, img, page_num, i)
                    if image_data:
                        content["images"].append(image_data)
                except:
                    pass
        
        doc.close()
        return content
    
    def _extract_page_text(self, text_dict: Dict, page_num: int) -> Dict:
        """Extract structured text from page"""
        text_elements = []
        
        for block in text_dict.get("blocks", []):
            if block.get('type') == 0:  # Text block
                for line in block.get("lines", []):
                    line_text = " ".join([span["text"] for span in line.get("spans", [])])
                    if line_text.strip():
                        text_elements.append({
                            "text": line_text.strip(),
                            "bbox": line.get("bbox", []),
                            "page": page_num
                        })
        
        return {
            "page": page_num,
            "elements": text_elements,
            "full_text": " ".join([elem["text"] for elem in text_elements])
        }
    
    def _extract_image_ocr(self, doc, img, page_num: int, img_index: int) -> Dict:
        """Extract text from image using OCR"""
        try:
            xref = img[0]
            base_image = doc.extract_image(xref)
            image = Image.open(io.BytesIO(base_image["image"]))
            ocr_text = pytesseract.image_to_string(image).strip()
            
            if ocr_text:
                return {
                    "page": page_num,
                    "index": img_index,
                    "ocr_text": ocr_text,
                    "type": "image"
                }
        except:
            pass
        return None
