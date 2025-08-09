from typing import Dict, List
from langchain.text_splitter import RecursiveCharacterTextSplitter

class DocumentProcessor:
    """Process extracted content into semantic chunks"""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ".", "!", "?", ",", " ", ""]
        )
    
    def process_document(self, extracted_content: Dict) -> List[Dict]:
        """Process extracted content into chunks"""
        chunks = []
        
        # Process text pages
        for page_data in extracted_content.get("text_pages", []):
            text_chunks = self._process_text_page(page_data)
            chunks.extend(text_chunks)
        
        # Process tables
        for table_data in extracted_content.get("tables", []):
            table_chunk = self._process_table(table_data)
            if table_chunk:
                chunks.append(table_chunk)
        
        # Process images
        for image_data in extracted_content.get("images", []):
            image_chunk = self._process_image(image_data)
            if image_chunk:
                chunks.append(image_chunk)
        
        return chunks
    
    def _process_text_page(self, page_data: Dict) -> List[Dict]:
        """Split page text into semantic chunks"""
        full_text = page_data.get("full_text", "")
        if not full_text.strip():
            return []
        
        text_chunks = self.text_splitter.split_text(full_text)
        
        chunks = []
        for i, chunk_text in enumerate(text_chunks):
            chunks.append({
                "content": chunk_text,
                "page": page_data["page"],
                "source_type": "text",
                "chunk_index": i,
                "bbox": []
            })
        
        return chunks
    
    def _process_table(self, table_data: Dict) -> Dict:
        """Convert table to text chunk"""
        try:
            table_text = f"Table on page {table_data['page']}:\n"
            for row in table_data["data"]:
                row_text = " | ".join([str(v) for v in row.values() if v])
                table_text += row_text + "\n"
            
            return {
                "content": table_text,
                "page": table_data["page"],
                "source_type": "table",
                "bbox": table_data.get("bbox", [])
            }
        except:
            return None
    
    def _process_image(self, image_data: Dict) -> Dict:
        """Convert image OCR to text chunk"""
        return {
            "content": f"Image content: {image_data['ocr_text']}",
            "page": image_data["page"],
            "source_type": "image",
            "bbox": []
        }