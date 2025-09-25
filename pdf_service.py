import os
import pdfplumber
from PyPDF2 import PdfReader
from pdf2image import convert_from_path
import pytesseract
from PIL import Image
import logging
import re

logger = logging.getLogger(__name__)

class PDFService:
    def __init__(self):
        self.supported_extensions = ['.pdf']

    def extract_text(self, pdf_path):
        """
        Extract text from PDF using multiple methods

        Args:
            pdf_path (str): Path to PDF file

        Returns:
            dict: Contains text, metadata, and success status
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        text = ""
        metadata = {}
        success = False

        try:
            # Method 1: Try pdfplumber (best for text extraction)
            with pdfplumber.open(pdf_path) as pdf:
                metadata = {
                    'pages': len(pdf.pages),
                    'title': '',
                    'author': '',
                    'creator': '',
                    'producer': ''
                }

                # Extract metadata if available
                if pdf.metadata:
                    metadata.update({
                        'title': pdf.metadata.get('Title', ''),
                        'author': pdf.metadata.get('Author', ''),
                        'creator': pdf.metadata.get('Creator', ''),
                        'producer': pdf.metadata.get('Producer', '')
                    })

                # Extract text from all pages
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + '\n'

            if text.strip():
                success = True

        except Exception as e:
            logger.warning(f"pdfplumber extraction failed: {str(e)}")

        if not success:
            try:
                # Method 2: Try PyPDF2 as fallback
                reader = PdfReader(pdf_path)
                metadata['pages'] = len(reader.pages)

                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + '\n'

                if text.strip():
                    success = True

            except Exception as e:
                logger.warning(f"PyPDF2 extraction failed: {str(e)}")

        if not success:
            try:
                # Method 3: OCR as last resort
                text = self._extract_with_ocr(pdf_path)
                if text.strip():
                    success = True

            except Exception as e:
                logger.error(f"OCR extraction failed: {str(e)}")

        # Clean and format text
        text = self._clean_text(text)

        return {
            'text': text,
            'metadata': metadata,
            'success': success,
            'word_count': len(text.split())
        }

    def _extract_with_ocr(self, pdf_path):
        """
        Extract text using OCR as fallback method

        Args:
            pdf_path (str): Path to PDF file

        Returns:
            str: Extracted text
        """
        text = ""
        try:
            # Convert PDF pages to images (limit to first 20 pages for performance)
            images = convert_from_path(pdf_path, first_page=1, last_page=min(20, 20))

            for i, image in enumerate(images):
                # Convert PIL image to format pytesseract can handle
                if isinstance(image, Image.Image):
                    # Resize image for better OCR accuracy
                    width, height = image.size
                    if width > 2000 or height > 2000:
                        image = image.resize((width // 2, height // 2))

                    page_text = pytesseract.image_to_string(image, config='--psm 6')
                    if page_text.strip():
                        text += f"--- Page {i+1} ---\n{page_text}\n"

        except Exception as e:
            logger.error(f"OCR extraction error: {str(e)}")

        return text

    def _clean_text(self, text):
        """
        Clean and format extracted text

        Args:
            text (str): Raw extracted text

        Returns:
            str: Cleaned text
        """
        if not text:
            return ""

        # Remove excessive whitespace
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)  # Multiple newlines to double
        text = re.sub(r' {2,}', ' ', text)  # Multiple spaces to single

        # Fix common OCR issues
        text = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', text)  # Fix hyphenated words split across lines
        text = re.sub(r'(\w)\s*\n\s*([,.!?;:])', r'\1\2', text)  # Fix punctuation separated by line breaks

        # Remove page numbers and headers/footers (basic pattern)
        text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)  # Standalone page numbers
        text = re.sub(r'^[A-Z\s]{1,20}$', '', text, flags=re.MULTILINE)  # Short all-caps lines

        return text.strip()

    def split_into_chunks(self, text, max_chars=4000, max_sentences=50):
        """
        Split text into chunks suitable for TTS processing

        Args:
            text (str): Text to split
            max_chars (int): Maximum characters per chunk
            max_sentences (int): Maximum sentences per chunk

        Returns:
            list: List of text chunks with metadata
        """
        if not text:
            return []

        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        current_chunk = ""
        current_sentences = 0

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            # Check if adding this sentence would exceed limits
            if (len(current_chunk) + len(sentence) > max_chars or
                current_sentences >= max_sentences):

                if current_chunk:
                    chunks.append({
                        'text': current_chunk.strip(),
                        'word_count': len(current_chunk.split()),
                        'sentence_count': current_sentences
                    })

                current_chunk = sentence
                current_sentences = 1
            else:
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
                current_sentences += 1

        # Add the last chunk
        if current_chunk:
            chunks.append({
                'text': current_chunk.strip(),
                'word_count': len(current_chunk.split()),
                'sentence_count': current_sentences
            })

        return chunks

    def get_file_info(self, pdf_path):
        """
        Get basic file information

        Args:
            pdf_path (str): Path to PDF file

        Returns:
            dict: File information
        """
        stat = os.stat(pdf_path)
        return {
            'size': stat.st_size,
            'modified': stat.st_mtime,
            'name': os.path.basename(pdf_path)
        }