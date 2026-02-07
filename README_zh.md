# SlaveRAG - AI驱动的文档检索工具

## 项目概述

SlaveRAG是一个专门设计的RAG（检索增强生成）系统，旨在实现**AI驱动**和**易于被LLM系统调用**。它专注于知识检索，与直接的LLM交互解耦。

### 核心架构

```
AI系统 (主控) → SlaveRAG (从属) → 知识库
```

- **AI系统 (主控)**: 发起请求并控制整个工作流程
- **SlaveRAG (从属)**: 执行文档处理和知识检索任务
- **知识库**: 存储和索引文档块以实现高效检索

## 主要功能

- **AI友好**: 针对LLM系统优化，提供清晰、结构化的输出
- **多格式支持**: PDF、Word、JSON、CSV、Markdown、Mermaid、LaTeX等多种格式
- **轻量级**: 无LLM依赖，独立运行
- **健壮性**: 优雅的错误处理和信息丰富的消息
- **可扩展**: 易于添加新的文档格式和功能

## 支持的文档格式

### 完全实现:
- **PDF (.pdf)** - 完整的PDF文档处理
- **纯文本 (.txt)** - 简单的文本文件处理
- **Markdown (.md)** - Markdown文件（支持嵌入式Mermaid/LaTeX）
- **Mermaid (.mmd)** - 纯Mermaid图表文件
- **LaTeX (.tex)** - 纯LaTeX文档文件

### 额外支持:
- **Word (.docx, .doc)** - Word文档支持
- **CSV (.csv)** - CSV文件支持
- **JSON (.json)** - JSON文件支持

## 快速开始

### 安装

1. **克隆仓库**:
   ```bash
   git clone https://github.com/yourusername/SlaveRAG.git
   cd SlaveRAG
   ```

2. **安装依赖**:
   ```bash
   pip install -r requirements.txt
   ```

### 添加到PATH环境变量

要在系统的任何地方使用SlaveRAG，请将项目目录添加到PATH环境变量:

#### Windows
1. 右键点击"此电脑"或"我的电脑"，选择"属性"
2. 点击"高级系统设置"
3. 点击"环境变量"
4. 在"系统变量"部分，找到并选择"Path"，然后点击"编辑"
5. 点击"新建"并添加SlaveRAG目录的完整路径（例如：`E:\source\repos\RAG-main`）
6. 点击"确定"保存更改

#### Linux/MacOS
1. 打开终端
2. 编辑shell配置文件（例如：`~/.bashrc`、`~/.zshrc`）
3. 在文件末尾添加以下行:
   ```bash
   export PATH="$PATH:/path/to/SlaveRAG"
   ```
4. 保存文件并运行 `source ~/.bashrc`（或等效命令）应用更改

## 使用方法

### 命令行界面

#### 1. 处理文档
```bash
# 处理任何支持的文档
python rag_script.py process path/to/document.pdf

# 示例：处理PDF文件
python rag_script.py process pdf/alice.pdf

# 示例：处理Word文档
python rag_script.py process report.docx

# 示例：处理文本文件
python rag_script.py process notes.txt
```

#### 2. 检索信息
```bash
# 检索相关文档块
python rag_script.py retrieve "主要主题是什么？"

# 示例：使用自定义限制
python rag_script.py retrieve "如何使用API？" --k 5
```

#### 3. 列出处理过的文档
```bash
# 列出所有处理过的文档
python rag_script.py list
```

### 与LLM系统集成

#### Python集成
```python
import subprocess
import json

# 处理文档
result = subprocess.run(
    ["python", "rag_script.py", "process", "manual.pdf"],
    capture_output=True, text=True
)
process_info = json.loads(result.stdout)

# 检索信息
result = subprocess.run(
    ["python", "rag_script.py", "retrieve", "如何使用API？"],
    capture_output=True, text=True
)
relevant_docs = json.loads(result.stdout)

# 在提示中使用
prompt = f"基于这些文档回答：{relevant_docs}"
```

#### Skill集成
SlaveRAG也可以作为AI系统的Skill使用。有关更多信息，请参阅`skill`目录。

## 技术细节

### 文档处理

SlaveRAG通过以下步骤处理文档:

1. **加载**: 使用特定格式的加载器读取文档
2. **分割**: 将文档分割成最佳大小的块（1024个token，80个token重叠）
3. **嵌入**: 使用BAAI/bge-small-en-v1.5将块转换为向量嵌入
4. **存储**: 将嵌入存储在Chroma向量数据库中

### 向量数据库

- **数据库**: Chroma (持久化)
- **存储路径**: `db/` 目录
- **嵌入维度**: 384 (BAAI/bge-small-en-v1.5)
- **索引**: 文档块的自动索引

### 性能优化

- **快速启动**: 最小化初始化开销
- **内存使用**: 针对本地运行进行优化
- **处理速度**: 高效的文档批处理
- **检索速度**: 使用Chroma进行快速相似性搜索

## 示例

### 示例1: 处理PDF文档

```bash
# 处理PDF文件
python rag_script.py process "E:\技术教程\深度学习基础.pdf"

# 输出:
# Document processed and stored successfully in vector database
# Chunks: 15
```

### 示例2: 检索信息

```bash
# 检索信息
python rag_script.py retrieve "什么是深度学习？"

# 输出:
# Retrieved 10 relevant documents
# [
#   {
#     "id": 1,
#     "source": "E:\技术教程\深度学习基础.pdf",
#     "content": "深度学习是机器学习的一个子集，使用人工神经网络...",
#     "length": 256,
#     "similarity": 0.95
#   }
# ]
```

### 示例3: 列出处理过的文档

```bash
# 列出处理过的文档
python rag_script.py list

# 输出:
# Found 3 processed documents:
# 1. E:\技术教程\深度学习基础.pdf
# 2. pdf/alice.pdf
# 3. report.docx
```

## 配置

### 环境变量

SlaveRAG使用以下环境变量:

- **SLAVE_RAG_DB_PATH**: 向量数据库的自定义路径（默认: `db/`）
- **SLAVE_RAG_MODEL**: 自定义嵌入模型（默认: `BAAI/bge-small-en-v1.5`）

### 自定义设置

您可以在`rag_script.py`中修改以下设置:

- **块大小**: `chunk_size=1024` (第145行)
- **块重叠**: `chunk_overlap=80` (第146行)
- **集合名称**: `collection_name="documents"` (第216行)

## 贡献

我们欢迎为改进SlaveRAG做出贡献！请随时提交问题、拉取请求或功能请求。

### 开发指南

1. **代码风格**: 遵循PEP 8指南
2. **测试**: 为新功能添加测试
3. **文档**: 为更改更新README.md
4. **兼容性**: 确保跨平台兼容性

### 添加新的文档格式

要添加对新文档格式的支持:

1. 创建一个实现`DocumentLoaderProtocol`的新加载器类
2. 在`LoaderFactory._loaders`中注册加载器
3. 更新文档以包含新格式

## 故障排除

### 常见问题

1. **依赖错误**
   - **症状**: `ModuleNotFoundError: No module named 'pdfplumber'`
   - **解决方案**: 安装缺少的依赖: `pip install pdfplumber`

2. **文件未找到错误**
   - **症状**: `File not found: path/to/document.pdf`
   - **解决方案**: 检查文件路径并确保文件存在

3. **权限错误**
   - **症状**: `Permission denied: 'db/'`
   - **解决方案**: 确保您对项目目录有写权限

4. **编码错误**
   - **症状**: `UnicodeDecodeError: 'utf-8' codec can't decode byte`
   - **解决方案**: 系统会通过使用`errors='replace'`自动处理编码问题

## 许可证

本项目采用Apache License 2.0许可证 - 详情请参阅[LICENSE](LICENSE)文件。

## 免责声明

"SlaveRAG"这个名称是在主从架构模式的上下文中使用的，指的是RAG系统作为AI系统的专用组件的技术关系。它无意具有任何历史或社会含义。

## 致谢

- **原始项目**: 本项目基于[ThomasJay/RAG](https://github.com/ThomasJay/RAG/tree/main)的工作
- **Chroma**: 提供高效的向量数据库
- **FastEmbed**: 提供快速的嵌入模型
- **pdfplumber**: 提供PDF处理能力
- **python-docx**: 提供Word文档处理能力

---

**SlaveRAG - 让AI系统轻松获取知识**