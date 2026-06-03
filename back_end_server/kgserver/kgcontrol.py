#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
@author: ChengXin
@contact:1921134176@qq.com
@version: 1.0.0
@license: Apache Licence
@file: kgcontrol.py
@time: 2022/11/26 20:57

Modified: 增加长征事理图谱支持
"""
from py2neo import Graph

# 节点类别映射（用于ECharts category）
CATEGORY_INDEX = {
    'country': 0, 'province': 1, 'city': 2, 'district': 3, 'street': 4,
    'region': 5, 'statistics': 6, 'proxy': 7,
    '幼儿园': 8, '小学': 9, '中学': 10, '中专': 11, '大专院校': 12, '驾校': 13, '党校': 14,
    'State': 15, 'FreeState': 16,
    # 长征事理图谱的标签映射
    'MajorEvent': 20,
    'MinorEvent': 21,
    'EventType': 22,
    'Location': 23,
    'Commander': 24,
    'Position': 25,
    'RedArmy': 26,
    'EnemyArmy': 27,
    'TimeSpan': 28
}


class Kgdb:
    def __init__(self, host, username, password):
        """
        初始化 Neo4j 连接
        :param host: Neo4j地址 如 http://localhost:7474
        :param username: 用户名
        :param password: 密码
        """
        self.g = Graph(host, auth=(username, password))
        # 产品图谱（如果有单独的产品数据库）
        try:
            self.g_product = Graph(host, auth=(username, password), name='product')
        except:
            self.g_product = self.g

    def getOneNode(self, key, value, label=None):
        """
        获取单个节点（支持事理图谱）
        :param key: 属性名 如 name, eventId
        :param value: 属性值
        :param label: 节点标签（可选）
        :return: {'id': str, 'name': str, 'value': str, 'symbolSize': int, 'category': int}
        """
        if label is None:
            cypher = f"MATCH (n1) WHERE n1.{key}=$val RETURN n1.name AS name, id(n1) AS id, labels(n1)[0] AS label LIMIT 1"
        else:
            cypher = f"MATCH (n1:{label}) WHERE n1.{key}=$val RETURN n1.name AS name, id(n1) AS id, labels(n1)[0] AS label LIMIT 1"
        
        kgdata = self.g.run(cypher, val=value).data()
        if not kgdata:
            return None
        
        node_label = kgdata[0]['label']
        return {
            'id': str(kgdata[0]['id']),
            'name': kgdata[0]['name'],
            'value': node_label,  # ECharts 需要 value 字段显示标签
            'symbolSize': 35,
            'category': CATEGORY_INDEX.get(node_label, -1),
            'label': {'show': True}
        }

    def getNodeInformation(self, nodeid):
        """
        获取节点详细信息
        :param nodeid: 节点ID
        :return: dict 节点所有属性
        """
        nodeData = self.g.run(f"MATCH (n) WHERE id(n)={nodeid} RETURN n").data()
        if not nodeData:
            return {}
        
        nodeData = dict(nodeData[0]['n'])
        nodeData['id'] = nodeid
        
        # 处理地理坐标字段
        if 'center' in nodeData and isinstance(nodeData['center'], dict):
            x = nodeData['center']['coordinates'][0]
            y = nodeData['center']['coordinates'][1]
            crs = nodeData['center']['crs']['name']
            nodeData['center'] = f"X:{x},Y:{y},CRS:{crs}"
        
        return nodeData

    def getRelationshipInformation(self, relationId):
        """
        获取关系详细信息
        :param relationId: 关系ID
        :return: dict 关系所有属性
        """
        res = {'id': relationId}
        relationData = self.g.run(
            f"MATCH ()-[r]->() WHERE id(r)={relationId} RETURN r, type(r) AS type_r"
        ).data()
        
        if relationData:
            res.update(dict(relationData[0]['r']))
            res['type'] = relationData[0]['type_r']
        
        return res

    def nodeRelationshipNode(self, label, alias):
        """
        根据 label 与 name/alias 获取一阶子图（支持事理图谱）
        :param label: 节点标签
        :param alias: 节点的 name 或 alias 属性
        :return: [nodes_list, links_list]
        """
        data = []
        links = []
        
        cypher = (
            f"MATCH (n1:{label})-[r]->(n2) "
            f"WHERE n1.alias=$alias OR n1.name=$alias "
            f"RETURN n1.name AS h_name, id(n1) AS h_id, labels(n1)[0] AS h_label, "
            f"type(r) AS r_type, id(r) AS r_id, "
            f"labels(n2)[0] AS t_label, n2.name AS t_name, id(n2) AS t_id"
        )
        
        kgdata = self.g.run(cypher, alias=alias).data()
        
        if not kgdata:
            return [data, links]
        
        # 添加头节点
        data.append({
            'id': str(kgdata[0]['h_id']),
            'name': kgdata[0]['h_name'],
            'value': kgdata[0]['h_label'],
            'symbolSize': 35,
            'category': CATEGORY_INDEX.get(kgdata[0]['h_label'], -1),
            'label': {'show': True}
        })
        
        # 添加尾节点和关系
        seen_nodes = {str(kgdata[0]['h_id'])}
        for value in kgdata:
            t_id_str = str(value['t_id'])
            if t_id_str not in seen_nodes:
                data.append({
                    'id': t_id_str,
                    'name': value['t_name'],
                    'value': value['t_label'],
                    'symbolSize': 30,
                    'category': CATEGORY_INDEX.get(value['t_label'], -1),
                    'label': {'show': True}
                })
                seen_nodes.add(t_id_str)
            
            links.append({
                'id': str(value['r_id']),
                'source': str(value['h_id']),
                'target': t_id_str,
                'value': value['r_type'],
                'name': value['r_type']
            })
        
        return [data, links]

    def nodeReNodeId(self, id):
        """
        根据节点ID查询下一级节点与关系（展开子图）
        :param id: 节点ID
        :return: [nodes_list, links_list]
        """
        data = []
        links = []
        
        cypher = (
            f"MATCH (n1)-[r]->(n2) WHERE id(n1)={id} "
            f"RETURN n1.name AS name1, n1.data AS data1, labels(n1)[0] AS label1, "
            f"type(r) AS r_type, id(r) AS r_id, r.name AS r_name, "
            f"labels(n2)[0] AS label2, n2.name AS name2, n2.data AS data2, "
            f"id(n1) AS id_head, id(n2) AS id_tail"
        )
        
        kgdata = self.g.run(cypher).data()
        
        if not kgdata:
            return [data, links]
        
        # 添加头节点
        if kgdata[0]['name1']:
            data.append({
                'id': str(kgdata[0]['id_head']),
                'name': kgdata[0]['name1'],
                'value': kgdata[0]['label1'],
                'symbolSize': 35,
                'category': CATEGORY_INDEX.get(kgdata[0]['label1'], -1),
                'label': {'show': True}
            })
        else:
            data.append({
                'id': str(kgdata[0]['id_head']),
                'name': str(round(kgdata[0]['data1'], 2)),
                'value': kgdata[0]['label1'],
                'symbolSize': 35,
                'category': CATEGORY_INDEX.get(kgdata[0]['label1'], -1),
                'label': {'show': True}
            })
        
        # 添加尾节点和关系
        seen_nodes = {str(kgdata[0]['id_head'])}
        for value in kgdata:
            t_id_str = str(value['id_tail'])
            
            # 节点名称处理
            if value['name2']:
                if value['data2'] is not None:
                    node_name = str(round(value['data2'], 2))
                else:
                    node_name = value['name2']
            else:
                node_name = str(round(value['data2'], 2)) if value['data2'] else 'Unknown'
            
            if t_id_str not in seen_nodes:
                data.append({
                    'id': t_id_str,
                    'name': node_name,
                    'value': value['label2'],
                    'symbolSize': 30,
                    'category': CATEGORY_INDEX.get(value['label2'], -1),
                    'label': {'show': True}
                })
                seen_nodes.add(t_id_str)
            
            # 关系类型处理
            rel_name = value['r_name'] if value['r_name'] else value['r_type']
            
            links.append({
                'id': str(value['r_id']),
                'source': str(value['id_head']),
                'target': t_id_str,
                'value': rel_name,
                'name': rel_name
            })
        
        return [data, links]

    def nodeReNodeAlias(self, label, alias):
        """
        根据 label 和 alias/name 查询子图（用于智能问答）
        :param label: 节点标签
        :param alias: name 或 alias 值
        :return: [nodes_list, links_list]
        """
        return self.nodeRelationshipNode(label, alias)

    def nodeReNodeName(self, name):
        """
        根据 name 模糊查询数据
        :param name: 节点名称（模糊匹配）
        :return: [nodes_list, links_list]
        """
        data = []
        links = []
        
        cypher = (
            f"MATCH (n1)-[r]->(n2) WHERE n1.name CONTAINS $name "
            f"RETURN n1.name AS name1, labels(n1)[0] AS label1, "
            f"type(r) AS r_type, id(r) AS r_id, "
            f"labels(n2)[0] AS label2, n2.name AS name2, "
            f"id(n1) AS id_head, id(n2) AS id_tail "
            f"LIMIT 50"
        )
        
        kgdata = self.g.run(cypher, name=name).data()
        
        if not kgdata:
            return [data, links]
        
        # 添加头节点
        data.append({
            'id': str(kgdata[0]['id_head']),
            'name': kgdata[0]['name1'],
            'value': kgdata[0]['label1'],
            'symbolSize': 35,
            'category': CATEGORY_INDEX.get(kgdata[0]['label1'], -1),
            'label': {'show': True}
        })
        
        seen_nodes = {str(kgdata[0]['id_head'])}
        for value in kgdata:
            t_id_str = str(value['id_tail'])
            if value['name2'] and t_id_str not in seen_nodes:
                data.append({
                    'id': t_id_str,
                    'name': value['name2'],
                    'value': value['label2'],
                    'symbolSize': 30,
                    'category': CATEGORY_INDEX.get(value['label2'], -1),
                    'label': {'show': True}
                })
                seen_nodes.add(t_id_str)
                
                links.append({
                    'id': str(value['r_id']),
                    'source': str(value['id_head']),
                    'target': t_id_str,
                    'value': value['r_type'],
                    'name': value['r_type']
                })
        
        return [data, links]

    def runCypher(self, cypher):
        """
        执行自定义 Cypher 语句
        :param cypher: Cypher 查询语句
        :return: {'msg': 200} 或 {'msg': 401}
        """
        try:
            self.g.run(cypher)
            return {'msg': 200}
        except Exception as e:
            print(f"Cypher 执行失败: {e}")
            return {'msg': 401}

    def addNode(self, label, attribute):
        """
        创建节点
        :param label: 节点标签
        :param attribute: 属性字符串 如 "name:'张三', age:25"
        :return: 节点信息字典
        """
        try:
            cypher = f"CREATE (n1:{label} {{{attribute}}}) RETURN n1.name AS name, id(n1) AS id, labels(n1)[0] AS label"
            kgdata = self.g.run(cypher).data()
            return {
                'id': str(kgdata[0]['id']),
                'name': kgdata[0]['name'],
                'value': kgdata[0]['label'],
                'symbolSize': 30,
                'category': CATEGORY_INDEX.get(kgdata[0]['label'], -1),
                'label': {'show': True},
                'msg': 200
            }
        except Exception as e:
            print(f"创建节点失败: {e}")
            return {'msg': 401}

    def setNode(self, id, attribute):
        """
        修改节点属性
        :param id: 节点ID
        :param attribute: 属性字符串
        :return: 节点信息字典
        """
        try:
            cypher = f"MATCH (n1) WHERE id(n1)={id} SET n1+={{{attribute}}} RETURN n1.name AS name, id(n1) AS id, labels(n1)[0] AS label"
            kgdata = self.g.run(cypher).data()
            return {
                'id': str(kgdata[0]['id']),
                'name': kgdata[0]['name'],
                'value': kgdata[0]['label'],
                'symbolSize': 30,
                'category': CATEGORY_INDEX.get(kgdata[0]['label'], -1),
                'label': {'show': True},
                'msg': 200
            }
        except Exception as e:
            print(f"修改节点失败: {e}")
            return {'msg': 401}

    def delNode(self, id):
        """
        删除节点（必须先删除所有关系）
        :param id: 节点ID
        :return: {'msg': 200} 或 {'msg': 401}
        """
        try:
            kgdata = self.g.run(f"MATCH (n1) WHERE id(n1)={id} RETURN n1").data()
            if kgdata:
                self.g.run(f"MATCH (n1) WHERE id(n1)={id} DETACH DELETE n1")
                return {'msg': 200}
            else:
                return {'msg': 401}
        except Exception as e:
            print(f"删除节点失败: {e}")
            return {'msg': 401}

    def matchNode(self, label, attribute):
        """
        查询节点
        :param label: 节点标签
        :param attribute: 属性条件字符串
        :return: [nodes_list, message]
        """
        data = []
        if attribute is None:
            attribute = ''
        
        try:
            cypher = f"MATCH (n1:{label} {{{attribute}}}) RETURN n1.name AS name, n1.data AS data, id(n1) AS id, labels(n1)[0] AS label"
            kgdata = self.g.run(cypher).data()
            
            for value in kgdata:
                if value['name']:
                    node_name = value['name']
                elif value['data'] is not None:
                    node_name = str(round(value['data'], 2))
                else:
                    node_name = 'Unknown'
                
                data.append({
                    'id': str(value['id']),
                    'name': node_name,
                    'value': value['label'],
                    'symbolSize': 30,
                    'category': CATEGORY_INDEX.get(value['label'], -1),
                    'label': {'show': True}
                })
            
            msg = f"成功查询{len(kgdata)}个节点"
            return [data, msg]
        except Exception as e:
            print(f"查询节点失败: {e}")
            msg = "查询失败"
            return [data, msg]

    def addedge(self, hid, tid, rtype, attribute):
        """
        添加关系
        :param hid: 头节点ID
        :param tid: 尾节点ID
        :param rtype: 关系类型
        :param attribute: 关系属性字符串
        :return: {'msg': 200} 或 {'msg': 401}
        """
        try:
            if attribute:
                cypher = f"MATCH (n1),(n2) WHERE id(n1)={hid} AND id(n2)={tid} CREATE (n1)-[r:{rtype} {{{attribute}}}]->(n2)"
            else:
                cypher = f"MATCH (n1),(n2) WHERE id(n1)={hid} AND id(n2)={tid} CREATE (n1)-[r:{rtype}]->(n2)"
            
            self.g.run(cypher)
            return {'msg': 200}
        except Exception as e:
            print(f"创建关系失败: {e}")
            return {'msg': 401}

    def setEdge(self, id, attribute):
        """
        修改关系属性
        :param id: 关系ID
        :param attribute: 属性字符串
        :return: {'id': head_node_id, 'msg': 200} 或 {'msg': 401}
        """
        try:
            cypher = f"MATCH (n1)-[r]->(n2) WHERE id(r)={id} SET r+={{{attribute}}} RETURN id(n1) AS hid"
            kgdata = self.g.run(cypher).data()
            return {'id': str(kgdata[0]['hid']), 'msg': 200}
        except Exception as e:
            print(f"修改关系失败: {e}")
            return {'msg': 401}

    def delEdge(self, id):
        """
        删除关系
        :param id: 关系ID
        :return: {'msg': 200} 或 {'msg': 401}
        """
        try:
            kgdata = self.g.run(f"MATCH ()-[r]->() WHERE id(r)={id} RETURN r").data()
            if kgdata:
                self.g.run(f"MATCH ()-[r]->() WHERE id(r)={id} DELETE r")
                return {'msg': 200}
            else:
                return {'msg': 401}
        except Exception as e:
            print(f"删除关系失败: {e}")
            return {'msg': 401}

    def matchEdge(self, rtype, attribute):
        """
        查询关系
        :param rtype: 关系类型
        :param attribute: 属性条件字符串
        :return: [nodes_list, links_list, message]
        """
        data = []
        links = []
        dataSet = set()
        linksSet = set()
        
        if attribute is None:
            attribute = ''
        
        try:
            cypher = (
                f"MATCH (n1)-[r:{rtype} {{{attribute}}}]->(n2) "
                f"RETURN n1.name AS name1, labels(n1)[0] AS label1, id(n1) AS id_head, "
                f"type(r) AS r_type, id(r) AS r_id, "
                f"n2.name AS name2, labels(n2)[0] AS label2, id(n2) AS id_tail"
            )
            
            kgdata = self.g.run(cypher).data()
            
            for value in kgdata:
                # 添加头节点
                id_head_str = str(value['id_head'])
                if id_head_str not in dataSet:
                    data.append({
                        'id': id_head_str,
                        'name': value['name1'],
                        'value': value['label1'],
                        'symbolSize': 30,
                        'category': CATEGORY_INDEX.get(value['label1'], -1),
                        'label': {'show': True}
                    })
                    dataSet.add(id_head_str)
                
                # 添加尾节点
                id_tail_str = str(value['id_tail'])
                if id_tail_str not in dataSet:
                    data.append({
                        'id': id_tail_str,
                        'name': value['name2'],
                        'value': value['label2'],
                        'symbolSize': 30,
                        'category': CATEGORY_INDEX.get(value['label2'], -1),
                        'label': {'show': True}
                    })
                    dataSet.add(id_tail_str)
                
                # 添加关系
                r_id_str = str(value['r_id'])
                if r_id_str not in linksSet:
                    links.append({
                        'id': r_id_str,
                        'source': id_head_str,
                        'target': id_tail_str,
                        'value': value['r_type'],
                        'name': value['r_type']
                    })
                    linksSet.add(r_id_str)
            
            msg = f"成功查询{len(kgdata)}条关系"
            return [data, links, msg]
        except Exception as e:
            print(f"查询关系失败: {e}")
            msg = "查询失败"
            return [data, links, msg]

    def matchEdgeNode(self, hlabel, hwhereAttribute, tlabel, twhereAttribute, rtype, rwhereAttribute):
        """
        联合查询（头节点+关系+尾节点）
        :return: [nodes_list, links_list, message]
        """
        data = []
        links = []
        dataSet = set()
        linksSet = set()
        
        # 构建查询条件
        h_cond = f":{hlabel}" if hlabel else ""
        t_cond = f":{tlabel}" if tlabel else ""
        r_cond = f":{rtype}" if rtype else ""
        
        h_where = f"{{{hwhereAttribute}}}" if hwhereAttribute else ""
        t_where = f"{{{twhereAttribute}}}" if twhereAttribute else ""
        r_where = f"{{{rwhereAttribute}}}" if rwhereAttribute else ""
        
        try:
            cypher = (
                f"MATCH (n1{h_cond} {h_where})-[r{r_cond} {r_where}]->(n2{t_cond} {t_where}) "
                f"RETURN n1.name AS name1, labels(n1)[0] AS label1, id(n1) AS id_head, "
                f"type(r) AS r_type, id(r) AS r_id, "
                f"n2.name AS name2, labels(n2)[0] AS label2, id(n2) AS id_tail "
                f"LIMIT 100"
            )
            
            kgdata = self.g.run(cypher).data()
            
            for value in kgdata:
                # 添加头节点
                id_head_str = str(value['id_head'])
                if id_head_str not in dataSet:
                    data.append({
                        'id': id_head_str,
                        'name': value['name1'],
                        'value': value['label1'],
                        'symbolSize': 30,
                        'category': CATEGORY_INDEX.get(value['label1'], -1),
                        'label': {'show': True}
                    })
                    dataSet.add(id_head_str)
                
                # 添加尾节点
                id_tail_str = str(value['id_tail'])
                if id_tail_str not in dataSet:
                    data.append({
                        'id': id_tail_str,
                        'name': value['name2'],
                        'value': value['label2'],
                        'symbolSize': 30,
                        'category': CATEGORY_INDEX.get(value['label2'], -1),
                        'label': {'show': True}
                    })
                    dataSet.add(id_tail_str)
                
                # 添加关系
                r_id_str = str(value['r_id'])
                if r_id_str not in linksSet:
                    links.append({
                        'id': r_id_str,
                        'source': id_head_str,
                        'target': id_tail_str,
                        'value': value['r_type'],
                        'name': value['r_type']
                    })
                    linksSet.add(r_id_str)
            
            msg = f"成功查询{len(kgdata)}条结果"
            return [data, links, msg]
        except Exception as e:
            print(f"联合查询失败: {e}")
            msg = "查询失败"
            return [data, links, msg]

    # ==================== 长征事理图谱专用方法 ====================

    def search_event_by_name(self, event_name, label='MinorEvent'):
        """
        根据事件名称查询事件详情（用于智能问答知识卡片）
        :param event_name: 事件名称
        :param label: 节点标签 默认 MinorEvent
        :return: dict 事件属性
        """
        try:
            cypher = f"MATCH (e:{label}) WHERE e.name CONTAINS $name RETURN e LIMIT 1"
            result = self.g.run(cypher, name=event_name).data()
            if result:
                return dict(result[0]['e'])
            return {}
        except Exception as e:
            print(f"查询事件失败: {e}")
            return {}

    def load_xlsx(self, file_type, data):
        """
        从 Excel/CSV 批量导入数据到图谱
        :param file_type: 文件类型标识
        :param data: 数据列表（字典格式）
        :return: 导入的节点列表
        """
        # 这里需要根据具体的数据格式实现
        # 暂时返回空，需要根据实际需求补充
        return []

    def getLocationName(self, nodeId):
        """
        获取节点的地名（兼容旧接口）
        :param nodeId: 节点ID
        :return: 地名字符串
        """
        try:
            result = self.g.run(f"MATCH (n) WHERE id(n)={nodeId} RETURN n.name AS name").data()
            if result:
                return result[0]['name']
            return ''
        except:
            return ''


if __name__ == "__main__":
    # 测试代码
    kgdb = Kgdb("http://localhost:7474", "neo4j", "zxc456123")
    
    # 测试查询长征事理图谱
    print("=== 测试查询大事件 ===")
    result = kgdb.getOneNode('name', '遵义会议', 'MajorEvent')
    print(result)
    
    print("\n=== 测试初始化图谱 ===")
    data, links = kgdb.nodeRelationshipNode('MajorEvent', '遵义会议')
    print(f"节点数: {len(data)}, 关系数: {len(links)}")
    print('测试完成')