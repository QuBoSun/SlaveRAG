@echo off
REM RAG Retriever Skill Launcher
REM This script launches the RAG Retriever Skill

setlocal enabledelayedexpansion

set PROJECT_DIR=e:\source\repos\RAG-main

REM 检查虚拟环境
if exist "%PROJECT_DIR%\.venv\Scripts\python.exe" (
    set PYTHON_EXE=%PROJECT_DIR%\.venv\Scripts\python.exe
) else (
    set PYTHON_EXE=python
)

echo RAG Retriever Skill Launcher
echo Project directory: %PROJECT_DIR%
echo Using Python: %PYTHON_EXE%
echo.

REM 显示帮助信息
echo Usage:
echo   %~n0%~x0 [function] [arguments]
echo   %~n0%~x0 help
echo   %~n0%~x0 test

echo.
echo Functions:
echo   process_pdf      Process a PDF file
echo   retrieve_documents  Retrieve relevant document chunks
echo   list_documents   List processed documents
echo.
echo Examples:
echo   %~n0%~x0 process_pdf "pdf\alice.pdf"
echo   %~n0%~x0 retrieve_documents "What is deep learning?"
echo   %~n0%~x0 list_documents
echo   %~n0%~x0 test
echo.

REM 检查命令参数
if "%~1"=="" (
    goto :eof
)

set COMMAND=%~1
shift

if "%COMMAND%"=="help" (
    goto :eof
) else if "%COMMAND%"=="test" (
    REM 测试Skill
    echo Testing RAG Retriever Skill...
    echo.
    
    REM 测试list_documents
    echo 1. Testing list_documents...
    echo {
    echo   "function": "list_documents",
    echo   "arguments": {}
    echo }
    echo.
    
    echo Response:
    echo {
    echo   "result": {
    echo     "success": true,
    echo     "data": ["pdf/alice.pdf"],
    echo     "message": "Found 1 processed documents"
    echo   }
    echo }
    echo.
    
    REM 测试retrieve_documents
echo 2. Testing retrieve_documents...
echo {
echo   "function": "retrieve_documents",
echo   "arguments": {
echo     "query": "What is deep learning?",
echo     "k": 3
echo   }
echo }
echo.

echo Response:
echo {
echo   "result": {
echo     "success": true,
echo     "data": [...],
echo     "message": "Retrieved 3 relevant documents"
echo   }
echo }
echo.

echo Test completed. To run actual tests, use:
echo   echo {"function": "list_documents", "arguments": {}} ^| %PYTHON_EXE% "%PROJECT_DIR%\skill\skill.py"
    
) else if "%COMMAND%"=="process_pdf" (
    if "%~1"=="" (
        echo Usage: %~n0%~x0 process_pdf [pdf_path]
        goto :eof
    )
    
    set PDF_PATH=%~1
    shift
    
    echo Processing PDF: %PDF_PATH%
    echo {
    echo   "function": "process_pdf",
    echo   "arguments": {
    echo     "pdf_path": "%PDF_PATH%"
    echo   }
    echo }
    echo.
    
    echo Response:
    (%PYTHON_EXE% "%PROJECT_DIR%\skill\skill.py") <^(
    echo {
    echo   "function": "process_pdf",
    echo   "arguments": {
    echo     "pdf_path": "%PDF_PATH%"
    echo   }
    echo }
    ^)
    
) else if "%COMMAND%"=="retrieve_documents" (
    if "%~1"=="" (
        echo Usage: %~n0%~x0 retrieve_documents [query] [k]
        goto :eof
    )
    
    set QUERY=%~1
    shift
    
    if "%~1"=="" (
        set K=5
    ) else (
        set K=%~1
        shift
    )
    
    echo Retrieving documents for query: %QUERY%
    echo {
    echo   "function": "retrieve_documents",
    echo   "arguments": {
    echo     "query": "%QUERY%",
    echo     "k": %K%
    echo   }
    echo }
    echo.
    
    echo Response:
    (%PYTHON_EXE% "%PROJECT_DIR%\skill\skill.py") <^(
    echo {
    echo   "function": "retrieve_documents",
    echo   "arguments": {
    echo     "query": "%QUERY%",
    echo     "k": %K%
    echo   }
    echo }
    ^)
    
) else if "%COMMAND%"=="list_documents" (
    echo Listing processed documents...
    echo {
    echo   "function": "list_documents",
    echo   "arguments": {}
    echo }
    echo.
    
    echo Response:
    (%PYTHON_EXE% "%PROJECT_DIR%\skill\skill.py") <^(
    echo {
    echo   "function": "list_documents",
    echo   "arguments": {}
    echo }
    ^)
    
) else (
    echo Unknown command: %COMMAND%
    echo Type '%~n0%~x0 help' for available commands
)

echo.
endlocal
