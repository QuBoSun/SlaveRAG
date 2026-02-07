#!/usr/bin/env python3
"""
RAG Retriever Skill

This skill provides document retrieval functionality for LLM systems.
It allows processing PDF files, retrieving relevant document chunks,
and listing processed documents.

The skill integrates with the existing rag_script.py to provide
core RAG functionality without duplicating code.
"""

import json
import sys
import subprocess
import os
import traceback

# 项目根目录
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def execute_command(command_args):
    """执行命令并返回结果
    
    Args:
        command_args (list): 命令参数列表
        
    Returns:
        dict: 包含执行结果的字典
    """
    try:
        print(f"Executing command: {' '.join(command_args)}")
        
        result = subprocess.run(
            command_args,
            capture_output=True,
            text=True,
            cwd=PROJECT_DIR
        )
        
        if result.returncode != 0:
            return {
                "success": False,
                "error": f"Command execution failed: {result.stderr}",
                "stdout": result.stdout,
                "stderr": result.stderr
            }
        
        return {
            "success": True,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Exception occurred: {str(e)}",
            "traceback": traceback.format_exc()
        }


def process_pdf(pdf_path):
    """处理PDF文件
    
    Args:
        pdf_path (str): PDF文件路径
        
    Returns:
        dict: 处理结果
    """
    try:
        # 构建命令
        command = [
            sys.executable,
            os.path.join(PROJECT_DIR, "rag_script.py"),
            "process",
            pdf_path
        ]
        
        # 执行命令
        result = execute_command(command)
        
        if not result["success"]:
            return {
                "success": False,
                "message": result["error"]
            }
        
        # 解析输出
        output = result["stdout"]
        if "PDF processed and stored successfully" in output:
            return {
                "success": True,
                "message": "PDF processed and stored successfully in vector database"
            }
        else:
            return {
                "success": True,
                "message": "PDF processed successfully"
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"Error processing PDF: {str(e)}"
        }


def retrieve_documents(query, k=10, threshold=0.1):
    """检索文档
    
    Args:
        query (str): 查询文本
        k (int): 返回的文档数量
        threshold (float): 相似度阈值
        
    Returns:
        dict: 检索结果
    """
    try:
        # 构建命令
        command = [
            sys.executable,
            os.path.join(PROJECT_DIR, "rag_script.py"),
            "retrieve",
            query,
            f"--k={k}",
            f"--threshold={threshold}"
        ]
        
        # 执行命令
        result = execute_command(command)
        
        if not result["success"]:
            return {
                "success": False,
                "message": result["error"]
            }
        
        # 解析输出，提取JSON部分
        output_lines = result["stdout"].split('\n')
        json_started = False
        json_output = []
        
        for line in output_lines:
            if line.strip().startswith('['):
                json_started = True
            if json_started:
                json_output.append(line)
            if json_started and line.strip().endswith(']'):
                break
        
        if not json_output:
            return {
                "success": False,
                "message": "No JSON output found in command result"
            }
        
        json_str = '\n'.join(json_output)
        retrieved_docs = json.loads(json_str)
        
        return {
            "success": True,
            "data": retrieved_docs,
            "message": f"Retrieved {len(retrieved_docs)} relevant documents"
        }
        
    except json.JSONDecodeError as e:
        return {
            "success": False,
            "message": f"Error parsing JSON output: {str(e)}"
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error retrieving documents: {str(e)}"
        }


def list_documents():
    """列出已处理的文档
    
    Returns:
        dict: 文档列表
    """
    try:
        # 构建命令
        command = [
            sys.executable,
            os.path.join(PROJECT_DIR, "rag_script.py"),
            "list"
        ]
        
        # 执行命令
        result = execute_command(command)
        
        if not result["success"]:
            return {
                "success": False,
                "message": result["error"]
            }
        
        # 解析输出，提取文档列表
        output = result["stdout"]
        output_lines = output.split('\n')
        documents = []
        
        for line in output_lines:
            if line.strip().startswith('Found'):
                continue
            if line.strip().startswith('[') or line.strip().startswith(']'):
                continue
            if line.strip() and ':' in line:
                # 提取文档路径
                parts = line.split('. ', 1)
                if len(parts) == 2:
                    doc_path = parts[1].strip()
                    documents.append(doc_path)
        
        return {
            "success": True,
            "data": documents,
            "message": f"Found {len(documents)} processed documents"
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"Error listing documents: {str(e)}"
        }


def handle_request(request):
    """处理Skill请求
    
    Args:
        request (dict): Skill请求
        
    Returns:
        dict: Skill响应
    """
    try:
        # 解析请求
        function_name = request.get("function")
        arguments = request.get("arguments", {})
        
        print(f"Handling request: {function_name} with arguments: {arguments}")
        
        # 处理不同的函数
        if function_name == "process_pdf":
            result = process_pdf(arguments.get("pdf_path"))
        elif function_name == "retrieve_documents":
            result = retrieve_documents(
                query=arguments.get("query"),
                k=arguments.get("k", 10),
                threshold=arguments.get("threshold", 0.1)
            )
        elif function_name == "list_documents":
            result = list_documents()
        else:
            result = {
                "success": False,
                "message": f"Unknown function: {function_name}"
            }
        
        # 构建响应
        response = {
            "result": result
        }
        
        return response
        
    except Exception as e:
        return {
            "result": {
                "success": False,
                "message": f"Error handling request: {str(e)}",
                "traceback": traceback.format_exc()
            }
        }


def main():
    """主函数"""
    print("RAG Retriever Skill initialized")
    
    # 从标准输入读取请求
    try:
        request_str = sys.stdin.read()
        print(f"Received request: {request_str[:100]}...")
        
        if not request_str:
            print(json.dumps({
                "result": {
                    "success": False,
                    "message": "No request received"
                }
            }))
            return
        
        # 解析请求
        request = json.loads(request_str)
        
        # 处理请求
        response = handle_request(request)
        
        # 输出响应
        print(json.dumps(response, ensure_ascii=False))
        
    except json.JSONDecodeError as e:
        print(json.dumps({
            "result": {
                "success": False,
                "message": f"Invalid JSON request: {str(e)}"
            }
        }))
    except Exception as e:
        print(json.dumps({
            "result": {
                "success": False,
                "message": f"Exception: {str(e)}",
                "traceback": traceback.format_exc()
            }
        }))


if __name__ == "__main__":
    main()
