#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
构建 RAG 知识库脚本
从 Neo4j 知识图谱中提取数据，向量化后存入 ChromaDB
"""

import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from qa_system_on_kg.knowledge_base_builder import KnowledgeBaseBuilder
from qa_system_on_kg.llm_interface import get_llm
from qa_system_on_kg.rag_retriever import get_retriever
import traceback

# 设置控制台编码
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

try:
    print("=" * 50)
    print("开始构建 RAG 知识库...")
    print("=" * 50)
    
    # 初始化
    print("\n1. 初始化 LLM 接口...")
    llm = get_llm()
    print("   [OK] LLM 接口初始化成功")
    
    print("\n2. 初始化 RAG 检索器...")
    retriever = get_retriever(embedding_function=llm.get_embedding)
    print("   [OK] RAG 检索器初始化成功")
    
    print("\n3. 从 Neo4j 知识图谱提取数据...")
    builder = KnowledgeBaseBuilder()
    documents = builder.build_all()
    print(f"   [OK] 提取到 {len(documents)} 条知识文档")
    
    if documents:
        print(f"\n4. 向量化并存入 ChromaDB...")
        retriever.add_documents(documents)
        print(f"   [OK] 成功存入 {len(documents)} 条文档到 ChromaDB")
        print(f"\n{'=' * 50}")
        print(f"RAG 知识库构建完成！共 {len(documents)} 条知识文档")
        print(f"{'=' * 50}")
    else:
        print("\n[WARN] 未提取到文档，请检查：")
        print("   1. Neo4j 数据库是否正在运行")
        print("   2. .env 文件中的 Neo4j 连接配置是否正确")
        print("   3. 图谱中是否包含事件数据")
        
except Exception as e:
    print(f"\n[ERROR] 构建失败: {e}")
    traceback.print_exc()
    sys.exit(1)
