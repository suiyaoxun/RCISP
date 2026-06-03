#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大模型接口封装
- 意图识别：判断用户问题属于 KG查询 / RAG检索 / 闲聊
- Cypher生成：根据用户问题生成 Neo4j Cypher 查询语句
- 答案生成：融合 KG 结果 + RAG 上下文，生成自然语言答案
- Embedding：使用本地 sentence-transformers 模型进行文本向量化
"""

import os
import json
import re
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env'))


class LLMInterface:
    """大模型接口封装类"""

    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.api_base = os.getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com")
        self.model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY 未设置，请在 .env 文件中配置")
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.api_base
        )
        
        # 本地 embedding 模型（延迟加载）
        self._embedding_model = None
        
        # Neo4j 图谱 Schema 描述（用于 Cypher 生成）
        self.kg_schema = """
节点标签:
- MajorEvent: 大事件，属性: eventId(事件ID), name(事件名称), content(事件内容)
- MinorEvent: 小事件，属性: eventId(事件ID), name(事件名称), content(事件内容), description(描述)
- Location: 地点，属性: name(地点名称)
- Commander: 指挥官，属性: name(姓名)
- Position: 职务，属性: name(职务名称)
- RedArmy: 红军部队，属性: name(部队名称)
- EnemyArmy: 敌军部队，属性: name(部队名称)
- TimeSpan: 时间区间，属性: name(时间描述)
- EventType: 事件类型，属性: name(类型名称)

关系类型:
- (MajorEvent)-[:CONTAINS {seq: 序号}]->(MinorEvent): 大事件包含小事件
- (MinorEvent)-[:BELONGS_TO]->(MajorEvent): 小事件属于大事件
- (MinorEvent)-[:LOCATED_AT]->(Location): 事件发生地点
- (MinorEvent)-[:COMMANDED_BY]->(Commander): 事件由谁指挥
- (MinorEvent)-[:PARTICIPATED_BY]->(RedArmy|EnemyArmy): 参战部队
- (MinorEvent)-[:HAS_SPECIFIC_TIME]->(TimeSpan): 事件发生时间
- (MinorEvent)-[:IS_TYPE]->(EventType): 事件类型
- (Commander)-[:HOLDS_POSITION]->(Position): 指挥官职务
- (MinorEvent)-[:FOLLOWS]->(MinorEvent): 事件顺承关系
- (MinorEvent)-[:CAUSES]->(MinorEvent): 事件因果关系
- (MinorEvent)-[:ENABLES]->(MinorEvent): 事件使能关系
"""

    def _call_llm(self, messages: List[Dict[str, str]], temperature: float = 0.1, max_tokens: int = 2048) -> str:
        """调用 DeepSeek API"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"DeepSeek API 调用失败: {e}")

    def intent_recognition(self, question: str, conversation_history: Optional[List[Dict]] = None) -> str:
        """
        意图识别
        返回: 'kg_query' | 'rag_query' | 'chat'
        """
        history_text = ""
        if conversation_history:
            for turn in conversation_history[-3:]:  # 最近3轮
                history_text += f"用户: {turn.get('user', '')}\n助手: {turn.get('assistant', '')}\n"

        system_prompt = """你是一个智能问答系统的意图识别器。请判断用户问题的类型，只返回以下三种之一：

kg_query - 知识图谱查询：问题涉及长征事件、历史事件的关系、事件的属性（地点、时间、指挥官、部队等），需要从知识图谱中查询结构化数据
rag_query - 知识库检索：问题涉及长征历史背景、事件详细描述、历史意义等需要从文档中检索的知识
chat - 闲聊对话：问候、感谢、一般性对话，不需要查询知识库或图谱

判断规则：
1. 如果问题提到具体的长征事件名称（如遵义会议、四渡赤水、湘江战役等），优先判断为 kg_query
2. 如果问题询问事件的详细背景、历史意义、评价等，判断为 rag_query
3. 如果只是打招呼、感谢、或与长征/地理无关的日常对话，判断为 chat

只返回一个词：kg_query、rag_query 或 chat。"""

        messages = [
            {"role": "system", "content": system_prompt},
        ]
        
        if history_text:
            messages.append({"role": "user", "content": f"对话历史：\n{history_text}\n\n当前问题：{question}"})
        else:
            messages.append({"role": "user", "content": f"问题：{question}"})

        result = self._call_llm(messages, temperature=0.1, max_tokens=50)
        result = result.strip().lower()
        
        if 'kg_query' in result:
            return 'kg_query'
        elif 'rag_query' in result:
            return 'rag_query'
        else:
            return 'chat'

    def generate_cypher(self, question: str) -> List[str]:
        """
        根据用户问题生成 Cypher 查询语句
        返回 Cypher 语句列表
        """
        system_prompt = f"""你是一个 Neo4j Cypher 查询生成器。根据用户的问题和知识图谱 Schema，生成对应的 Cypher 查询语句。

知识图谱 Schema:
{self.kg_schema}

要求：
1. 只返回 Cypher 语句，不要任何解释
2. 使用参数化查询（$param）防止注入
3. 使用 CONTAINS 进行模糊匹配
4. 如果问题涉及多个查询，用分号分隔
5. 返回的节点属性用 RETURN 明确指定
6. 对于事件名称，使用 CONTAINS 进行模糊匹配

示例：
用户问：遵义会议是什么事件？
Cypher: MATCH (e:MinorEvent) WHERE e.name CONTAINS '遵义会议' RETURN e.name AS name, e.content AS content, e.description AS description LIMIT 1

用户问：四渡赤水发生在哪里？
Cypher: MATCH (e:MinorEvent)-[:LOCATED_AT]->(l:Location) WHERE e.name CONTAINS '四渡赤水' RETURN e.name AS event_name, l.name AS location

用户问：湘江战役的指挥官是谁？
Cypher: MATCH (e:MinorEvent)-[:COMMANDED_BY]->(c:Commander) WHERE e.name CONTAINS '湘江战役' RETURN e.name AS event_name, c.name AS commander

用户问：长征包含哪些小事件？
Cypher: MATCH (s:MajorEvent)-[:CONTAINS]->(m:MinorEvent) WHERE s.name CONTAINS '长征' RETURN s.name AS major_event, m.name AS minor_event, m.content AS content ORDER BY m.eventId

用户问：遵义会议有哪些参战部队？
Cypher: MATCH (e:MinorEvent)-[:PARTICIPATED_BY]->(t) WHERE e.name CONTAINS '遵义会议' RETURN e.name AS event_name, labels(t)[0] AS troop_type, t.name AS troop_name

用户问：飞夺泸定桥发生的时间？
Cypher: MATCH (e:MinorEvent)-[:HAS_SPECIFIC_TIME]->(t:TimeSpan) WHERE e.name CONTAINS '飞夺泸定桥' RETURN e.name AS event_name, t.name AS time

用户问：遵义会议和四渡赤水有什么关系？
Cypher: MATCH (e1:MinorEvent)-[r]->(e2:MinorEvent) WHERE e1.name CONTAINS '遵义会议' AND e2.name CONTAINS '四渡赤水' RETURN e1.name AS source, type(r) AS relation, e2.name AS target

如果无法生成合适的查询，返回：NO_QUERY"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"问题：{question}"}
        ]

        result = self._call_llm(messages, temperature=0.1, max_tokens=1024)
        
        if 'NO_QUERY' in result:
            return []
        
        # 解析 Cypher 语句（可能有多条，用分号分隔）
        cyphers = []
        for line in result.split('\n'):
            line = line.strip()
            if line.upper().startswith('MATCH') or line.upper().startswith('CALL'):
                cyphers.append(line)
        
        return cyphers

    def generate_answer(self, question: str, kg_result: Optional[List[Dict]] = None, 
                       rag_context: Optional[str] = None, 
                       conversation_history: Optional[List[Dict]] = None,
                       intent: str = 'kg_query') -> str:
        """
        生成最终答案
        :param question: 用户问题
        :param kg_result: 知识图谱查询结果（结构化数据）
        :param rag_context: RAG 检索到的上下文文本
        :param conversation_history: 对话历史
        :param intent: 意图类型
        :return: 自然语言答案
        """
        history_text = ""
        if conversation_history:
            for turn in conversation_history[-3:]:
                history_text += f"用户: {turn.get('user', '')}\n助手: {turn.get('assistant', '')}\n"

        if intent == 'chat':
            system_prompt = """你是一个友好的智能问答助手，名字叫"小勇"。请用中文自然、友好地回答用户的问题。
如果是问候，请友好回应。如果是一般性问题，请尽力回答。回答要简洁明了。"""
            
            messages = [
                {"role": "system", "content": system_prompt},
            ]
            if history_text:
                messages.append({"role": "user", "content": f"对话历史：\n{history_text}\n\n用户：{question}"})
            else:
                messages.append({"role": "user", "content": question})
            
            return self._call_llm(messages, temperature=0.7, max_tokens=1024)

        # KG 查询或 RAG 查询
        system_prompt = """你是一个基于知识图谱和知识库的智能问答助手。请根据提供的信息，用中文回答用户的问题。

要求：
1. 只基于提供的事实信息回答，不要编造
2. 回答要简洁、准确、有条理
3. 如果信息不足，明确告知用户
4. 使用自然的语言，不要生硬地罗列数据
5. 适当使用分段和标点，让回答易读"""

        context_parts = []
        
        if kg_result:
            context_parts.append("【知识图谱查询结果】")
            for item in kg_result:
                if isinstance(item, dict):
                    formatted = "；".join([f"{k}: {v}" for k, v in item.items() if v])
                    context_parts.append(formatted)
                else:
                    context_parts.append(str(item))
        
        if rag_context:
            context_parts.append("\n【知识库检索结果】")
            context_parts.append(rag_context)

        context_str = "\n".join(context_parts) if context_parts else "（没有找到相关信息）"

        messages = [
            {"role": "system", "content": system_prompt},
        ]
        
        if history_text:
            messages.append({"role": "user", "content": f"对话历史：\n{history_text}\n\n参考信息：\n{context_str}\n\n用户问题：{question}"})
        else:
            messages.append({"role": "user", "content": f"参考信息：\n{context_str}\n\n用户问题：{question}"})

        return self._call_llm(messages, temperature=0.3, max_tokens=1024)

    def _load_embedding_model(self):
        """延迟加载本地 embedding 模型"""
        if self._embedding_model is None:
            from sentence_transformers import SentenceTransformer
            model_name = os.getenv("EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")
            print(f"正在加载 embedding 模型: {model_name}...")
            self._embedding_model = SentenceTransformer(model_name)
            print(f"Embedding 模型加载完成，向量维度: {self._embedding_model.get_sentence_embedding_dimension()}")
        return self._embedding_model

    def get_embedding(self, text: str) -> List[float]:
        """
        获取文本的向量表示
        使用本地 sentence-transformers 模型
        """
        model = self._load_embedding_model()
        embedding = model.encode(text, normalize_embeddings=True)
        return embedding.tolist()


# 单例
_llm_instance = None


def get_llm() -> LLMInterface:
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = LLMInterface()
    return _llm_instance


if __name__ == '__main__':
    # 测试
    llm = get_llm()
    
    test_questions = [
        "你好",
        "遵义会议是什么事件？",
        "四渡赤水发生在哪里？",
        "长征的历史意义是什么？",
    ]
    
    for q in test_questions:
        print(f"\n{'='*50}")
        print(f"问题: {q}")
        intent = llm.intent_recognition(q)
        print(f"意图: {intent}")
        
        if intent == 'kg_query':
            cyphers = llm.generate_cypher(q)
            print(f"Cypher: {cyphers}")
        
        answer = llm.generate_answer(q, intent=intent)
        print(f"答案: {answer}")
