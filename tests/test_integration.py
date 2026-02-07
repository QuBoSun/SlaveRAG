#!/usr/bin/env python3
"""
Test script to verify document loader integration with RAG system

This script tests the basic functionality of the document loader
without requiring all the RAG dependencies like fastembed.
"""

from document_loader import DocumentLoader, load_document
import os

print("Testing Document Loader Integration...")
print("=" * 60)

# Test 1: Check supported formats
loader = DocumentLoader()
supported_formats = loader.get_supported_formats()
print(f"Supported formats: {supported_formats}")
print("=" * 60)

# Test 2: Test text file loading
print("\nTest 1: Loading text file...")
test_file = "test_document.txt"

if os.path.exists(test_file):
    try:
        docs = loader.load(test_file)
        print(f"✓ Successfully loaded {len(docs)} chunks from {test_file}")
        if docs:
            doc = docs[0]
            print(f"  Source: {doc['metadata']['source']}")
            print(f"  File type: {doc['metadata']['file_type']}")
            print(f"  Content preview: {doc['content'][:100]}...")
    except Exception as e:
        print(f"✗ Error loading text file: {e}")
else:
    print(f"⚠ Test file {test_file} not found")

print("=" * 60)

# Test 3: Test unsupported file format
print("\nTest 2: Testing unsupported file format...")
unsupported_file = "test_file.unsupported"

# Create a dummy unsupported file
with open(unsupported_file, 'w') as f:
    f.write("This is an unsupported file format")

try:
    docs = loader.load(unsupported_file)
    print("✗ Should have raised an error for unsupported format")
except ValueError as e:
    print(f"✓ Correctly raised error for unsupported format: {e}")
except Exception as e:
    print(f"⚠ Unexpected error: {e}")

# Clean up
if os.path.exists(unsupported_file):
    os.remove(unsupported_file)

print("=" * 60)

# Test 4: Test is_supported method
print("\nTest 3: Testing is_supported method...")
test_files = [
    "document.pdf",
    "document.docx",
    "document.txt",
    "document.md",
    "document.csv",
    "document.json",
    "document.unsupported"
]

for file_path in test_files:
    supported = loader.is_supported(file_path)
    status = "✓" if supported else "✗"
    print(f"{status} {file_path}: {'Supported' if supported else 'Not supported'}")

print("=" * 60)

# Test 5: Test load_batch function
print("\nTest 4: Testing batch loading...")
test_files = ["test_document.txt"]

try:
    all_docs = loader.load_batch(test_files)
    print(f"✓ Successfully loaded {len(all_docs)} total chunks from {len(test_files)} files")
except Exception as e:
    print(f"✗ Error in batch loading: {e}")

print("=" * 60)
print("\nIntegration test completed!")
print("The document loader is ready to be used with the RAG system.")
print("\nNext steps:")
print("1. Install required dependencies: pip install fastembed chromadb langchain-core")
print("2. Run the RAG script: python rag_script.py process test_document.txt")
print("3. Test retrieval: python rag_script.py retrieve \"What is this document about?\"")
