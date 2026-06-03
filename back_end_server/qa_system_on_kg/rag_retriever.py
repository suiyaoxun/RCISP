#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG 检索模块
- 使用 ChromaDB 存储知识文档的向量索引
- 提供相似度检索功能
- 支持从 Neo4j 图谱中提取知识构建索引
"""

import os
import json
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import chromadb
from chromadb.config import Settings

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env'))


class RAGRetriever:
    """RAG 检索器"""

    def __init__(self, embedding_function=None):
        self.persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
        self.collection_name = os.getenv("CHROMA_COLLECTION_NAME", "kg_qa_knowledge")
        
        # 确保持久化目录存在
        os.makedirs(self.persist_dir, exist_ok=True)
        
        # 初始化 ChromaDB 客户端
        self.client = chromadb.PersistentClient(
            path=self.persist_dir,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # 嵌入函数（由外部注入，避免循环依赖）
        self.embedding_function = embedding_function
        
        # 获取或创建集合
        try:
            self.collection = self.client.get_collection(self.collection_name)
            count = self.collection.count()
            print(f"[OK] 加载已有 ChromaDB 集合: {self.collection_name} (共 {count} 条)")
        except Exception:
            self.collection = self.client.create_collection(self.collection_name)
            print(f"[OK] 创建新的 ChromaDB 集合: {self.collection_name}")

    def _get_embedding(self, text: str) -> List[float]:
        """获取文本向量"""
        if self.embedding_function:
            return self.embedding_function(text)
        raise ValueError("embedding_function 未设置，请先调用 set_embedding_function()")

    def set_embedding_function(self, embedding_function):
        """设置嵌入函数"""
        self.embedding_function = embedding_function

    def add_documents(self, documents: List[Dict[str, Any]]):
        """
        添加文档到向量库
        :param documents: 文档列表，每项包含 {id, text, metadata}
        """
        if not documents:
            print("[WARN] 没有文档需要添加")
            return

        ids = []
        texts = []
        metadatas = []
        
        for doc in documents:
            ids.append(doc['id'])
            texts.append(doc['text'])
            metadatas.append(doc.get('metadata', {}))
        
        # 分批添加（ChromaDB 有批量限制）
        batch_size = 100
        for i in range(0, len(texts), batch_size):
            batch_ids = ids[i:i+batch_size]
            batch_texts = texts[i:i+batch_size]
            batch_metadatas = metadatas[i:i+batch_size]
            
            # 获取向量
            embeddings = [self._get_embedding(t) for t in batch_texts]
            
            self.collection.add(
                ids=batch_ids,
                embeddings=embeddings,
                documents=batch_texts,
                metadatas=batch_metadatas
            )
        
        print(f"[OK] 成功添加 {len(documents)} 条文档到 ChromaDB")

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        检索最相关的文档
        :param query: 查询文本
        :param top_k: 返回结果数量
        :return: 文档列表
        """
        if self.collection.count() == 0:
            return []
        
        query_embedding = self._get_embedding(query)
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.collection.count())
        )
        
        documents = []
        if results['documents']:
            for i, doc in enumerate(results['documents'][0]):
                documents.append({
                    'id': results['ids'][0][i],
                    'text': doc,
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                    'distance': results['distances'][0][i] if results['distances'] else 0
                })
        
        return documents

    def get_context(self, query: str, top_k: int = 3) -> str:
        """
        检索并格式化为上下文文本
        :param query: 查询文本
        :param top_k: 返回结果数量
        :return: 格式化的上下文文本
        """
        docs = self.search(query, top_k)
        if not docs:
            return ""
        
        context_parts = []
        for i, doc in enumerate(docs, 1):
            source = doc['metadata'].get('source', '知识库')
            context_parts.append(f"[{i}] (来源: {source})\n{doc['text']}")
        
        return "\n\n".join(context_parts)

    def count(self) -> int:
        """返回文档数量"""
        return self.collection.count()

    def delete_all(self):
        """清空集合"""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.create_collection(self.collection_name)
        print(f"[OK] 已清空 ChromaDB 集合: {self.collection_name}")


# 单例
_retriever_instance = None


def get_retriever(embedding_function=None) -> RAGRetriever:
    global _retriever_instance
    if _retriever_instance is None:
        _retriever_instance = RAGRetriever(embedding_function)
    elif embedding_function:
        _retriever_instance.set_embedding_function(embedding_function)
    return _retriever_instance


if __name__ == '__main__':
    # 测试
    retriever = get_retriever()
    print(f"当前文档数: {retriever.count()}")
