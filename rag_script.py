#!/usr/bin/env python3
"""
=== RAG SYSTEM - AI-FRIENDLY DOCUMENT RETRIEVAL TOOL ===

This script is the core of the RAG (Retrieval-Augmented Generation) system,
designed specifically to be AI-friendly and easy to call from LLM systems.

=== KEY FEATURES ===

- DOCUMENT PROCESSING: Convert various document formats to vector embeddings
- RELEVANT RETRIEVAL: Find document chunks most relevant to a query
- LLM OPTIMIZED: Returns results in AI-friendly JSON format
- LIGHTWEIGHT: No LLM dependencies, runs independently
- ROBUST: Graceful error handling and informative messages

=== SUPPORTED DOCUMENT FORMATS ===

FULLY IMPLEMENTED:
- PDF (.pdf) - Complete PDF document processing
- Plain Text (.txt) - Simple text file processing
- Markdown (.md) - Markdown files (supports embedded Mermaid/LaTeX)
- Mermaid (.mmd) - Pure Mermaid diagram files
- LaTeX (.tex) - Pure LaTeX document files

FRAMEWORK ONLY:
- Word (.docx, .doc) - Word document support
- CSV (.csv) - CSV file support
- JSON (.json) - JSON file support

=== COMMAND USAGE ===

1. PROCESS DOCUMENT:
   python rag_script.py process path/to/document.pdf
   
   Processes any supported document and stores it in the vector database.
   Returns success status and processing details.

2. RETRIEVE INFORMATION:
   python rag_script.py retrieve "What is the main topic?"
   
   Finds and returns document chunks most relevant to the query.
   Returns AI-friendly JSON with ranked results.

3. LIST PROCESSED DOCUMENTS:
   python rag_script.py list
   
   Lists all documents currently stored in the vector database.

=== RETURN FORMATS ===

PROCESS COMMAND:
{
    "success": true,
    "message": "Successfully processed document.pdf",
    "chunks": 42
}

RETRIEVE COMMAND:
[
    {
        "id": 1,
        "source": "document.pdf",
        "content": "Relevant document content...",
        "length": 256
    }
]

=== DEPENDENCIES ===

- langchain-community: Core LangChain functionality
- langchain-text-splitters: Text chunking utilities
- langchain-core: Core LangChain interfaces
- chromadb: Vector database
- fastembed: Fast embedding model
- pdfplumber: PDF processing (optional)
- python-docx: Word processing (optional)

=== AI INTEGRATION TIPS ===

This script is designed to be called directly by LLMs. When integrating:

1. FOR DOCUMENT PROCESSING:
   - Call with the full document path
   - Check the success field in the response
   - Use the chunks count for context size estimation

2. FOR INFORMATION RETRIEVAL:
   - Craft specific queries for better results
   - Adjust --k parameter based on context window size
   - Use the JSON output directly in your prompt

3. FOR STATUS CHECKING:
   - Use the list command to verify document processing
   - Check available documents before retrieval

=== EXAMPLE INTEGRATION ===

# Process a document
result = subprocess.run(["python", "rag_script.py", "process", "manual.pdf"], capture_output=True, text=True)
process_info = json.loads(result.stdout)

# Retrieve information
result = subprocess.run(["python", "rag_script.py", "retrieve", "How to use the API?"], capture_output=True, text=True)
relevant_docs = json.loads(result.stdout)

# Use in prompt
prompt = f"Answer based on these documents: {relevant_docs}"
"""

from langchain_text_splitters import RecursiveCharacterTextSplitter
from document_loader import DocumentLoader, load_documents
import os
import argparse
import json

# Direct imports without langchain_community
try:
    import chromadb
    from fastembed import TextEmbedding
    print("Direct imports successful")
except ImportError as e:
    print(f"Warning: Missing dependencies: {str(e)}")
    print("Please install required dependencies: pip install chromadb fastembed")

# 初始化配置
DB_FOLDER = "db"  # 向量数据库存储路径

# 确保数据库文件夹存在
if not os.path.exists(DB_FOLDER):
    os.makedirs(DB_FOLDER)

# 初始化组件
print("Initializing components...")

# 初始化Embedding模型，使用直接的fastembed导入
try:
    from fastembed import TextEmbedding
    embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
    print("Embedding model initialized: BAAI/bge-small-en-v1.5 (CPU-friendly)")
except Exception as e:
    print(f"Warning: Failed to initialize embedding model: {str(e)}")
    embedding_model = None

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1024,  # 每个文本块的大小
    chunk_overlap=80,  # 文本块之间的重叠部分
    length_function=len,  # 长度计算函数
    is_separator_regex=False  # 是否使用正则表达式作为分隔符
)
print("Text splitter initialized")

# 初始化Chroma客户端
try:
    import chromadb
    chroma_client = chromadb.PersistentClient(path=DB_FOLDER)
    print("Chroma client initialized")
except Exception as e:
    print(f"Warning: Failed to initialize Chroma client: {str(e)}")
    chroma_client = None


def process_document(file_path):
    """Process document and store in vector database
    
    Supports multiple formats: PDF, Word, TXT, Markdown, Mermaid, LaTeX, CSV, JSON
    
    Args:
        file_path (str): Path to the document file
        
    Returns:
        dict: Processing result with success status and details
        
    AI-FRIENDLY FEATURES:
    - Returns structured JSON response
    - Includes chunk count for context estimation
    - Provides clear error messages
    - Supports multiple document formats
    """
    print(f"\nProcessing document: {file_path}")
    
    # 检查文件是否存在
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}")
        return {"success": False, "message": f"File not found: {file_path}"}
    
    try:
        # 检查依赖
        if embedding_model is None or chroma_client is None:
            raise Exception("Missing dependencies: Please install chromadb and fastembed")
        
        # 使用输入层加载文档
        loader = DocumentLoader()
        docs = loader.load(file_path)
        print(f"Document loaded successfully. Chunks: {len(docs)}")
        
        # 准备文档内容
        documents = []
        metadatas = []
        ids = []
        
        for i, doc in enumerate(docs):
            # 分割文本
            chunks = text_splitter.split_text(doc['content'])
            for j, chunk in enumerate(chunks):
                documents.append(chunk)
                metadatas.append({
                    "source": doc['metadata'].get('source', file_path),
                    "file_type": doc['metadata'].get('file_type', 'unknown'),
                    "chunk_id": f"{i}-{j}"
                })
                ids.append(f"{os.path.basename(file_path)}-{i}-{j}")
        
        print(f"Text split into chunks. Total chunks: {len(documents)}")
        
        # 创建或获取集合
        collection_name = "documents"
        try:
            collection = chroma_client.get_collection(name=collection_name)
            print("Using existing collection")
        except:
            collection = chroma_client.create_collection(
                name=collection_name,
                metadata={"description": "Document chunks collection"}
            )
            print("Created new collection")
        
        # 生成嵌入
        print("Generating embeddings...")
        embeddings = embedding_model.embed(documents)
        print(f"Generated {len(embeddings)} embeddings")
        
        # 添加到集合
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids,
            embeddings=embeddings
        )
        
        print("Document processed and stored successfully in vector database")
        
        return {
            "success": True,
            "message": f"Successfully processed {file_path}",
            "chunks": len(documents)
        }
        
    except ValueError as e:
        print(f"Error: {e}")
        return {"success": False, "message": str(e)}
    except Exception as e:
        print(f"Error processing document: {e}")
        return {"success": False, "message": f"Error processing document: {str(e)}"}


def retrieve_documents(query, k=10, score_threshold=0.1):
    """Retrieve relevant document chunks based on query
    
    Finds and returns document chunks most relevant to the given query
    using similarity search in the vector database.
    
    Args:
        query (str): Query text to search for
        k (int): Number of documents to return (default: 10)
        score_threshold (float): Similarity score threshold (default: 0.1)
        
    Returns:
        list: AI-friendly list of relevant document chunks
        
    AI-FRIENDLY FEATURES:
    - Returns structured JSON with ranked results
    - Includes source information for context
    - Provides content length for context window management
    - Formatted for direct use in LLM prompts
    """
    print(f"\nRetrieving documents for query: {query}")
    
    try:
        # 检查依赖
        if embedding_model is None or chroma_client is None:
            raise Exception("Missing dependencies: Please install chromadb and fastembed")
        
        # 获取集合
        collection_name = "documents"
        try:
            collection = chroma_client.get_collection(name=collection_name)
            print("Collection loaded successfully")
        except Exception as e:
            print(f"Error loading collection: {e}")
            return []
        
        # 生成查询嵌入
        print("Generating query embedding...")
        query_embedding = embedding_model.embed([query])[0]
        print("Query embedding generated")
        
        # 执行相似性搜索
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            include=["documents", "metadatas", "distances"]
        )
        
        # 处理结果
        formatted_results = []
        documents = results.get('documents', [[]])[0]
        metadatas = results.get('metadatas', [[]])[0]
        distances = results.get('distances', [[]])[0]
        
        for i, (doc, metadata, distance) in enumerate(zip(documents, metadatas, distances)):
            # 计算相似度分数（距离的倒数）
            similarity_score = 1.0 / (1.0 + distance)
            
            # 应用阈值过滤
            if similarity_score < score_threshold:
                continue
            
            doc_info = {
                "id": i + 1,
                "source": metadata.get("source", "Unknown"),
                "content": doc,
                "length": len(doc),
                "similarity": round(similarity_score, 4)
            }
            formatted_results.append(doc_info)
            print(f"{i+1}. {doc_info['source']}: {doc_info['content'][:100]}... (Score: {doc_info['similarity']})")
        
        print(f"Retrieved {len(formatted_results)} relevant documents")
        
        # 输出JSON格式结果，便于LLM处理
        print("\nJSON output:")
        json_output = json.dumps(formatted_results, ensure_ascii=False, indent=2)
        print(json_output)
        
        return formatted_results
        
    except Exception as e:
        print(f"Error retrieving documents: {e}")
        return []


def list_processed_docs():
    """List all processed documents
    
    Retrieves and returns a list of all documents currently stored
    in the vector database.
    
    Returns:
        list: List of processed document paths
        
    AI-FRIENDLY FEATURES:
    - Returns simple list format for easy parsing
    - Provides clear count of processed documents
    - Useful for status checking before retrieval
    """
    print("\nListing processed documents...")
    
    try:
        # 检查依赖
        if chroma_client is None:
            raise Exception("Missing dependencies: Please install chromadb")
        
        # 获取集合
        collection_name = "documents"
        try:
            collection = chroma_client.get_collection(name=collection_name)
            print("Collection loaded successfully")
        except Exception as e:
            print(f"Error loading collection: {e}")
            return []
        
        # 获取所有文档
        results = collection.get(
            include=["metadatas"]
        )
        
        # 提取唯一的源文档
        sources = set()
        metadatas = results.get('metadatas', [])
        for metadata in metadatas:
            if isinstance(metadata, dict) and "source" in metadata:
                sources.add(metadata["source"])
        
        print(f"Found {len(sources)} processed documents:")
        for i, source in enumerate(sources):
            print(f"{i+1}. {source}")
        
        return list(sources)
        
    except Exception as e:
        print(f"Error listing documents: {e}")
        return []


def main():
    """Main function
    
    Parses command-line arguments and executes the appropriate command:
    - process: Process a document and store it in the vector database
    - retrieve: Retrieve relevant document chunks based on a query
    - list: List all processed documents
    
    AI-FRIENDLY FEATURES:
    - Clear command-line interface
    - Detailed help messages
    - Structured output formats
    - Informative error messages
    """
    parser = argparse.ArgumentParser(
        description="Document Retrieval Tool for LLM",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    # Process a PDF file
    python rag_script.py process document.pdf
    
    # Process a Word document
    python rag_script.py process report.docx
    
    # Process a text file
    python rag_script.py process notes.txt
    
    # Retrieve relevant document chunks
    python rag_script.py retrieve "What happens in the story?"
    
    # List processed documents
    python rag_script.py list
        """
    )
    
    # 子命令
    subparsers = parser.add_subparsers(
        dest="command", 
        help="Available commands",
        required=True
    )
    
    # 处理文档命令
    process_parser = subparsers.add_parser(
        "process", 
        help="Process a document file and store it in vector database"
    )
    process_parser.add_argument(
        "file_path", 
        help="Path to the document file (supports PDF, Word, TXT, Markdown, CSV, JSON)"
    )
    
    # 检索文档命令
    retrieve_parser = subparsers.add_parser(
        "retrieve", 
        help="Retrieve relevant document chunks based on a query"
    )
    retrieve_parser.add_argument(
        "query", 
        help="Query text"
    )
    retrieve_parser.add_argument(
        "--k", 
        type=int, 
        default=10, 
        help="Number of documents to return (default: 10)"
    )
    retrieve_parser.add_argument(
        "--threshold", 
        type=float, 
        default=0.1, 
        help="Similarity score threshold (default: 0.1)"
    )
    
    # 列出文档命令
    list_parser = subparsers.add_parser(
        "list", 
        help="List all processed documents"
    )
    
    args = parser.parse_args()
    
    if args.command == "process":
        process_document(args.file_path)
    elif args.command == "retrieve":
        retrieve_documents(args.query, k=args.k, score_threshold=args.threshold)
    elif args.command == "list":
        list_processed_docs()


if __name__ == "__main__":
    main()
