"""PDF processing utilities using PyMuPDF."""
import fitz  # PyMuPDF
import hashlib
import re
from typing import Optional, List, Tuple
from io import BytesIO

from app.models.schemas import Paper, NodeType


class PDFProcessor:
    """Process PDF files to extract text and images."""
    
    @staticmethod
    def extract_text(pdf_bytes: bytes) -> str:
        """Extract all text from a PDF."""
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        text_parts = []
        for page in doc:
            text_parts.append(page.get_text())
        doc.close()
        return "\n".join(text_parts)
    
    @staticmethod
    def extract_images(pdf_bytes: bytes) -> List[Tuple[int, bytes]]:
        """
        Extract images from PDF.
        Returns list of (page_number, image_bytes) tuples.
        """
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        images = []
        
        for page_num, page in enumerate(doc):
            image_list = page.get_images()
            for img_index, img in enumerate(image_list):
                xref = img[0]
                try:
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    images.append((page_num, image_bytes))
                except Exception:
                    continue
        
        doc.close()
        return images
    
    @staticmethod
    def extract_title(text: str) -> str:
        """Attempt to extract paper title from text."""
        lines = text.strip().split("\n")
        # Usually title is in first few non-empty lines
        for line in lines[:10]:
            line = line.strip()
            # Skip very short lines or lines that look like metadata
            if len(line) > 20 and not line.lower().startswith(("abstract", "introduction", "arxiv")):
                # Clean up common artifacts
                line = re.sub(r'\d{4}\.\d{5}', '', line)  # Remove arxiv IDs
                line = re.sub(r'v\d+', '', line)  # Remove version numbers
                return line.strip()
        return "Unknown Title"
    
    @staticmethod
    def extract_year(text: str) -> int:
        """Attempt to extract publication year from text."""
        # Look for year patterns (2015-2026)
        year_pattern = r'\b(201[5-9]|202[0-6])\b'
        matches = re.findall(year_pattern, text[:5000])  # Search in first part
        if matches:
            # Return most common year or first found
            return int(max(set(matches), key=matches.count))
        return 2024  # Default
    
    @staticmethod
    def extract_abstract(text: str) -> Optional[str]:
        """Extract abstract from paper text."""
        # Common patterns for abstract section
        patterns = [
            r'Abstract[:\s]*\n?(.*?)(?=\n\s*(Introduction|1\.|Keywords|I\.))',
            r'ABSTRACT[:\s]*\n?(.*?)(?=\n\s*(INTRODUCTION|1\.|KEYWORDS|I\.))',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
            if match:
                abstract = match.group(1).strip()
                # Clean up and limit length
                abstract = re.sub(r'\s+', ' ', abstract)
                return abstract[:2000]
        
        # Fallback: return first 500 chars after "Abstract"
        idx = text.lower().find("abstract")
        if idx != -1:
            return text[idx:idx+2000].strip()
        
        return None
    
    @staticmethod
    def extract_references(text: str) -> List[str]:
        """
        Extract paper titles from the References/Bibliography section.
        Returns list of cited paper titles.
        """
        # Find start of references section
        ref_patterns = [
            r'\n\s*(References|REFERENCES|Bibliography|BIBLIOGRAPHY)\s*\n',
            r'\n\s*R\s*E\s*F\s*E\s*R\s*E\s*N\s*C\s*E\s*S\s*\n',  # Spaced
        ]
        
        ref_start = None
        for pattern in ref_patterns:
            match = re.search(pattern, text)
            if match:
                ref_start = match.end()
                break
        
        if ref_start is None:
            return []
        
        # Get references section (limit to avoid processing too much)
        ref_text = text[ref_start:ref_start + 15000]
        
        titles = []
        
        # Pattern 1: Titles in quotes - "Paper Title"
        quoted_titles = re.findall(r'"([^"]{15,200})"', ref_text)
        titles.extend(quoted_titles)
        
        # Pattern 2: Titles after year - (2020). Paper Title.
        year_pattern = r'\(\d{4}\)\.\s*([A-Z][^.]{15,150})\.'
        year_titles = re.findall(year_pattern, ref_text)
        titles.extend(year_titles)
        
        # Pattern 3: Italic-style titles (often after authors) - Author et al. Paper Title. Conference
        # Look for capitalized phrases after author patterns
        author_pattern = r'(?:et al\.|[A-Z][a-z]+,\s*[A-Z]\.)\s*([A-Z][^.]{20,150})\.'
        author_titles = re.findall(author_pattern, ref_text)
        titles.extend(author_titles)
        
        # Clean and deduplicate
        cleaned_titles = []
        seen = set()
        for title in titles:
            # Clean common artifacts
            title = re.sub(r'\s+', ' ', title.strip())
            title = re.sub(r'^[\[\]\d\.\,\s]+', '', title)  # Remove leading numbers/brackets
            
            # Skip if too short, already seen, or looks like metadata
            if len(title) < 15:
                continue
            if title.lower() in seen:
                continue
            if any(skip in title.lower() for skip in ['http', 'arxiv', 'doi.org', 'isbn']):
                continue
                
            seen.add(title.lower())
            cleaned_titles.append(title)
        
        return cleaned_titles[:30]  # Limit to top 30
    
    @staticmethod
    def generate_paper_id(title: str) -> str:
        """Generate a unique ID for a paper based on title."""
        normalized = title.lower().strip()
        return hashlib.md5(normalized.encode()).hexdigest()[:12]
    
    def process_pdf(self, pdf_bytes: bytes, node_type: NodeType = NodeType.USER) -> Paper:
        """
        Process a PDF and return a Paper object with extracted metadata.
        Note: DNA extraction is done separately via Gemini.
        """
        text = self.extract_text(pdf_bytes)
        title = self.extract_title(text)
        year = self.extract_year(text)
        abstract = self.extract_abstract(text)
        paper_id = self.generate_paper_id(title)
        
        return Paper(
            id=paper_id,
            title=title,
            year=year,
            abstract=abstract,
            node_type=node_type,
        )


# Singleton instance
_pdf_processor: Optional[PDFProcessor] = None


def get_pdf_processor() -> PDFProcessor:
    """Get or create the PDF processor singleton."""
    global _pdf_processor
    if _pdf_processor is None:
        _pdf_processor = PDFProcessor()
    return _pdf_processor
