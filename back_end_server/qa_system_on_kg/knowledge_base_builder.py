#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识库构建脚本
从 Neo4j 知识图谱中提取节点属性，构建 RAG 向量索引
"""

import os
import hashlib
from typing import List, Dict, Any
from dotenv import load_dotenv
from py2neo import Graph

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env'))


class KnowledgeBaseBuilder:
    """知识库构建器"""

    def __init__(self):
        self.neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.neo4j_user = os.getenv("NEO4J_USER", "neo4j")
        self.neo4j_password = os.getenv("NEO4J_PASSWORD", "zxc456123")
        
        self.g = Graph(self.neo4j_uri, auth=(self.neo4j_user, self.neo4j_password))

    def extract_all_events(self) -> List[Dict[str, Any]]:
        """提取所有事件数据"""
        documents = []
        
        # 提取大事件
        cypher_major = """
            MATCH (s:MajorEvent)
            RETURN s.eventId AS id, s.name AS name, s.content AS content
            ORDER BY s.eventId
        """
        major_events = self.g.run(cypher_major).data()
        
        for event in major_events:
            doc_id = f"major_event_{event['id']}"
            text_parts = [f"事件名称：{event['name']}"]
            if event.get('content'):
                text_parts.append(f"事件内容：{event['content']}")
            
            documents.append({
                'id': doc_id,
                'text': '；'.join(text_parts),
                'metadata': {
                    'source': '知识图谱',
                    'type': 'MajorEvent',
                    'event_id': event['id'],
                    'name': event['name']
                }
            })
        
        # 提取小事件及其关联信息
        cypher_minor = """
            MATCH (m:MinorEvent)
            OPTIONAL MATCH (m)-[:LOCATED_AT]->(l:Location)
            OPTIONAL MATCH (m)-[:COMMANDED_BY]->(c:Commander)
            OPTIONAL MATCH (m)-[:PARTICIPATED_BY]->(t)
            OPTIONAL MATCH (m)-[:HAS_SPECIFIC_TIME]->(ts:TimeSpan)
            OPTIONAL MATCH (m)-[:IS_TYPE]->(et:EventType)
            OPTIONAL MATCH (s:MajorEvent)-[:CONTAINS]->(m)
            RETURN m.eventId AS id, m.name AS name, m.content AS content,
                   m.description AS description,
                   collect(DISTINCT l.name) AS locations,
                   collect(DISTINCT c.name) AS commanders,
                   collect(DISTINCT t.name) AS troops,
                   collect(DISTINCT ts.name) AS times,
                   collect(DISTINCT et.name) AS types,
                   collect(DISTINCT s.name) AS parent_events
            ORDER BY m.eventId
        """
        minor_events = self.g.run(cypher_minor).data()
        
        for event in minor_events:
            doc_id = f"minor_event_{event['id']}"
            text_parts = [f"事件名称：{event['name']}"]
            
            if event.get('content'):
                text_parts.append(f"事件内容：{event['content']}")
            if event.get('description'):
                text_parts.append(f"事件描述：{event['description']}")
            
            locations = [l for l in event.get('locations', []) if l]
            if locations:
                text_parts.append(f"发生地点：{'、'.join(locations)}")
            
            commanders = [c for c in event.get('commanders', []) if c]
            if commanders:
                text_parts.append(f"指挥官：{'、'.join(commanders)}")
            
            troops = [t for t in event.get('troops', []) if t]
            if troops:
                text_parts.append(f"参战部队：{'、'.join(troops)}")
            
            times = [t for t in event.get('times', []) if t]
            if times:
                text_parts.append(f"发生时间：{'、'.join(times)}")
            
            types = [t for t in event.get('types', []) if t]
            if types:
                text_parts.append(f"事件类型：{'、'.join(types)}")
            
            parents = [p for p in event.get('parent_events', []) if p]
            if parents:
                text_parts.append(f"所属大事件：{'、'.join(parents)}")
            
            documents.append({
                'id': doc_id,
                'text': '；'.join(text_parts),
                'metadata': {
                    'source': '知识图谱',
                    'type': 'MinorEvent',
                    'event_id': event['id'],
                    'name': event['name']
                }
            })
        
        return documents

    def extract_entities(self) -> List[Dict[str, Any]]:
        """提取实体数据（地点、指挥官、部队等）"""
        documents = []
        
        # 提取地点
        cypher_locations = """
            MATCH (l:Location)
            OPTIONAL MATCH (e)-[:LOCATED_AT]->(l)
            RETURN l.name AS name, collect(DISTINCT e.name) AS related_events
        """
        locations = self.g.run(cypher_locations).data()
        for loc in locations:
            if loc['name']:
                text = f"地点名称：{loc['name']}"
                related = [r for r in loc.get('related_events', []) if r]
                if related:
                    text += f"；相关事件：{'、'.join(related[:10])}"
                documents.append({
                    'id': f"location_{hashlib.md5(loc['name'].encode()).hexdigest()[:16]}",
                    'text': text,
                    'metadata': {'source': '知识图谱', 'type': 'Location', 'name': loc['name']}
                })
        
        # 提取指挥官
        cypher_commanders = """
            MATCH (c:Commander)
            OPTIONAL MATCH (c)-[:HOLDS_POSITION]->(p:Position)
            OPTIONAL MATCH (e)-[:COMMANDED_BY]->(c)
            RETURN c.name AS name, collect(DISTINCT p.name) AS positions,
                   collect(DISTINCT e.name) AS related_events
        """
        commanders = self.g.run(cypher_commanders).data()
        for cmd in commanders:
            if cmd['name']:
                text = f"指挥官姓名：{cmd['name']}"
                positions = [p for p in cmd.get('positions', []) if p]
                if positions:
                    text += f"；职务：{'、'.join(positions)}"
                related = [r for r in cmd.get('related_events', []) if r]
                if related:
                    text += f"；指挥事件：{'、'.join(related[:10])}"
                documents.append({
                    'id': f"commander_{hashlib.md5(cmd['name'].encode()).hexdigest()[:16]}",
                    'text': text,
                    'metadata': {'source': '知识图谱', 'type': 'Commander', 'name': cmd['name']}
                })
        
        return documents

    def extract_event_relations(self) -> List[Dict[str, Any]]:
        """提取事件间关系"""
        documents = []
        
        cypher_relations = """
            MATCH (m1:MinorEvent)-[r]->(m2:MinorEvent)
            WHERE type(r) IN ['FOLLOWS', 'CAUSES', 'ENABLES']
            RETURN m1.name AS source, type(r) AS relation, m2.name AS target
        """
        relations = self.g.run(cypher_relations).data()
        
        rel_names = {'FOLLOWS': '顺承', 'CAUSES': '因果', 'ENABLES': '使能'}
        for rel in relations:
            if rel['source'] and rel['target']:
                rel_name = rel_names.get(rel['relation'], rel['relation'])
                text = f"事件关系：{rel['source']} {rel_name} {rel['target']}"
                doc_id = f"relation_{hashlib.md5(text.encode()).hexdigest()[:16]}"
                documents.append({
                    'id': doc_id,
                    'text': text,
                    'metadata': {
                        'source': '知识图谱',
                        'type': 'EventRelation',
                        'relation': rel['relation']
                    }
                })
        
        return documents

    def build_all(self) -> List[Dict[str, Any]]:
        """构建完整的知识库文档列表"""
        print("正在从知识图谱提取数据...")
        
        documents = []
        
        print("  提取事件数据...")
        documents.extend(self.extract_all_events())
        
        print("  提取实体数据...")
        documents.extend(self.extract_entities())
        
        print("  提取事件关系...")
        documents.extend(self.extract_event_relations())
        
        print(f"[OK] 共提取 {len(documents)} 条知识文档")
        return documents


if __name__ == '__main__':
    builder = KnowledgeBaseBuilder()
    docs = builder.build_all()
    for doc in docs[:5]:
        print(f"\n--- {doc['id']} ---")
        print(f"文本: {doc['text'][:100]}...")
        print(f"元数据: {doc['metadata']}")
