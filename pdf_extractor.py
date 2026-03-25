"""Core PDF text extraction functionality."""

import pdfplumber
import re
from typing import List, Dict, Optional


class PDFExtractor:
    """Extract text and structured data from contract PDFs."""
    
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.text = ""
        self.pages = []
        self.metadata = {}
    
    def extract_text(self) -> str:
        """Extract all text from PDF."""
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                self.metadata = pdf.metadata
                for page in pdf.pages:
                    self.pages.append(page.extract_text())
                    self.text += page.extract_text() or ""
            return self.text
        except Exception as e:
            print(f"Error extracting text from {self.pdf_path}: {e}")
            return ""
    
    def extract_tables(self) -> List[List[Dict]]:
        """Extract tables from PDF."""
        tables = []
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for page in pdf.pages:
                    page_tables = page.extract_tables()
                    if page_tables:
                        for table in page_tables:
                            tables.append(table)
        except Exception as e:
            print(f"Error extracting tables from {self.pdf_path}: {e}")
        return tables
    
    def get_pdf_metadata(self) -> Dict:
        """Get PDF metadata like title, author, creation date."""
        return self.metadata or {}
    
    def search_text(self, pattern: str, case_insensitive: bool = True) -> List[str]:
        """Search for text matching a regex pattern."""
        flags = re.IGNORECASE if case_insensitive else 0
        try:
            matches = re.findall(pattern, self.text, flags)
            return matches
        except Exception as e:
            print(f"Error searching text: {e}")
            return []
    
    def find_section(self, section_keywords: List[str], max_chars: int = 500) -> Optional[str]:
        """Find and extract text from a section based on keywords."""
        text_lower = self.text.lower()
        
        for keyword in section_keywords:
            pos = text_lower.find(keyword.lower())
            if pos != -1:
                # Extract context around the keyword
                start = max(0, pos - 50)
                end = min(len(self.text), pos + max_chars)
                return self.text[start:end]
        
        return None
    
    def extract_dates(self) -> List[str]:
        """Extract potential dates from document."""
        date_patterns = [
            r'\d{1,2}/\d{1,2}/\d{4}',    # MM/DD/YYYY
            r'\d{1,2}-\d{1,2}-\d{4}',    # MM-DD-YYYY
            r'\d{4}-\d{1,2}-\d{1,2}',    # YYYY-MM-DD
            r'(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}',
        ]
        
        dates = []
        for pattern in date_patterns:
            dates.extend(self.search_text(pattern))
        
        return list(set(dates))  # Remove duplicates
