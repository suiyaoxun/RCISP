#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识图谱查询代理
- 使用大模型生成 Cypher 查询
- 执行 Neo4j 查询并返回结构化结果
- 同时返回图谱可视化数据（节点+关系）
"""

import os
import re
from typing import List, Dict, Any, Optional, Tuple
from dotenv import load_dotenv
from py2neo import Graph

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env'))


class KGAgent:
    """知识图谱查询代理"""

    def __init__(self):
        self.neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.neo4j_user = os.getenv("NEO4J_USER", "neo4j")
        self.neo4j_password = os.getenv("NEO4J_PASSWORD", "zxc456123")
        
        self.g = Graph(self.neo4j_uri, auth=(self.neo4j_user, self.neo4j_password))
        
        # 节点类别映射（与 kgcontrol.py 保持一致）
        self.category_index = {
            'MajorEvent': 20, 'MinorEvent': 21, 'EventType': 22,
            'Location': 23, 'Commander': 24, 'Position': 25,
            'RedArmy': 26, 'EnemyArmy': 27, 'TimeSpan': 28
        }

    def execute_cypher(self, cypher: str) -> List[Dict[str, Any]]:
        """
        执行 Cypher 查询
        :param cypher: Cypher 语句
        :return: 查询结果列表
        """
        try:
            # 清理 Cypher 语句
            cypher = cypher.strip().rstrip(';')
            result = self.g.run(cypher).data()
            return result
        except Exception as e:
            print(f"[WARN] Cypher 执行失败: {e}")
            print(f"   Cypher: {cypher}")
            return []

    def search_entity(self, entity_name: str) -> Tuple[List[Dict], List[Dict]]:
        """
        搜索实体及其一阶关系（用于图谱可视化）
        :param entity_name: 实体名称
        :return: (nodes, links)
        """
        nodes = []
        links = []
        seen_nodes = set()
        
        # 查询所有匹配的节点及其关系
        cypher = """
            MATCH (n)-[r]-(m)
            WHERE n.name CONTAINS $name
            RETURN n.name AS n_name, labels(n)[0] AS n_label, id(n) AS n_id,
                   type(r) AS r_type, id(r) AS r_id,
                   m.name AS m_name, labels(m)[0] AS m_label, id(m) AS m_id
            LIMIT 100
        """
        
        try:
            results = self.g.run(cypher, name=entity_name).data()
            
            for row in results:
                # 添加源节点
                n_id = str(row['n_id'])
                if n_id not in seen_nodes:
                    nodes.append({
                        'id': n_id,
                        'name': row['n_name'],
                        'value': row['n_label'],
                        'symbolSize': 35,
                        'category': self.category_index.get(row['n_label'], -1),
                        'label': {'show': True}
                    })
                    seen_nodes.add(n_id)
                
                # 添加目标节点
                m_id = str(row['m_id'])
                if m_id not in seen_nodes:
                    nodes.append({
                        'id': m_id,
                        'name': row['m_name'],
                        'value': row['m_label'],
                        'symbolSize': 30,
                        'category': self.category_index.get(row['m_label'], -1),
                        'label': {'show': True}
                    })
                    seen_nodes.add(m_id)
                
                # 添加关系
                links.append({
                    'id': str(row['r_id']),
                    'source': n_id,
                    'target': m_id,
                    'value': row['r_type'],
                    'name': row['r_type']
                })
        
        except Exception as e:
            print(f"[WARN] 搜索实体失败: {e}")
        
        return nodes, links

    def get_entity_detail(self, entity_name: str, label: str = None) -> Dict[str, Any]:
        """
        获取实体详细信息（用于知识卡片）
        :param entity_name: 实体名称
        :param label: 节点标签（可选）
        :return: 实体属性字典
        """
        if label:
            cypher = f"MATCH (e:{label}) WHERE e.name CONTAINS $name RETURN e LIMIT 1"
        else:
            cypher = "MATCH (e) WHERE e.name CONTAINS $name RETURN e LIMIT 1"
        
        try:
            result = self.g.run(cypher, name=entity_name).data()
            if result:
                return dict(result[0]['e'])
        except Exception as e:
            print(f"[WARN] 获取实体详情失败: {e}")
        
        return {}

    def query(self, cyphers: List[str]) -> List[Dict[str, Any]]:
        """
        执行多条 Cypher 查询
        :param cyphers: Cypher 语句列表
        :return: 所有查询结果的合并列表
        """
        all_results = []
        for cypher in cyphers:
            results = self.execute_cypher(cypher)
            all_results.extend(results)
        return all_results


# 单例
_kg_agent_instance = None


def get_kg_agent() -> KGAgent:
    global _kg_agent_instance
    if _kg_agent_instance is None:
        _kg_agent_instance = KGAgent()
    return _kg_agent_instance


if __name__ == '__main__':
    # 测试
    agent = get_kg_agent()
    
    # 测试查询
    results = agent.execute_cypher(
        "MATCH (e:MinorEvent) WHERE e.name CONTAINS '遵义会议' "
        "RETURN e.name AS name, e.content AS content LIMIT 1"
    )
    print(f"查询结果: {results}")
    
    # 测试图谱可视化数据
    nodes, links = agent.search_entity('遵义会议')
    print(f"图谱数据: {len(nodes)} 节点, {len(links)} 关系")
