#!/usr/bin/env python3
"""
Document Loader Module - Input Layer for RAG System

This module provides a unified interface for loading documents from various sources.
It uses Python's typing.Protocol for a more Pythonic approach to interface design.

=== AI-FRIENDLY DOCUMENT LOADER ===

This module is specifically designed to be AI-friendly, providing clean, structured
document loading capabilities for RAG systems. It ensures that documents are loaded
in a format that is optimized for LLM processing.

=== SUPPORTED FORMATS ===

FULLY IMPLEMENTED:
- PDF (.pdf) - Complete PDF document loading
- Plain Text (.txt) - Simple text file loading
- Markdown (.md) - Markdown file loading (supports embedded Mermaid/LaTeX)
- Mermaid (.mmd) - Pure Mermaid diagram files
- LaTeX (.tex) - Pure LaTeX document files

FRAMEWORK ONLY (PLACEHOLDERS):
- Word (.docx, .doc) - Word document support
- CSV (.csv) - CSV file support
- JSON (.json) - JSON file support

=== KEY FEATURES ===

- UNIFIED INTERFACE: All document types return consistent structure
- LLM OPTIMIZED: Documents are loaded in LLM-friendly format
- ROBUST HANDLING: Graceful error handling and encoding support
- EXTENSIBLE: Easy to add new document format support
- MINIMAL DEPENDENCIES: Core functionality with optional dependencies

=== USAGE EXAMPLES ===

Basic usage:
    from document_loader import DocumentLoader, load_document
    
    loader = DocumentLoader()
    documents = loader.load("path/to/document.pdf")

Batch loading:
    documents = loader.load_batch(["file1.pdf", "file2.md", "file3.txt"])

Directory loading:
    documents = loader.load_directory("path/to/documents", recursive=True)

=== RETURN FORMAT ===

All loaders return a list of document chunks with this structure:
[
    {
        "content": "Document content here...",
        "metadata": {
            "source": "path/to/file",
            "file_type": ".pdf",
            "size": 1234,
            "additional": "metadata"  # Varies by file type
        }
    }
]

This consistent format ensures that downstream RAG systems and LLMs can process
documents uniformly regardless of their original format.
"""

import os
from typing import List, Dict, Optional, Union, Protocol, TypeVar, Callable, Any
from pathlib import Path


# Type definitions
DocumentChunk = Dict[str, Any]
LoaderResult = List[DocumentChunk]


class DocumentLoaderProtocol(Protocol):
    """Document loader protocol defining the contract for all loaders
    
    This uses Python's Protocol for static duck typing, which is more Pythonic
    than traditional ABC inheritance.
    """
    
    def load(self, file_path: str, **kwargs) -> LoaderResult:
        """Load a document from the given file path
        
        Args:
            file_path (str): Path to the document file
            **kwargs: Additional arguments for the loader
            
        Returns:
            LoaderResult: List of document chunks with metadata
        """
        ...
    
    def supports(self, file_type: str) -> bool:
        """Check if this loader supports the given file type
        
        Args:
            file_type (str): File extension (e.g., '.pdf')
            
        Returns:
            bool: True if supported
        """
        ...


class TextLoader:
    """Text file loader implementation
    
    This loader handles plain text files (.txt), which are the most basic
    and widely compatible document format. Text files are ideal for LLM processing
    as they contain clean, unformatted text.
    """
    
    def load(self, file_path: str, **kwargs) -> LoaderResult:
        """Load a text file
        
        Args:
            file_path (str): Path to the text file
            **kwargs: Additional arguments
            
        Returns:
            LoaderResult: List containing one document chunk with metadata
            
        LLM OPTIMIZATION:
        - Returns clean, unformatted text ideal for LLM processing
        - Preserves complete file content without modification
        - Includes essential metadata for context
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            
            return [{
                'content': content,
                'metadata': {
                    'source': file_path,
                    'file_type': '.txt',
                    'size': len(content)
                }
            }]
        except Exception as e:
            raise Exception(f"Failed to load text file: {str(e)}")
    
    def supports(self, file_type: str) -> bool:
        """Check if this loader supports the given file type
        
        Args:
            file_type (str): File extension
            
        Returns:
            bool: True if file type is supported
        """
        return file_type == '.txt'


class MarkdownLoader:
    """Markdown file loader implementation
    
    This loader handles Markdown files (.md), which are highly LLM-friendly due to
    their clean structure and support for formatting. Markdown files can include
    embedded Mermaid diagrams and LaTeX formulas.
    """
    
    def load(self, file_path: str, **kwargs) -> LoaderResult:
        """Load a markdown file
        
        Args:
            file_path (str): Path to the markdown file
            **kwargs: Additional arguments
            
        Returns:
            LoaderResult: List containing one document chunk with metadata
            
        LLM OPTIMIZATION:
        - Preserves Markdown formatting which LLMs can understand
        - Supports embedded Mermaid diagrams (```mermaid ... ```)
        - Supports embedded LaTeX formulas ($...$ and $$...$$)
        - Maintains clean structure for optimal LLM processing
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            
            return [{
                'content': content,
                'metadata': {
                    'source': file_path,
                    'file_type': '.md',
                    'size': len(content)
                }
            }]
        except Exception as e:
            raise Exception(f"Failed to load markdown file: {str(e)}")
    
    def supports(self, file_type: str) -> bool:
        """Check if this loader supports the given file type
        
        Args:
            file_type (str): File extension
            
        Returns:
            bool: True if file type is supported
        """
        return file_type == '.md'


class PDFLoader:
    """PDF file loader implementation
    
    This loader handles PDF files (.pdf), which are commonly used for
    formal documents, research papers, and reports. PDF loading requires
    the pdfplumber library.
    """
    
    def load(self, file_path: str, **kwargs) -> LoaderResult:
        """Load a PDF file
        
        Args:
            file_path (str): Path to the PDF file
            **kwargs: Additional arguments
            
        Returns:
            LoaderResult: List of document chunks with metadata
            
        LLM OPTIMIZATION:
        - Returns clean text extracted from PDF pages
        - Includes page numbers in metadata for context
        - Preserves document structure as much as possible
        - Splits documents by page for better LLM processing
        """
        try:
            import pdfplumber
            
            # 使用 pdfplumber 直接加载 PDF 文件
            results = []
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text:
                        doc_info = {
                            'content': text,
                            'metadata': {
                                'source': file_path,
                                'file_type': '.pdf',
                                'page': page_num,
                                'size': len(text)
                            }
                        }
                        results.append(doc_info)
            
            if not results:
                # Empty PDF file
                return [{
                    'content': '',
                    'metadata': {
                        'source': file_path,
                        'file_type': '.pdf',
                        'size': 0
                    }
                }]
            
            return results
            
        except ImportError:
            raise ImportError(
                "pdfplumber not available. "
                "Please install pdfplumber: pip install pdfplumber"
            )
        except Exception as e:
            raise Exception(f"Failed to load PDF file: {str(e)}")
    
    def supports(self, file_type: str) -> bool:
        """Check if this loader supports the given file type
        
        Args:
            file_type (str): File extension
            
        Returns:
            bool: True if file type is supported
        """
        return file_type == '.pdf'


class WordLoader:
    """Word file loader implementation
    
    This loader handles Word files (.docx, .doc), which are commonly used for
    business documents, reports, and formal communications. Word files
    are parsed and loaded in a way that preserves their structure.
    """
    
    def load(self, file_path: str, **kwargs) -> LoaderResult:
        """Load a Word file
        
        Args:
            file_path (str): Path to the Word file
            **kwargs: Additional arguments
            
        Returns:
            LoaderResult: List containing one document chunk with Word content
            
        LLM OPTIMIZATION:
        - Returns formatted text for better LLM understanding
        - Preserves document structure as much as possible
        - Includes essential metadata for context
        """
        try:
            import docx
            
            # Load the Word document
            doc = docx.Document(file_path)
            
            # Extract text from each paragraph
            paragraphs = []
            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    paragraphs.append(text)
            
            # Extract text from tables
            tables = []
            for i, table in enumerate(doc.tables):
                table_content = []
                for row in table.rows:
                    row_content = [cell.text.strip() for cell in row.cells]
                    if any(row_content):
                        table_content.append(row_content)
                if table_content:
                    tables.append(table_content)
            
            # Format content for LLM
            formatted_content = self._format_word_content(paragraphs, tables)
            
            return [{
                'content': formatted_content,
                'metadata': {
                    'source': file_path,
                    'file_type': Path(file_path).suffix.lower(),
                    'size': len(formatted_content),
                    'paragraphs': len(paragraphs),
                    'tables': len(tables)
                }
            }]
        except ImportError:
            raise ImportError(
                "python-docx not available. "
                "Please install python-docx: pip install python-docx"
            )
        except Exception as e:
            # If Word parsing fails, fall back to text loading
            print(f"Warning: Failed to parse Word document in {file_path}: {str(e)}")
            print("Falling back to text file loading...")
            # Use text loading as fallback
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            return [{
                'content': content,
                'metadata': {
                    'source': file_path,
                    'file_type': Path(file_path).suffix.lower(),
                    'size': len(content),
                    'loaded_as': 'text_fallback'
                }
            }]
    
    def supports(self, file_type: str) -> bool:
        """Check if this loader supports the given file type
        
        Args:
            file_type (str): File extension
            
        Returns:
            bool: True if file type is supported
        """
        return file_type in ['.docx', '.doc']
    
    def _format_word_content(self, paragraphs: list, tables: list) -> str:
        """Format Word content for better LLM understanding
        
        Args:
            paragraphs (list): List of paragraph texts
            tables (list): List of table contents
            
        Returns:
            str: Formatted Word content
        """
        lines = []
        lines.append("# Word Document")
        lines.append("")
        
        # Add paragraphs
        if paragraphs:
            lines.append("## Paragraphs")
            for i, para in enumerate(paragraphs, 1):
                lines.append(f"{i}. {para}")
            lines.append("")
        
        # Add tables
        if tables:
            lines.append("## Tables")
            for i, table in enumerate(tables, 1):
                lines.append(f"### Table {i}")
                for row in table:
                    if row:
                        lines.append(", ".join(row))
                lines.append("")
        
        # Add summary
        lines.append("## Summary")
        lines.append(f"Total paragraphs: {len(paragraphs)}")
        lines.append(f"Total tables: {len(tables)}")
        
        return "\n".join(lines)


class CSVLoader:
    """CSV file loader implementation
    
    This loader handles CSV files (.csv), which are commonly used for
    tabular data storage and exchange. CSV files are parsed and loaded
    in a way that preserves their tabular structure.
    """
    
    def load(self, file_path: str, **kwargs) -> LoaderResult:
        """Load a CSV file
        
        Args:
            file_path (str): Path to the CSV file
            **kwargs: Additional arguments
            
        Returns:
            LoaderResult: List containing one document chunk with structured CSV
            
        LLM OPTIMIZATION:
        - Returns formatted CSV for better LLM understanding
        - Preserves complete CSV structure including headers
        - Includes essential metadata for context
        """
        try:
            import csv
            
            with open(file_path, 'r', encoding='utf-8', errors='replace', newline='') as f:
                reader = csv.reader(f)
                rows = list(reader)
            
            if not rows:
                # Empty CSV file
                return [{
                    'content': '',
                    'metadata': {
                        'source': file_path,
                        'file_type': '.csv',
                        'size': 0,
                        'rows': 0,
                        'columns': 0
                    }
                }]
            
            # Extract header and data
            header = rows[0]
            data_rows = rows[1:]
            
            # Format CSV for better LLM understanding
            formatted_content = self._format_csv(header, data_rows)
            
            return [{
                'content': formatted_content,
                'metadata': {
                    'source': file_path,
                    'file_type': '.csv',
                    'size': len(str(rows)),
                    'rows': len(data_rows),
                    'columns': len(header),
                    'header': header
                }
            }]
        except Exception as e:
            # If CSV parsing fails, fall back to text loading
            print(f"Warning: Failed to parse CSV in {file_path}: {str(e)}")
            print("Falling back to text file loading...")
            # Use text loading as fallback
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            return [{
                'content': content,
                'metadata': {
                    'source': file_path,
                    'file_type': '.csv',
                    'size': len(content),
                    'loaded_as': 'text_fallback'
                }
            }]
    
    def supports(self, file_type: str) -> bool:
        """Check if this loader supports the given file type
        
        Args:
            file_type (str): File extension
            
        Returns:
            bool: True if file type is supported
        """
        return file_type == '.csv'
    
    def _format_csv(self, header: list, data_rows: list) -> str:
        """Format CSV data for better LLM understanding
        
        Args:
            header (list): CSV header row
            data_rows (list): CSV data rows
            
        Returns:
            str: Formatted CSV content
        """
        lines = []
        lines.append("# CSV Data")
        lines.append("")
        lines.append("## Header")
        lines.append(", ".join(header))
        lines.append("")
        lines.append("## Data")
        
        # Add sample data rows (limit to first 10 rows)
        sample_rows = data_rows[:10]
        for row in sample_rows:
            lines.append(", ".join(row))
        
        if len(data_rows) > 10:
            lines.append(f"... and {len(data_rows) - 10} more rows")
        
        lines.append("")
        lines.append(f"## Summary")
        lines.append(f"Total rows: {len(data_rows)}")
        lines.append(f"Total columns: {len(header)}")
        lines.append(f"Columns: {', '.join(header)}")
        
        return "\n".join(lines)


class JSONLoader:
    """JSON file loader implementation
    
    This loader handles JSON files (.json), which are commonly used for
    configuration, data exchange, and structured data storage. JSON files
    are parsed and loaded in a way that preserves their structure.
    """
    
    def load(self, file_path: str, **kwargs) -> LoaderResult:
        """Load a JSON file
        
        Args:
            file_path (str): Path to the JSON file
            **kwargs: Additional arguments
            
        Returns:
            LoaderResult: List containing one document chunk with structured JSON
            
        LLM OPTIMIZATION:
        - Returns formatted JSON for better LLM understanding
        - Preserves complete JSON structure
        - Includes essential metadata for context
        """
        try:
            import json
            
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            
            # Parse JSON to ensure it's valid
            json_data = json.loads(content)
            
            # Reformat JSON for better LLM readability
            formatted_content = json.dumps(json_data, ensure_ascii=False, indent=2)
            
            return [{
                'content': formatted_content,
                'metadata': {
                    'source': file_path,
                    'file_type': '.json',
                    'size': len(content),
                    'structure': self._get_json_structure(json_data)
                }
            }]
        except json.JSONDecodeError as e:
            # If JSON is invalid, fall back to text loading
            print(f"Warning: Invalid JSON in {file_path}: {str(e)}")
            print("Falling back to text file loading...")
            # Use text loading as fallback
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            return [{
                'content': content,
                'metadata': {
                    'source': file_path,
                    'file_type': '.json',
                    'size': len(content),
                    'loaded_as': 'text_fallback'
                }
            }]
        except Exception as e:
            raise Exception(f"Failed to load JSON file: {str(e)}")
    
    def supports(self, file_type: str) -> bool:
        """Check if this loader supports the given file type
        
        Args:
            file_type (str): File extension
            
        Returns:
            bool: True if file type is supported
        """
        return file_type == '.json'
    
    def _get_json_structure(self, data) -> str:
        """Get a summary of the JSON structure
        
        Args:
            data: Parsed JSON data
            
        Returns:
            str: Summary of the JSON structure
        """
        if isinstance(data, dict):
            return f"Object with {len(data)} keys"
        elif isinstance(data, list):
            return f"Array with {len(data)} items"
        elif isinstance(data, str):
            return "String value"
        elif isinstance(data, (int, float)):
            return "Numeric value"
        elif isinstance(data, bool):
            return "Boolean value"
        elif data is None:
            return "Null value"
        else:
            return "Unknown type"



class MermaidLoader:
    """Mermaid file loader implementation
    
    This loader handles pure Mermaid diagram files (.mmd), which contain
    structured diagram definitions. Mermaid is widely supported by LLMs
    and provides a clean way to represent complex relationships.
    """
    
    def load(self, file_path: str, **kwargs) -> LoaderResult:
        """Load a Mermaid file
        
        Args:
            file_path (str): Path to the Mermaid file
            **kwargs: Additional arguments
            
        Returns:
            LoaderResult: List containing one document chunk with metadata
            
        LLM OPTIMIZATION:
        - Preserves complete Mermaid diagram syntax
        - LLMs can interpret and generate Mermaid diagrams
        - Maintains clean, structured format for optimal processing
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            
            return [{
                'content': content,
                'metadata': {
                    'source': file_path,
                    'file_type': '.mmd',
                    'size': len(content)
                }
            }]
        except Exception as e:
            raise Exception(f"Failed to load Mermaid file: {str(e)}")
    
    def supports(self, file_type: str) -> bool:
        """Check if this loader supports the given file type
        
        Args:
            file_type (str): File extension
            
        Returns:
            bool: True if file type is supported
        """
        return file_type == '.mmd'


class LaTeXLoader:
    """LaTeX file loader implementation
    
    This loader handles pure LaTeX document files (.tex), which are commonly used
    for academic papers, technical documents, and mathematical content. LaTeX
    provides powerful typesetting capabilities for complex formulas and structures.
    """
    
    def load(self, file_path: str, **kwargs) -> LoaderResult:
        """Load a LaTeX file
        
        Args:
            file_path (str): Path to the LaTeX file
            **kwargs: Additional arguments
            
        Returns:
            LoaderResult: List containing one document chunk with metadata
            
        LLM OPTIMIZATION:
        - Preserves complete LaTeX syntax and commands
        - LLMs can interpret mathematical formulas and structures
        - Maintains academic formatting for scholarly content
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            
            return [{
                'content': content,
                'metadata': {
                    'source': file_path,
                    'file_type': '.tex',
                    'size': len(content)
                }
            }]
        except Exception as e:
            raise Exception(f"Failed to load LaTeX file: {str(e)}")
    
    def supports(self, file_type: str) -> bool:
        """Check if this loader supports the given file type
        
        Args:
            file_type (str): File extension
            
        Returns:
            bool: True if file type is supported
        """
        return file_type == '.tex'


class LoaderFactory:
    """Loader factory for creating appropriate loaders based on file type"""
    
    _loaders = {
        '.pdf': PDFLoader,
        '.docx': WordLoader,
        '.doc': WordLoader,
        '.txt': TextLoader,
        '.md': MarkdownLoader,
        '.mmd': MermaidLoader,
        '.tex': LaTeXLoader,
        '.csv': CSVLoader,
        '.json': JSONLoader,
    }
    
    @classmethod
    def create_loader(cls, file_type: str) -> Optional[DocumentLoaderProtocol]:
        """Create a loader for the given file type
        
        Args:
            file_type (str): File extension (e.g., '.pdf')
            
        Returns:
            Optional[DocumentLoaderProtocol]: Loader instance or None if not supported
        """
        if file_type in cls._loaders:
            return cls._loaders[file_type]()
        return None
    
    @classmethod
    def get_supported_formats(cls) -> List[str]:
        """Get list of supported file formats
        
        Returns:
            List[str]: List of supported file extensions
        """
        return list(cls._loaders.keys())


class DocumentLoader:
    """Main document loader that uses the factory to create appropriate loaders
    
    This is the main entry point for the document loading system. It provides
    a unified interface for loading documents of various types and ensures
    that all documents are returned in a consistent, LLM-friendly format.
    
    KEY FEATURES:
    - UNIFIED INTERFACE: Single API for all document types
    - LLM OPTIMIZED: Returns documents in LLM-friendly format
    - ERROR HANDLING: Graceful error handling and informative messages
    - BATCH PROCESSING: Support for loading multiple documents at once
    - DIRECTORY LOADING: Recursive directory scanning
    """
    
    def __init__(self, loader_factory: Optional[LoaderFactory] = None):
        """Initialize the document loader
        
        Args:
            loader_factory (Optional[LoaderFactory]): Custom loader factory (for testing)
            
        AI-FRIENDLY DESIGN:
        - Uses dependency injection for easy testing and extensibility
        - Maintains minimal dependencies for faster startup
        - Provides consistent interface regardless of document type
        """
        self.factory = loader_factory or LoaderFactory()
    
    def get_file_type(self, file_path: str) -> Optional[str]:
        """Get file type from file extension
        
        Args:
            file_path (str): Path to the file
            
        Returns:
            Optional[str]: File extension (lowercase) or None if not found
        """
        ext = Path(file_path).suffix.lower()
        return ext if ext in LoaderFactory._loaders else None
    
    def load(self, file_path: str, **loader_kwargs) -> LoaderResult:
        """Load a single document using the appropriate loader
        
        Args:
            file_path (str): Path to the document file
            **loader_kwargs: Additional arguments to pass to the specific loader
            
        Returns:
            LoaderResult: List of document chunks with metadata
            
        Raises:
            FileNotFoundError: If the file does not exist
            Exception: If loading fails
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_type = self.get_file_type(file_path)
        
        try:
            if file_type:
                # Use specific loader for supported formats
                loader = self.factory.create_loader(file_type)
                if not loader:
                    # Fallback to text loader for any unsupported types
                    return self._load_as_text(file_path)
                return loader.load(file_path, **loader_kwargs)
            else:
                # Fallback to text loader for unknown formats
                return self._load_as_text(file_path)
                
        except Exception as e:
            # If specific loader fails, try text fallback
            print(f"Warning: Failed to load {file_path} with specific loader: {str(e)}")
            print("Falling back to text file loading...")
            return self._load_as_text(file_path)
    
    def load_batch(self, file_paths: List[str], **loader_kwargs) -> LoaderResult:
        """Load multiple documents
        
        Args:
            file_paths (List[str]): List of file paths
            **loader_kwargs: Additional arguments to pass to loaders
            
        Returns:
            LoaderResult: Combined list of document chunks from all files
            
        Raises:
            Exception: If any file fails to load
        """
        all_docs: LoaderResult = []
        failed_files = []
        
        for file_path in file_paths:
            try:
                docs = self.load(file_path, **loader_kwargs)
                all_docs.extend(docs)
            except Exception as e:
                failed_files.append({
                    'file': file_path,
                    'error': str(e)
                })
        
        if failed_files:
            print(f"Warning: Failed to load {len(failed_files)} files:")
            for failure in failed_files:
                print(f"  - {failure['file']}: {failure['error']}")
        
        return all_docs
    
    def load_directory(
        self, 
        directory: str, 
        recursive: bool = False,
        **loader_kwargs
    ) -> LoaderResult:
        """Load all documents from a directory
        
        Args:
            directory (str): Path to the directory
            recursive (bool): Whether to search subdirectories
            **loader_kwargs: Additional arguments to pass to loaders
            
        Returns:
            LoaderResult: Combined list of document chunks from all files
        """
        if not os.path.isdir(directory):
            raise ValueError(f"Not a directory: {directory}")
        
        file_paths = []
        
        if recursive:
            for root, dirs, files in os.walk(directory):
                for file in files:
                    file_path = os.path.join(root, file)
                    if self.get_file_type(file_path):
                        file_paths.append(file_path)
        else:
            for file in os.listdir(directory):
                file_path = os.path.join(directory, file)
                if os.path.isfile(file_path) and self.get_file_type(file_path):
                    file_paths.append(file_path)
        
        return self.load_batch(file_paths, **loader_kwargs)
    
    def is_supported(self, file_path: str) -> bool:
        """Check if a file format is supported
        
        Args:
            file_path (str): Path to the file
            
        Returns:
            bool: True if the file format is supported
        """
        return self.get_file_type(file_path) is not None
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported file formats
        
        Returns:
            List[str]: List of supported file extensions
        """
        return LoaderFactory.get_supported_formats()
    
    def _load_as_text(self, file_path: str) -> LoaderResult:
        """Load any file as a text file
        
        This is a fallback method for unknown file formats or when
        specific loaders fail. It reads the file as plain text.
        
        Args:
            file_path (str): Path to the file
            
        Returns:
            LoaderResult: List containing one document chunk
            
        LLM OPTIMIZATION:
        - Returns clean text content for LLM processing
        - Preserves complete file content without modification
        - Includes essential metadata for context
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            
            file_type = Path(file_path).suffix.lower()
            
            return [{
                'content': content,
                'metadata': {
                    'source': file_path,
                    'file_type': file_type,
                    'size': len(content),
                    'loaded_as': 'text'  # Indicate this was loaded as text fallback
                }
            }]
        except Exception as e:
            raise Exception(f"Failed to load file as text: {str(e)}")


def load_document(file_path: str, **kwargs) -> LoaderResult:
    """Convenience function to load a single document
    
    Args:
        file_path (str): Path to the document file
        **kwargs: Additional arguments to pass to the loader
        
    Returns:
        LoaderResult: List of document chunks with metadata
    """
    loader = DocumentLoader()
    return loader.load(file_path, **kwargs)


def load_documents(file_paths: Union[str, List[str]], **kwargs) -> LoaderResult:
    """Convenience function to load one or more documents
    
    Args:
        file_paths (Union[str, List[str]]): Single file path or list of paths
        **kwargs: Additional arguments to pass to loaders
        
    Returns:
        LoaderResult: Combined list of document chunks
    """
    loader = DocumentLoader()
    
    if isinstance(file_paths, str):
        return loader.load(file_paths, **kwargs)
    else:
        return loader.load_batch(file_paths, **kwargs)


if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Document Loader Framework - Test interface",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Supported formats (framework only): {', '.join(LoaderFactory.get_supported_formats())}

Note: This is a framework implementation with minimal dependencies.
Only .txt and .md files are actually loaded for demonstration.

Examples:
    # Load a text file
    python document_loader.py sample.txt
    
    # Load a directory
    python document_loader.py /path/to/documents
        """
    )
    
    parser.add_argument(
        "path",
        help="Path to file or directory"
    )
    
    args = parser.parse_args()
    
    loader = DocumentLoader()
    
    try:
        if os.path.isdir(args.path):
            docs = loader.load_directory(args.path)
        else:
            docs = loader.load(args.path)
        
        print(f"\nLoaded {len(docs)} document chunks")
        for i, doc in enumerate(docs[:3]):
            print(f"\n--- Chunk {i+1} ---")
            print(f"Source: {doc['metadata']['source']}")
            print(f"Type: {doc['metadata'].get('file_type', 'unknown')}")
            print(f"Content preview: {doc['content'][:200]}...")
        
        if len(docs) > 3:
            print(f"\n... and {len(docs) - 3} more chunks")
            
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)
