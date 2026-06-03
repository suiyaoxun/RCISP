import pandas as pd
from py2neo import Graph

# ====== 配置 Neo4j 连接 ======
graph = Graph("http://localhost:7474", auth=("neo4j", "zxc456123"))

print("🚀 开始构建长征事理图谱（修复版）...")

# ====== 1. 加载数据 ======
df_events = pd.read_csv(r"D:\GKGS-master\back_end_server\tableprocess\长征\大小事件总表.csv", dtype=str)
df_events.columns = df_events.columns.str.replace(r'\s+', '', regex=True)

df_relations = pd.read_csv(r"D:\GKGS-master\back_end_server\tableprocess\长征\大小事件间关系（ID表示）.csv", dtype=str)
df_relations.columns = df_relations.columns.str.strip()

df_persons = pd.read_csv(r"D:\GKGS-master\back_end_server\tableprocess\长征\人物职务对照表.csv", dtype=str)
df_persons.columns = df_persons.columns.str.strip()



# ====== 2. 【核心修复】前向填充大事件ID ======
# 问题根源：原始CSV中，同一大事件下的第2、3...个小事件行，
# 大事件标识（SEventID）和大事件（MajorEvent）列为空（NaN）。
# 原代码用 df[df['大事件标识（SEventID）'] == s_id] 过滤，
# 只能匹配到每个大事件的【第一行】，导致一个大事件只关联到一个小事件！
# 修复：用 ffill() 将大事件信息向下填充到所有空行。
df_events['大事件标识（SEventID）'] = df_events['大事件标识（SEventID）'].ffill()
df_events['大事件（MajorEvent）'] = df_events['大事件（MajorEvent）'].ffill()
df_events['时间区间（TimeSpan）'] = df_events['时间区间（TimeSpan）'].ffill()
df_events['大事件编号'] = df_events['大事件编号'].ffill()
df_events = df_events.fillna("")

print(f"📊 填充后：{len(df_events)} 行，其中小事件 {df_events['小事件标识（MEventID）'].nunique()} 个，大事件 {df_events['大事件标识（SEventID）'].nunique()} 个")

# ====== 3. 清空旧数据 ======
print("🗑️  清空旧图谱数据...")
graph.run("MATCH (n) DETACH DELETE n")

# ====== 4. 构建大事件节点 ======
print("🏗️  构建大事件节点（MajorEvent）...")
df_major = df_events[['大事件标识（SEventID）', '大事件（MajorEvent）', '时间区间（TimeSpan）', '大事件编号']].drop_duplicates(subset='大事件标识（SEventID）')

for _, row in df_major.iterrows():
    graph.run("""
        MERGE (s:MajorEvent {eventId: $sid})
        SET s.name = $name, s.timeSpan = $time, s.seq = toInteger($seq)
    """, sid=row['大事件标识（SEventID）'],
        name=row['大事件（MajorEvent）'],
        time=row['时间区间（TimeSpan）'],
        seq=row['大事件编号'])

print(f"   ✅ 创建 {len(df_major)} 个大事件节点")

# ====== 5. 构建小事件节点 ======
print("🏗️  构建小事件节点（MinorEvent）...")
count_minor = 0
for _, row in df_events.iterrows():
    mid = row['小事件标识（MEventID）'].strip()
    if not mid:
        continue
    graph.run("""
        MERGE (m:MinorEvent {eventId: $mid})
        SET m.name      = $name,
            m.time      = $time,
            m.redArmy   = $red,
            m.enemy     = $enemy,
            m.commander = $cmd,
            m.location  = $loc,
            m.eventType = $etype,
            m.content   = $content
    """, mid=mid,
        name=row.get('小事件（MinorEvent）', ''),
        time=row.get('时间区间', ''),
        red=row.get('红军（RedArmy）', ''),
        enemy=row.get('敌军（EnemyArmy）', ''),
        cmd=row.get('指挥官（Commander）', ''),
        loc=row.get('地理位置（Location）', ''),
        etype=row.get('事件类型（EventType）', ''),
        content=row.get('原始记载（事件内容）（EventContent）', ''))
    count_minor += 1

print(f"   ✅ 创建 {count_minor} 个小事件节点")

# ====== 6. 构建人物节点 ======
print("🏗️  构建人物节点（Person）...")
for _, row in df_persons.iterrows():
    name = str(row['姓名']).strip()
    role = str(row['职务']).strip()
    if name and name != 'nan':
        graph.run("""
            MERGE (p:Person {name: $name})
            SET p.role = $role
        """, name=name, role=role)

print(f"   ✅ 创建 {len(df_persons)} 个人物节点")

# ====== 7. 从关系表构建所有关系 ======
# 【修复说明】：原代码的 CONTAINS/FOLLOWS 关系都是自己推断的，
# 没有读取专门的关系表文件（大小事件间关系_ID表示_.csv）。
# 现在完全依据关系表来建立关系，确保准确性。
print("🔗  构建节点间关系（来自关系表）...")

# 关系类型映射：中文 -> 英文 Cypher 关系类型
RELATION_MAP = {
    '包含': 'CONTAINS',
    '顺承': 'FOLLOWS',
    '因果': 'CAUSES',
    '使能': 'ENABLES',
    '上下位': 'SUBTYPE_OF',
    '条件': 'CONDITION_OF',
}

count_rel = 0
skip_rel = 0
for _, row in df_relations.iterrows():
    src = str(row['源事件ID']).strip()
    rel_cn = str(row['关系']).strip()
    tgt = str(row['目标事件ID']).strip()
    
    if not src or not tgt or not rel_cn:
        skip_rel += 1
        continue
    
    rel_en = RELATION_MAP.get(rel_cn)
    if not rel_en:
        print(f"   ⚠️  未知关系类型: {rel_cn}，跳过 {src} -> {tgt}")
        skip_rel += 1
        continue
    
    # 动态 Cypher：MATCH 两端节点（不限标签），MERGE 关系
    cypher = f"""
        MATCH (a {{eventId: $src}})
        MATCH (b {{eventId: $tgt}})
        MERGE (a)-[:{rel_en} {{relType: $rel_cn}}]->(b)
    """
    result = graph.run(cypher, src=src, tgt=tgt, rel_cn=rel_cn)
    count_rel += 1

print(f"   ✅ 创建 {count_rel} 条关系，跳过 {skip_rel} 条")

# ====== 8. 推导并构建大事件间关系 ======
# 关系表中只记录了小事件间的关系（CZ-001 格式）和包含关系，
# 没有显式记录大事件（CZ-01 格式）之间的顺承/因果/使能关系。
# 推导规则：若小事件 A 属于大事件 X，小事件 B 属于大事件 Y（X≠Y），
#           且关系表中存在 A→B 的事理关系，则在大事件层面建立 X→Y 的同类关系。
# 同一对大事件之间可能被多条小事件关系推导出多次，用 set 去重后只建一条边。
print("🔗  推导并构建大事件间关系（MajorEvent → MajorEvent）...")

# 建立小事件ID -> 所属大事件ID 的映射
minor_to_major = {}
for _, row in df_events.iterrows():
    mid = row["小事件标识（MEventID）"].strip()
    sid = row["大事件标识（SEventID）"].strip()
    if mid and sid:
        minor_to_major[mid] = sid

# 遍历关系表，找出所有跨大事件的小事件关系
major_rel_set = set()   # (src_major, rel_cn, tgt_major) 三元组，用 set 自动去重
for _, row in df_relations.iterrows():
    src = str(row["源事件ID"]).strip()
    rel_cn = str(row["关系"]).strip()
    tgt = str(row["目标事件ID"]).strip()
    if rel_cn == "包含":
        continue
    ms = minor_to_major.get(src)
    mt = minor_to_major.get(tgt)
    if ms and mt and ms != mt:    # 两端都是小事件且归属不同大事件
        major_rel_set.add((ms, rel_cn, mt))

count_major_rel = 0
for ms, rel_cn, mt in sorted(major_rel_set):
    rel_en = RELATION_MAP.get(rel_cn, "FOLLOWS")
    graph.run(f"""
        MATCH (a:MajorEvent {{eventId: $src}})
        MATCH (b:MajorEvent {{eventId: $tgt}})
        MERGE (a)-[:{rel_en} {{relType: $rel_cn}}]->(b)
    """, src=ms, tgt=mt, rel_cn=rel_cn)
    count_major_rel += 1
    print(f"   {ms} --[{rel_cn}]--> {mt}")

print(f"   ✅ 共推导并创建 {count_major_rel} 条大事件间关系")

# ====== 9. 构建人物参与关系（INVOLVED_IN） ======
print("🔗  构建人物参与关系（INVOLVED_IN）...")
count_person_rel = 0
for _, row in df_events.iterrows():
    mid = row['小事件标识（MEventID）'].strip()
    commanders = row.get('指挥官（Commander）', '')
    if not mid or not commanders:
        continue
    # 按顿号/逗号拆分多个指挥官
    for person in commanders.replace('、', ',').split(','):
        person = person.strip()
        if person and person != '-' and person != 'nan':
            graph.run("""
                MATCH (p:Person {name: $name})
                MATCH (m:MinorEvent {eventId: $mid})
                MERGE (p)-[:INVOLVED_IN]->(m)
            """, name=person, mid=mid)
            count_person_rel += 1

print(f"   ✅ 创建 {count_person_rel} 条人物参与关系")

# ====== 10. 验证结果 ======
print("\n📊 图谱构建完成，验证结果：")
stats = graph.run("""
    MATCH (n) 
    RETURN labels(n)[0] AS label, count(n) AS cnt
    ORDER BY cnt DESC
""").data()
for s in stats:
    print(f"   节点 [{s['label']}]: {s['cnt']} 个")

rel_stats = graph.run("""
    MATCH ()-[r]->() 
    RETURN type(r) AS rel, count(r) AS cnt
    ORDER BY cnt DESC
""").data()
for s in rel_stats:
    print(f"   关系 [{s['rel']}]: {s['cnt']} 条")

# ====== 11. 验证 CZ-01 现在有几个 CONTAINS ======
print("\n🔍 验证 CZ-01 的包含关系（应显示2个小事件）：")
result = graph.run("""
    MATCH (m:MajorEvent {eventId: 'CZ-01'})-[:CONTAINS]->(n:MinorEvent)
    RETURN m.name AS major, n.eventId AS minorId, n.name AS minorName
""").data()
for r in result:
    print(f"   {r['major']} → [{r['minorId']}] {r['minorName']}")

print("\n🔍 验证大事件间关系（应显示19条）：")
result2 = graph.run("""
    MATCH (a:MajorEvent)-[r]->(b:MajorEvent)
    WHERE type(r) <> 'CONTAINS'
    RETURN a.eventId AS src, r.relType AS rel, b.eventId AS tgt
    ORDER BY a.eventId
""").data()
for r in result2:
    print(f"   {r['src']} --[{r['rel']}]--> {r['tgt']}")

print("\n✅ 全部完成！")
print("""
📋 推荐的 Cypher 查询语句：

# 查询所有大事件及其间的事理关系（顺承/因果/使能）：
MATCH (a:MajorEvent)-[r]->(b:MajorEvent)
WHERE type(r) <> 'CONTAINS'
RETURN a, r, b

# 查询某大事件的所有小事件：
MATCH (m:MajorEvent {eventId: 'CZ-01'})-[:CONTAINS]->(n:MinorEvent)
RETURN m, n

# 查询小事件间的顺承因果链：
MATCH path = (a:MinorEvent)-[:FOLLOWS|CAUSES|ENABLES*1..5]->(b:MinorEvent)
WHERE a.eventId = 'CZ-001'
RETURN path LIMIT 10

# 查询所有大事件及其包含的小事件数量：
MATCH (m:MajorEvent)-[:CONTAINS]->(n:MinorEvent)
RETURN m.name AS 大事件, count(n) AS 小事件数量
ORDER BY m.seq

# 查询某人物参与的所有小事件：
MATCH (p:Person)-[:INVOLVED_IN]->(e:MinorEvent)
WHERE p.name = '毛泽东'
RETURN p.name, e.name, e.time
""")