# SlaveRAG - AI-Driven Document Retrieval Tool

## Project Overview

SlaveRAG is a specialized RAG (Retrieval-Augmented Generation) system designed to be **AI-driven** and **easily callable by LLM systems**. It focuses solely on knowledge retrieval, decoupled from direct LLM interaction.

### Core Architecture

```
AI System (Master) → SlaveRAG (Slave) → Knowledge Base
```

- **AI System (Master)**: Initiates requests and controls the overall workflow
- **SlaveRAG (Slave)**: Executes document processing and knowledge retrieval tasks
- **Knowledge Base**: Stores and indexes document chunks for efficient retrieval

## Key Features

- **AI-Friendly**: Optimized for LLM systems with clean, structured output
- **Multi-Format Support**: PDF, Word, JSON, CSV, Markdown, Mermaid, LaTeX, and more
- **Lightweight**: No LLM dependencies, runs independently
- **Robust**: Graceful error handling and informative messages
- **Extensible**: Easy to add new document formats and features

## Supported Document Formats

### Fully Implemented:
- **PDF (.pdf)** - Complete PDF document processing
- **Plain Text (.txt)** - Simple text file processing
- **Markdown (.md)** - Markdown files (supports embedded Mermaid/LaTeX)
- **Mermaid (.mmd)** - Pure Mermaid diagram files
- **LaTeX (.tex)** - Pure LaTeX document files

### Additional Support:
- **Word (.docx, .doc)** - Word document support
- **CSV (.csv)** - CSV file support
- **JSON (.json)** - JSON file support

## Getting Started

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/SlaveRAG.git
   cd SlaveRAG
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Add to PATH Environment Variable

To use SlaveRAG from anywhere in your system, add the project directory to your PATH environment variable:

#### Windows
1. Right-click on "This PC" or "My Computer" and select "Properties"
2. Click on "Advanced system settings"
3. Click on "Environment Variables"
4. In the "System variables" section, find and select "Path", then click "Edit"
5. Click "New" and add the full path to the SlaveRAG directory (e.g., `E:\source\repos\RAG-main`)
6. Click "OK" to save changes

#### Linux/MacOS
1. Open your terminal
2. Edit your shell configuration file (e.g., `~/.bashrc`, `~/.zshrc`)
3. Add the following line at the end:
   ```bash
   export PATH="$PATH:/path/to/SlaveRAG"
   ```
4. Save the file and run `source ~/.bashrc` (or equivalent) to apply changes

## Usage

### Command Line Interface

#### 1. Process Document
```bash
# Process any supported document
python rag_script.py process path/to/document.pdf

# Example: Process a PDF file
python rag_script.py process pdf/alice.pdf

# Example: Process a Word document
python rag_script.py process report.docx

# Example: Process a text file
python rag_script.py process notes.txt
```

#### 2. Retrieve Information
```bash
# Retrieve relevant document chunks
python rag_script.py retrieve "What is the main topic?"

# Example: Retrieve with custom limits
python rag_script.py retrieve "How to use the API?" --k 5
```

#### 3. List Processed Documents
```bash
# List all processed documents
python rag_script.py list
```

### Integration with LLM Systems

#### Python Integration
```python
import subprocess
import json

# Process a document
result = subprocess.run(
    ["python", "rag_script.py", "process", "manual.pdf"],
    capture_output=True, text=True
)
process_info = json.loads(result.stdout)

# Retrieve information
result = subprocess.run(
    ["python", "rag_script.py", "retrieve", "How to use the API?"],
    capture_output=True, text=True
)
relevant_docs = json.loads(result.stdout)

# Use in prompt
prompt = f"Answer based on these documents: {relevant_docs}"
```

#### Skill Integration
SlaveRAG can also be used as a Skill for AI systems. See the `skill` directory for more information.

## Technical Details

### Document Processing

SlaveRAG processes documents through the following steps:

1. **Loading**: Reads documents using format-specific loaders
2. **Splitting**: Divides documents into optimal chunks (1024 tokens with 80 token overlap)
3. **Embedding**: Converts chunks to vector embeddings using BAAI/bge-small-en-v1.5
4. **Storage**: Stores embeddings in Chroma vector database

### Vector Database

- **Database**: Chroma (Persistent)
- **Storage Path**: `db/` directory
- **Embedding Dimension**: 384 (BAAI/bge-small-en-v1.5)
- **Indexing**: Automatic indexing of document chunks

### Performance Optimization

- **Fast Startup**: Minimal initialization overhead
- **Memory Usage**: Optimized for local running
- **Processing Speed**: Efficient batch processing of documents
- **Retrieval Speed**: Fast similarity search using Chroma

## Examples

### Example 1: Processing a PDF Document

```bash
# Process a PDF file
python rag_script.py process "E:\技术教程\深度学习基础.pdf"

# Output:
# Document processed and stored successfully in vector database
# Chunks: 15
```

### Example 2: Retrieving Information

```bash
# Retrieve information
python rag_script.py retrieve "What is deep learning?"

# Output:
# Retrieved 10 relevant documents
# [
#   {
#     "id": 1,
#     "source": "E:\技术教程\深度学习基础.pdf",
#     "content": "Deep learning is a subset of machine learning that uses artificial neural networks...",
#     "length": 256,
#     "similarity": 0.95
#   }
# ]
```

### Example 3: Listing Processed Documents

```bash
# List processed documents
python rag_script.py list

# Output:
# Found 3 processed documents:
# 1. E:\技术教程\深度学习基础.pdf
# 2. pdf/alice.pdf
# 3. report.docx
```

## Configuration

### Environment Variables

SlaveRAG uses the following environment variables:

- **SLAVE_RAG_DB_PATH**: Custom path to vector database (default: `db/`)
- **SLAVE_RAG_MODEL**: Custom embedding model (default: `BAAI/bge-small-en-v1.5`)

### Custom Settings

You can modify the following settings in `rag_script.py`:

- **Chunk Size**: `chunk_size=1024` (line 145)
- **Chunk Overlap**: `chunk_overlap=80` (line 146)
- **Collection Name**: `collection_name="documents"` (line 216)

## Contributing

We welcome contributions to improve SlaveRAG! Please feel free to submit issues, pull requests, or feature requests.

### Development Guidelines

1. **Code Style**: Follow PEP 8 guidelines
2. **Testing**: Add tests for new features
3. **Documentation**: Update README.md for changes
4. **Compatibility**: Ensure cross-platform compatibility

### Adding New Document Formats

To add support for a new document format:

1. Create a new loader class that implements `DocumentLoaderProtocol`
2. Register the loader in `LoaderFactory._loaders`
3. Update the documentation to include the new format

## Troubleshooting

### Common Issues

1. **Dependency Errors**
   - **Symptom**: `ModuleNotFoundError: No module named 'pdfplumber'`
   - **Solution**: Install missing dependencies: `pip install pdfplumber`

2. **File Not Found Errors**
   - **Symptom**: `File not found: path/to/document.pdf`
   - **Solution**: Check the file path and ensure the file exists

3. **Permission Errors**
   - **Symptom**: `Permission denied: 'db/'`
   - **Solution**: Ensure you have write permissions to the project directory

4. **Encoding Errors**
   - **Symptom**: `UnicodeDecodeError: 'utf-8' codec can't decode byte`
   - **Solution**: The system will automatically handle encoding issues by using `errors='replace'`

## License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

## Disclaimer

The name "SlaveRAG" is used in the context of Master-Slave architecture pattern, referring to the technical relationship where RAG system serves as a specialized component for AI systems. It is not intended to have any historical or social connotations.

## Acknowledgments

- **Original Project**: This project is based on the work from [ThomasJay/RAG](https://github.com/ThomasJay/RAG/tree/main)
- **Chroma**: For the efficient vector database
- **FastEmbed**: For the fast embedding model
- **pdfplumber**: For the PDF processing capabilities
- **python-docx**: For the Word document processing capabilities

---

**SlaveRAG - Making knowledge retrieval accessible to AI systems**