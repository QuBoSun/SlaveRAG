---
name: rag-retriever
description: Document retrieval tool for LLM systems
---

# RAG Retriever Skill

## Skill Metadata

```yaml
name: rag-retriever
description: Document retrieval tool for LLM systems
version: 1.0.0
author: User
category: productivity
platforms: [windows, linux, macos]
languages: [python]
```

## Skill Description

The RAG Retriever Skill provides document retrieval functionality for LLM systems. It allows processing PDF files, retrieving relevant document chunks based on queries, and listing processed documents.

### Key Features

- **PDF Processing**: Convert PDF documents into searchable chunks and store them in a vector database
- **Document Retrieval**: Find relevant document chunks based on natural language queries
- **Document Management**: List all processed documents to keep track of available information

### Use Cases

- **Knowledge Extraction**: Extract relevant information from PDF documents
- **Research Assistance**: Find specific information in large document collections
- **Content Analysis**: Analyze document content and retrieve relevant sections
- **Information Retrieval**: Quickly find answers to questions based on document content

### Technical Details

- **Vector Database**: Uses Chroma for efficient vector storage and retrieval
- **Embedding Model**: Uses BAAI/bge-small-en-v1.5 for text embedding (CPU-friendly)
- **Text Splitting**: Uses RecursiveCharacterTextSplitter for optimal chunking
- **Integration**: Seamlessly integrates with existing rag_script.py functionality

### Usage

```bash
# Process a PDF file
skill rag-retriever process_pdf "path/to/document.pdf"

# Retrieve relevant document chunks
skill rag-retriever retrieve_documents "What is the main topic?"

# List processed documents
skill rag-retriever list_documents
```

### Dependencies

- langchain-text-splitters
- chromadb
- fastembed
- pdfplumber
- python-docx

### Configuration

The skill requires no special configuration. It automatically detects the project directory and uses the appropriate Python environment.

## Examples

### Example 1: Processing a PDF

**Input:**
```json
{
  "function": "process_pdf",
  "arguments": {
    "pdf_path": "pdf/alice.pdf"
  }
}
```

**Output:**
```json
{
  "result": {
    "success": true,
    "message": "PDF processed and stored successfully in vector database"
  }
}
```

### Example 2: Retrieving Documents

**Input:**
```json
{
  "function": "retrieve_documents",
  "arguments": {
    "query": "What is deep learning?",
    "k": 3
  }
}
```

**Output:**
```json
{
  "result": {
    "success": true,
    "data": [
      {
        "id": 1,
        "source": "pdf/deep_learning.pdf",
        "content": "Deep learning is a subset of machine learning that uses artificial neural networks...",
        "length": 256
      }
    ],
    "message": "Retrieved 3 relevant documents"
  }
}
```

### Example 3: Listing Documents

**Input:**
```json
{
  "function": "list_documents",
  "arguments": {}
}
```

**Output:**
```json
{
  "result": {
    "success": true,
    "data": ["pdf/alice.pdf", "pdf/deep_learning.pdf"],
    "message": "Found 2 processed documents"
  }
}
```