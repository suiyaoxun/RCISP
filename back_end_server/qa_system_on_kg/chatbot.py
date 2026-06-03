#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
问答系统主流程（重写版）
使用知识图谱 + RAG + 大模型实现智能问答

流程：
1. 意图识别（大模型判断：KG查询 / RAG检索 / 闲聊）
2. KG查询路径：大模型生成Cypher → 执行Neo4j → 返回结构化数据
3. RAG检索路径：向量检索 → 返回相关文档片段
4. 大模型生成答案：融合KG结果/RAG上下文/对话历史
5. 返回前端：答案文本 + 图谱可视化数据 + 知识卡片
"""

import os
import sys
from typing import List, Dict, Any, Optional, Tuple

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from qa_system_on_kg.llm_interface import get_llm
from qa_system_on_kg.rag_retriever import get_retriever
from qa_system_on_kg.kg_agent import get_kg_agent


class ChatBotGraph:
    """智能问答系统主类"""

    def __init__(self, host=None, username=None, password=None):
        """
        初始化问答系统
        :param host: Neo4j 地址（兼容旧接口，实际从 .env 读取）
        :param username: Neo4j 用户名（兼容旧接口）
        :param password: Neo4j 密码（兼容旧接口）
        """
        # 初始化各模块
        self.llm = get_llm()
        self.kg_agent = get_kg_agent()
        
        # RAG 检索器（需要先设置 embedding 函数）
        self.retriever = get_retriever(embedding_function=self.llm.get_embedding)
        
        # 对话历史
        self.conversation_history: List[Dict[str, str]] = []

    def chat_main(self, sent: str) -> Tuple[Dict[str, Any], str]:
        """
        问答主流程
        :param sent: 用户输入的问题
        :return: (entities_dict, answer_text)
        """
        if not sent or not sent.strip():
            return {}, "请输入您的问题。"
        
        try:
            # Step 1: 意图识别
            intent = self.llm.intent_recognition(sent, self.conversation_history)
            print(f"[Intent] 意图识别: {intent}")
            
            kg_result = None
            rag_context = None
            entities = {}
            
            if intent == 'kg_query':
                # Step 2a: KG 查询路径
                entities, kg_result = self._handle_kg_query(sent)

            elif intent == 'rag_query':
                # Step 2b: RAG 检索路径（知识库为空时回退到 KG 查询）
                if self.retriever.count() == 0:
                    print("[INFO] RAG 知识库为空，自动回退到 KG 查询")
                    entities, kg_result = self._handle_kg_query(sent)
                    if kg_result:
                        intent = 'kg_query'
                    else:
                        rag_context = self._handle_rag_query(sent)
                else:
                    rag_context = self._handle_rag_query(sent)

            else:
                # Step 2c: 闲聊路径
                pass  # 直接由大模型生成答案
            
            # Step 3: 生成答案
            answer = self.llm.generate_answer(
                question=sent,
                kg_result=kg_result,
                rag_context=rag_context,
                conversation_history=self.conversation_history,
                intent=intent
            )
            
            # Step 4: 更新对话历史
            self.conversation_history.append({
                'user': sent,
                'assistant': answer
            })
            
            # 保持对话历史在最近10轮
            if len(self.conversation_history) > 10:
                self.conversation_history = self.conversation_history[-10:]
            
            return entities, answer
            
        except Exception as e:
            print(f"[ERROR] 问答系统错误: {e}")
            import traceback
            traceback.print_exc()
            return {}, f"抱歉，系统处理时出现错误：{str(e)}"

    def _handle_kg_query(self, question: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """
        处理知识图谱查询
        :return: (entities_dict, kg_query_results)
        """
        # 1. 大模型生成 Cypher
        cyphers = self.llm.generate_cypher(question)
        
        if not cyphers:
            print("[WARN] 大模型未能生成 Cypher 查询")
            return {}, []
        
        print(f"[Cypher] 生成的 Cypher: {cyphers}")
        
        # 2. 执行 Cypher 查询
        kg_result = self.kg_agent.query(cyphers)
        print(f"[KG] 查询结果: {len(kg_result)} 条")
        
        # 3. 提取实体名称（用于图谱可视化和知识卡片）
        entities = self._extract_entities(question, kg_result)
        
        return entities, kg_result

    def _handle_rag_query(self, question: str) -> str:
        """
        处理 RAG 检索
        :return: 上下文文本
        """
        if self.retriever.count() == 0:
            print("[WARN] RAG 知识库为空，跳过检索")
            return ""
        
        context = self.retriever.get_context(question, top_k=3)
        print(f"[RAG] 检索到 {len(context)} 字符上下文")
        return context

    def _extract_entities(self, question: str, kg_result: List[Dict]) -> Dict[str, Any]:
        """
        从问题和查询结果中提取实体（用于图谱可视化）
        :return: {entity_name: [label]}
        """
        entities = {}
        
        # 从查询结果中提取实体
        if kg_result:
            for row in kg_result:
                if isinstance(row, dict):
                    for key, value in row.items():
                        if value and isinstance(value, str) and len(value) < 50:
                            # 跳过纯属性字段
                            if key in ['content', 'description', 'eventId']:
                                continue
                            entities[value] = ['entity']
        
        # 如果没提取到，从问题中尝试提取
        if not entities:
            # 常见的长征事件关键词
            event_keywords = [
                '遵义会议', '四渡赤水', '飞夺泸定桥', '强渡大渡河',
                '湘江战役', '娄山关战斗', '会宁会师', '吴起镇会师',
                '巧渡金沙江', '长征', '腊子口战役', '直罗镇战役',
                '包座战役', '嘉陵江战役', '土城战役', '鲁班场战斗'
            ]
            for kw in event_keywords:
                if kw in question:
                    entities[kw] = ['longmarch_event']
                    break
        
        return entities

    def get_graph_data(self, entities: Dict[str, Any]) -> Tuple[List[Dict], List[Dict], Dict, List]:
        """
        获取图谱可视化数据和知识卡片数据
        :param entities: 实体字典
        :return: (nodes, links, card_data, card_columns)
        """
        nodes = []
        links = []
        card_data = {}
        card_columns = []
        
        if not entities:
            return nodes, links, card_data, card_columns
        
        # 获取图谱可视化数据
        for entity_name in entities:
            try:
                entity_nodes, entity_links = self.kg_agent.search_entity(entity_name)
                nodes.extend(entity_nodes)
                links.extend(entity_links)
            except Exception as e:
                print(f"[WARN] 获取图谱数据失败: {entity_name} - {e}")
        
        # 获取知识卡片数据
        try:
            entity_name = list(entities.keys())[0]
            detail = self.kg_agent.get_entity_detail(entity_name)
            if detail:
                field_names = {
                    'name': '事件名称', 'eventId': '事件编号',
                    'content': '事件内容', 'commander': '指挥官',
                    'location': '地点', 'troops': '参战部队',
                    'description': '事件描述', 'date': '日期'
                }
                for key, value in detail.items():
                    if key in field_names and value:
                        card_data[key] = value
                        card_columns.append({'label': field_names[key], 'prop': key})
        except Exception as e:
            print(f"[WARN] 获取知识卡片失败: {e}")
        
        return nodes, links, card_data, card_columns

    def clear_history(self):
        """清空对话历史"""
        self.conversation_history = []


if __name__ == '__main__':
    # 测试
    bot = ChatBotGraph()
    
    test_questions = [
        "你好",
        "遵义会议是什么事件？",
        "四渡赤水发生在哪里？",
        "湘江战役的指挥官是谁？",
        "长征的历史意义是什么？",
        "谢谢"
    ]
    
    for q in test_questions:
        print(f"\n{'='*60}")
        print(f"用户: {q}")
        entities, answer = bot.chat_main(q)
        print(f"小勇: {answer}")
        if entities:
            print(f"实体: {entities}")
