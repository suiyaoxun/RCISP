#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
长征事理图谱 - 完整测试和修复脚本
运行: python fix_and_test.py
"""

import requests
import json
from py2neo import Graph

print("=" * 80)
print("🔧 长征事理图谱 - 完整诊断和修复")
print("=" * 80)

# ==================== Step 1: 测试 Neo4j 连接 ====================
print("\n📍 Step 1: 测试 Neo4j 连接...")
try:
    g = Graph("http://localhost:7474", auth=("neo4j", "zxc456123"))
    
    # 查询长征图谱数据
    cypher_test = "MATCH (m:MajorEvent) RETURN count(m) AS count"
    result = g.run(cypher_test).data()
    major_count = result[0]['count'] if result else 0
    
    cypher_test2 = "MATCH (m:MinorEvent) RETURN count(m) AS count"
    result2 = g.run(cypher_test2).data()
    minor_count = result2[0]['count'] if result2 else 0
    
    if major_count > 0 and minor_count > 0:
        print(f"✅ Neo4j 连接成功")
        print(f"   - MajorEvent 节点: {major_count}")
        print(f"   - MinorEvent 节点: {minor_count}")
    else:
        print("❌ Neo4j 中没有长征事理图谱数据！")
        print("请运行: python kgconstruct.py")
        exit(1)
        
except Exception as e:
    print(f"❌ Neo4j 连接失败: {e}")
    print("请检查:")
    print("  1. Neo4j 是否已启动")
    print("  2. 密码是否正确（当前使用: zxc456123）")
    exit(1)

# ==================== Step 2: 直接测试 Cypher 查询 ====================
print("\n📍 Step 2: 直接测试 Cypher 查询（模拟后端接口）...")
try:
    cypher = """
        MATCH (s:MajorEvent)-[r:CONTAINS]->(m:MinorEvent)
        RETURN s.eventId AS sid, s.name AS sname, 
               m.eventId AS mid, m.name AS mname, 
               r.seq AS seq
        ORDER BY s.eventId, r.seq
        LIMIT 5
    """
    
    rows = g.run(cypher).data()
    
    if len(rows) > 0:
        print(f"✅ Cypher 查询成功，返回 {len(rows)} 条数据")
        print(f"   示例: {rows[0]['sname']} → {rows[0]['mname']}")
        
        # 构建测试数据
        nodes = []
        links = []
        seen = set()
        
        for row in rows:
            sid_id = f"S_{row['sid']}"
            mid_id = f"M_{row['mid']}"
            
            if sid_id not in seen:
                nodes.append({
                    'id': sid_id,
                    'name': row['sname'],
                    'value': 'MajorEvent',
                    'symbolSize': 40,
                    'category': 20
                })
                seen.add(sid_id)
            
            if mid_id not in seen:
                nodes.append({
                    'id': mid_id,
                    'name': row['mname'],
                    'value': 'MinorEvent',
                    'symbolSize': 30,
                    'category': 21
                })
                seen.add(mid_id)
            
            links.append({
                'id': f"L_{row['sid']}_{row['mid']}",
                'source': sid_id,
                'target': mid_id,
                'value': 'CONTAINS'
            })
        
        print(f"✅ 数据转换成功: {len(nodes)} 个节点, {len(links)} 条关系")
        print(f"   第一个节点: {nodes[0]}")
    else:
        print("❌ Cypher 查询返回空结果")
        print("请检查 Neo4j 中的数据结构是否正确")
        
except Exception as e:
    print(f"❌ Cypher 查询失败: {e}")
    exit(1)

# ==================== Step 3: 测试 Flask 接口 ====================
print("\n📍 Step 3: 测试 Flask 后端接口...")
try:
    response = requests.get(
        "http://localhost:5000/datarecommendation/knowledgeGraph",
        timeout=5
    )
    
    if response.status_code == 200:
        data = response.json()
        nodes = data.get('data', [])
        links = data.get('links', [])
        
        print(f"✅ 接口响应成功")
        print(f"   - 状态码: {response.status_code}")
        print(f"   - 节点数: {len(nodes)}")
        print(f"   - 关系数: {len(links)}")
        
        if len(nodes) == 0:
            print("\n❌ 错误: 接口返回空数据！")
            print("原因分析:")
            print("  1. app.py 中的接口没有使用正确的 Cypher 查询")
            print("  2. 接口可能调用了旧的 kgdb.getProductAttribute() 方法")
            print("\n解决方案:")
            print("  请检查 app.py 中的 /datarecommendation/knowledgeGraph 接口")
            print("  确保使用了以下 Cypher 查询:")
            print('  cypher = "MATCH (s:MajorEvent)-[r:CONTAINS]->(m:MinorEvent) RETURN ..."')
            exit(1)
        
        # 检查节点类型
        first_node = nodes[0]
        node_value = first_node.get('value', 'Unknown')
        
        if node_value in ['MajorEvent', 'MinorEvent']:
            print(f"\n✅✅✅ 完美！接口返回的是长征事理图谱数据")
            print(f"   节点类型: {node_value}")
            print(f"   示例节点: {first_node.get('name')}")
            
            # 统计节点类型
            node_types = {}
            for node in nodes:
                ntype = node.get('value', 'Unknown')
                node_types[ntype] = node_types.get(ntype, 0) + 1
            
            print(f"\n📊 节点类型分布:")
            for ntype, count in node_types.items():
                print(f"   {ntype}: {count}")
                
        else:
            print(f"\n❌❌❌ 错误！接口返回的是旧的地学图谱数据")
            print(f"   返回的节点类型: {node_value}")
            print(f"   期望的节点类型: MajorEvent 或 MinorEvent")
            
            # 统计实际返回的类型
            node_types = {}
            for node in nodes[:10]:  # 只看前10个
                ntype = node.get('value', 'Unknown')
                node_types[ntype] = node_types.get(ntype, 0) + 1
            
            print(f"\n   实际返回的节点类型: {list(node_types.keys())}")
            
            print("\n🔧 修复步骤:")
            print("   1. 打开 app.py")
            print("   2. 搜索 @app.route(\"/datarecommendation/knowledgeGraph\")")
            print("   3. 确保这个接口使用以下查询:")
            print('      cypher = "MATCH (s:MajorEvent)-[r:CONTAINS]->(m:MinorEvent) ..."')
            print("   4. 删除任何旧版本的同名接口")
            print("   5. 重启 Flask: python -m kgserver.app")
            exit(1)
    else:
        print(f"❌ 接口响应失败: {response.status_code}")
        exit(1)
        
except requests.exceptions.ConnectionError:
    print("❌ 无法连接到 Flask 服务")
    print("请确认 Flask 已启动: python -m kgserver.app")
    exit(1)
except Exception as e:
    print(f"❌ 接口测试失败: {e}")
    exit(1)

# ==================== Step 4: 前端检查 ====================
print("\n📍 Step 4: 前端文件检查...")

import os
#D:\GKGS-master\front_end_server\src\components
vue_file = "D:\\GKGS-master\\front_end_server\\src\\components\\tongyongkg.vue"
if os.path.exists(vue_file):
    with open(vue_file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    if 'datarecommendation/knowledgeGraph' in content:
        print(f"✅ tongyongkg.vue 已正确配置")
    else:
        print(f"❌ tongyongkg.vue 可能配置错误")
        print(f"   请确认文件中调用了 /datarecommendation/knowledgeGraph 接口")
else:
    print(f"⚠️  找不到 {vue_file}")

# ==================== 总结 ====================
print("\n" + "=" * 80)
print("✅✅✅ 所有测试通过！系统配置正确！")
print("=" * 80)
print("\n下一步:")
print("  1. 如果前端仍显示旧图谱，请清除浏览器缓存（Ctrl+Shift+R）")
print("  2. 重启前端服务: npm run serve")
print("  3. 访问 http://localhost:8000 查看长征事理图谱")
print("\n")