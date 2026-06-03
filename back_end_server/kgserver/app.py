from flask import request, jsonify, send_file, make_response
from flask_cors import CORS, cross_origin
import re
import requests
import os
import pandas as pd
import json
import geopandas as gpd
import shutil
from werkzeug.utils import redirect
from .models import db, app, Casearth
from kgserver import utilsql
from kgserver import kgcontrol
from . import llm_service
from qa_system_on_kg import *

os.environ['NO_PROXY'] = 'https://data.casearth.cn'
app.secret_key = "asdasdasdasdasdsaa"

# 初始化图数据库
kgdb = kgcontrol.Kgdb("http://localhost:7474", 'neo4j', 'zxc456123')
chatBot = ChatBotGraph("http://localhost:7474", 'neo4j', 'zxc456123')
df = None
ASSETS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'ready', 'assets'))

# =============================== 红色文化系统：统一 API（给新前端使用） ===============================

REL_META = {
    'FOLLOWS':  {'label': '顺承', 'color': '#3498DB'},
    'CAUSES':   {'label': '因果', 'color': '#E74C3C'},
    'ENABLES':  {'label': '使能', 'color': '#27AE60'},
    'CONTAINS': {'label': '包含', 'color': '#7F8C8D'},
    'INVOLVED_IN': {'label': '参与', 'color': '#9B59B6'},
}


def _node_to_event_dict(n, label_override=None):
    """Neo4j node -> 前端事件节点格式"""
    d = dict(n) if n is not None else {}
    labels = []
    try:
        labels = list(n.labels)  # py2neo Node
    except Exception:
        labels = []
    label = label_override or (labels[0] if labels else d.get('label'))
    event_id = d.get('eventId') or d.get('id')
    name = d.get('name') or d.get('title') or str(event_id)
    return {
        'eventId': str(event_id) if event_id is not None else str(name),
        'name': name,
        'label': label,
        'time': d.get('time') or d.get('date'),
        'timeSpan': d.get('timeSpan') or d.get('timespan') or d.get('period'),
        'location': d.get('location') or d.get('place'),
        'commander': d.get('commander'),
        'eventType': d.get('eventType') or d.get('type'),
        'content': d.get('content') or d.get('description'),
        **{k: v for k, v in d.items() if k not in {'eventId', 'id', 'name'}},
    }


@app.route("/api/graph/full", methods=["GET"])
def api_graph_full():
    """完整事理图谱（仅 MajorEvent/MinorEvent）"""
    rel_types = request.args.getlist('relType')  # 可选过滤
    try:
        nodes_cypher = """
            MATCH (n)
            WHERE n:MajorEvent OR n:MinorEvent
            RETURN n
            LIMIT 800
        """
        node_rows = kgdb.g.run(nodes_cypher).data()
        nodes = []
        seen = set()
        for r in node_rows:
            n = r.get('n')
            ev = _node_to_event_dict(n)
            if ev['eventId'] in seen:
                continue
            seen.add(ev['eventId'])
            nodes.append(ev)

        link_where = ""
        params = {}
        if rel_types:
            link_where = "AND type(r) IN $rel_types"
            params['rel_types'] = rel_types

        links_cypher = f"""
            MATCH (a)-[r]->(b)
            WHERE (a:MajorEvent OR a:MinorEvent)
              AND (b:MajorEvent OR b:MinorEvent)
              {link_where}
            RETURN a.eventId AS source, b.eventId AS target, type(r) AS type
            LIMIT 1500
        """
        link_rows = kgdb.g.run(links_cypher, **params).data()
        links = []
        for lr in link_rows:
            src = lr.get('source')
            tgt = lr.get('target')
            rtype = lr.get('type') or 'CONTAINS'
            if src is None or tgt is None:
                continue
            links.append({'source': str(src), 'target': str(tgt), 'type': rtype})

        return jsonify(nodes=nodes, links=links)
    except Exception as e:
        app.logger.error(f"/api/graph/full error: {e}")
        return jsonify(nodes=[], links=[]), 500


@app.route("/api/events/search", methods=["GET"])
def api_search_events():
    kw = (request.args.get('q') or '').strip()
    limit = int(request.args.get('limit') or 10)
    if not kw:
        return jsonify([])
    try:
        cypher = """
            MATCH (n)
            WHERE (n:MajorEvent OR n:MinorEvent) AND n.name CONTAINS $kw
            RETURN n
            LIMIT $limit
        """
        rows = kgdb.g.run(cypher, kw=kw, limit=limit).data()
        return jsonify([_node_to_event_dict(r.get('n')) for r in rows if r.get('n') is not None])
    except Exception as e:
        app.logger.error(f"/api/events/search error: {e}")
        return jsonify([]), 500


@app.route("/api/events/major", methods=["GET"])
def api_major_events():
    try:
        cypher = "MATCH (n:MajorEvent) RETURN n ORDER BY coalesce(n.seq, 999999), n.eventId"
        rows = kgdb.g.run(cypher).data()
        return jsonify([_node_to_event_dict(r.get('n'), label_override='MajorEvent') for r in rows if r.get('n') is not None])
    except Exception as e:
        app.logger.error(f"/api/events/major error: {e}")
        return jsonify([]), 500


@app.route('/api/nodes', methods=['POST'])
def api_create_node():
    payload = request.get_json() or {}
    label = payload.get('label', 'MinorEvent')
    allowed = ['MajorEvent', 'MinorEvent']
    if label not in allowed:
        return jsonify({'error': '节点类型不合法'}), 400
    event_id = payload.get('eventId')
    if not event_id:
        return jsonify({'error': '缺少 eventId'}), 400
    props = {k: v for k, v in payload.items() if k not in ['label'] and v is not None}
    try:
        cypher = f"CREATE (n:{label} $props) RETURN n"
        row = kgdb.g.run(cypher, props=props).data()
        return jsonify({'success': True, 'node': _node_to_event_dict(row[0].get('n')) if row else {}})
    except Exception as e:
        app.logger.error(f"/api/nodes create error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/nodes/<event_id>', methods=['PUT'])
def api_update_node(event_id):
    payload = request.get_json() or {}
    props = {k: v for k, v in payload.items() if v is not None}
    if not props:
        return jsonify({'error': '没有要更新的内容'}), 400
    try:
        cypher = "MATCH (n) WHERE n.eventId = $eid SET n += $props RETURN n"
        row = kgdb.g.run(cypher, eid=event_id, props=props).data()
        return jsonify({'success': True, 'node': _node_to_event_dict(row[0].get('n')) if row else {}})
    except Exception as e:
        app.logger.error(f"/api/nodes update error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/nodes/<event_id>', methods=['DELETE'])
def api_delete_node(event_id):
    try:
        cypher = "MATCH (n) WHERE n.eventId = $eid DETACH DELETE n"
        kgdb.g.run(cypher, eid=event_id)
        return jsonify({'success': True})
    except Exception as e:
        app.logger.error(f"/api/nodes delete error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/relations', methods=['POST'])
def api_create_relation():
    payload = request.get_json() or {}
    source = payload.get('source')
    target = payload.get('target')
    rel_type = payload.get('relType')
    allowed = ['FOLLOWS', 'CAUSES', 'ENABLES', 'CONTAINS', 'INVOLVED_IN']
    if not source or not target or rel_type not in allowed:
        return jsonify({'error': '参数不合法'}), 400
    try:
        cypher = f"MATCH (a {{eventId:$source}}), (b {{eventId:$target}}) MERGE (a)-[r:{rel_type}]->(b) RETURN r"
        kgdb.g.run(cypher, source=source, target=target)
        return jsonify({'success': True})
    except Exception as e:
        app.logger.error(f"/api/relations create error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/relations', methods=['DELETE'])
def api_delete_relation():
    payload = request.get_json() or {}
    source = payload.get('source')
    target = payload.get('target')
    rel_type = payload.get('relType')
    allowed = ['FOLLOWS', 'CAUSES', 'ENABLES', 'CONTAINS', 'INVOLVED_IN']
    if not source or not target or rel_type not in allowed:
        return jsonify({'error': '参数不合法'}), 400
    try:
        cypher = f"MATCH (a {{eventId:$source}})-[r:{rel_type}]->(b {{eventId:$target}}) DELETE r"
        kgdb.g.run(cypher, source=source, target=target)
        return jsonify({'success': True})
    except Exception as e:
        app.logger.error(f"/api/relations delete error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/relations/outgoing/<event_id>', methods=['GET'])
def api_relations_outgoing(event_id):
    try:
        cypher = "MATCH (a {eventId:$eid})-[r]->(b) WHERE (b:MajorEvent OR b:MinorEvent) RETURN type(r) AS type, b.eventId AS target, b.name AS targetName LIMIT 50"
        rows = kgdb.g.run(cypher, eid=event_id).data()
        return jsonify([{'key': f"{r.get('type')}_{r.get('target')}", 'type': r.get('type'), 'target': str(r.get('target')), 'targetName': r.get('targetName')} for r in rows])
    except Exception as e:
        app.logger.error(f"/api/relations/outgoing error: {e}")
        return jsonify([]), 500


@app.route('/api/persons/<name>/events', methods=['GET'])
def api_person_events(name):
    try:
        rows = kgdb.g.run("MATCH (p:Person {name:$name})-[:INVOLVED_IN]->(e) WHERE e:MajorEvent OR e:MinorEvent RETURN e LIMIT 40", name=name).data()
        if not rows:
            rows = kgdb.g.run("MATCH (e) WHERE (e:MajorEvent OR e:MinorEvent) AND (e.commander CONTAINS $name OR coalesce(e.content, '') CONTAINS $name) RETURN e LIMIT 40", name=name).data()
        return jsonify([_node_to_event_dict(r.get('e')) for r in rows if r.get('e') is not None])
    except Exception as e:
        app.logger.error(f"/api/persons/events error: {e}")
        return jsonify([]), 500


@app.route('/api/events/with-location', methods=['GET'])
def api_events_with_location():
    try:
        cypher = "MATCH (e) WHERE (e:MajorEvent OR e:MinorEvent) AND exists(e.location) RETURN e LIMIT 120"
        rows = kgdb.g.run(cypher).data()
        return jsonify([_node_to_event_dict(r.get('e')) for r in rows if r.get('e') is not None])
    except Exception as e:
        app.logger.error(f"/api/events/with-location error: {e}")
        return jsonify([]), 500


@app.route('/api/assets/<path:filename>', methods=['GET'])
def api_assets(filename):
    target = os.path.normpath(filename)
    if target.startswith('..') or os.path.isabs(target):
        return jsonify({'error': '非法路径'}), 400
    path = os.path.join(ASSETS_DIR, target)
    if not os.path.exists(path):
        return jsonify({'error': '未找到资源'}), 404
    return send_file(path)


@app.route("/api/recommend/<event_id>", methods=["GET"])
def api_recommend(event_id):
    """按关系类型推荐相关事件"""
    try:
        cypher = """
            MATCH (a {eventId: $eid})-[r:FOLLOWS|CAUSES|ENABLES]->(b)
            WHERE (b:MajorEvent OR b:MinorEvent)
            RETURN type(r) as relType, b as node
            LIMIT 30
        """
        rows = kgdb.g.run(cypher, eid=event_id).data()

        grouped = {k: [] for k in ['FOLLOWS', 'CAUSES', 'ENABLES']}
        for r in rows:
            rt = r.get('relType')
            n = r.get('node')
            if rt in grouped and n is not None:
                grouped[rt].append(_node_to_event_dict(n))

        result = []
        for rt in ['FOLLOWS', 'CAUSES', 'ENABLES']:
            meta = REL_META.get(rt, {'label': rt, 'color': '#7F8C8D'})
            result.append({
                'type': rt,
                'color': meta['color'],
                'label': meta['label'],
                'relLabel': f"→ {meta['label']}",
                'desc': {
                    'FOLLOWS': '推荐时序上紧接着发生的事件',
                    'CAUSES': '推荐此事件导致的历史后果',
                    'ENABLES': '推荐被此事件创造条件的事件'
                }.get(rt, ''),
                'events': grouped.get(rt, [])
            })
        return jsonify(result)
    except Exception as e:
        app.logger.error(f"/api/recommend error: {e}")
        return jsonify([]), 500


@app.route("/api/qa", methods=["POST"])
def api_qa():
    """问答接口：支持 fast/reason 两种模式
    fast  : 快速LLM对话
    reason: 基于事理图谱的推理问答，返回推理路径和子图数据
    """
    body = request.get_json() or {}
    question = (body.get('question') or '').strip()
    mode = (body.get('mode') or 'reason').strip()
    if not question:
        return jsonify(answer='请输入问题。', path=[], relatedNodes=[], relatedLinks=[], source='search')

    # ── 快速模式 ──
    if mode == 'fast':
        answer = ''
        try:
            answer = llm_service.chat(question)
        except Exception as e:
            app.logger.error(f"/api/qa fast llm error: {e}")
        if not answer:
            try:
                _, answer = chatBot.chat_main(question)
            except Exception as e:
                app.logger.error(f"/api/qa fast fallback error: {e}")
        if not answer:
            answer = "我已收到你的问题，但当前无法生成稳定回答。你可以换一种问法或提供更具体的事件名称。"
        return jsonify(answer=answer, path=[], relatedNodes=[], relatedLinks=[], source='fast-llm')

    # ── 推理模式：使用 ChatBotGraph 全流程 ──
    entities = {}
    answer = ''
    try:
        entities, answer = chatBot.chat_main(question)
    except Exception as e:
        app.logger.error(f"/api/qa chat_main error: {e}")

    if not answer:
        answer = "我已收到你的问题，但当前无法生成稳定回答。你可以换一种问法或提供更具体的事件名称。"

    # 获取图谱子图数据（用于右侧栏可视化）
    graph_nodes, graph_links, card_data, card_columns = chatBot.get_graph_data(entities)

    # 构建推理路径步骤
    path_steps = _build_reasoning_path(graph_links, graph_nodes, question)

    # 转换节点和关系为前端格式
    related_nodes = _format_graph_nodes(graph_nodes)
    related_links = _format_graph_links(graph_links)

    return jsonify(
        answer=answer,
        path=path_steps,
        relatedNodes=related_nodes,
        relatedLinks=related_links,
        source='graphrag'
    )


def _build_reasoning_path(graph_links, graph_nodes, question):
    """从图谱子图数据构建推理路径步骤"""
    path_steps = []
    if not graph_links:
        return path_steps

    # 去重并取前几条关键关系（优先 CAUSES/ENABLES/FOLLOWS）
    priority_order = ['CAUSES', 'ENABLES', 'FOLLOWS']
    sorted_links = sorted(
        graph_links,
        key=lambda l: priority_order.index(l.get('value', '')) if l.get('value', '') in priority_order else 99
    )

    seen_in_path = set()
    for link in sorted_links[:6]:
        src_id = link.get('source', '')
        tgt_id = link.get('target', '')
        rel_type = link.get('value', link.get('name', 'RELATED'))
        rel_meta = REL_META.get(rel_type, {'label': rel_type})

        src_name = ''
        tgt_name = ''
        for n in graph_nodes:
            if n['id'] == src_id:
                src_name = n['name']
            if n['id'] == tgt_id:
                tgt_name = n['name']

        if src_name and tgt_name:
            src_key = f"{src_id}_{rel_type}"
            tgt_key = f"{tgt_id}_{rel_type}"
            if src_key not in seen_in_path:
                path_steps.append({
                    'id': src_id, 'name': src_name,
                    'relType': rel_type, 'relLabel': rel_meta['label']
                })
                seen_in_path.add(src_key)
            if tgt_key not in seen_in_path:
                path_steps.append({
                    'id': tgt_id, 'name': tgt_name,
                    'relType': rel_type, 'relLabel': rel_meta['label']
                })
                seen_in_path.add(tgt_key)

    return path_steps


def _format_graph_nodes(graph_nodes):
    """将图谱节点转为前端 relatedNodes 格式（限制数量）"""
    result = []
    for n in graph_nodes[:20]:
        result.append({
            'eventId': n.get('id', ''),
            'name': n.get('name', ''),
            'label': n.get('value', 'MinorEvent'),
            'category': n.get('category', -1),
            'symbolSize': n.get('symbolSize', 30),
        })
    return result


def _format_graph_links(graph_links):
    """将图谱关系转为前端 relatedLinks 格式"""
    result = []
    for l in graph_links:
        rel_type = l.get('value', l.get('name', 'RELATED'))
        rel_meta = REL_META.get(rel_type, {'label': rel_type})
        result.append({
            'id': l.get('id', ''),
            'source': l.get('source', ''),
            'target': l.get('target', ''),
            'type': rel_type,
            'label': rel_meta['label'],
        })
    return result

# 允许前端开发时跨域访问所有接口
CORS(app, resources={r"/*": {"origins": ["http://localhost:8000"]}}, supports_credentials=True)

# 前端响应码定义
# statusCode: {
#   success: 200,
#   notLogin: 401,
#   authorize: 403,
#   error: 500
# }

# ============================================ 欢迎页接口 ============================================

@app.route("/login", methods=["POST"])
def login():
    user = request.get_json()
    username = user.get("username") if user else None
    password = user.get("password") if user else None
    app.logger.info(f"POST /login received username={username}")
    isUser = utilsql.hasUser(username, password)
    if isUser == 1:
        resp = jsonify(msg="登录成功", code=200)
    elif isUser == 2:
        resp = jsonify(msg="密码错误", code=401)
    else:
        resp = jsonify(msg="用户不存在", code=401)
    return resp


@app.route("/register", methods=["post"])
def register():
    user = request.get_json()
    username = user.get("username")
    password = user.get("password")
    isUser = utilsql.hasUser(username, password)
    if isUser == 1 or isUser == 2:
        return jsonify(msg="用户已存在", code=401)
    else:
        utilsql.addUser(username, password)
        return jsonify(msg="注册成功", code=200)


@app.route("/welcome/page1/<image>", methods=["get"])
def welcomePage1Img(image):
    image_path = os.path.join('static', 'welcome_page_img', image)
    if os.path.exists(image_path):
        return send_file(image_path, mimetype='image/gif')
    return ('', 404)


@app.route("/welcome/page2", methods=["get"])
def welcomePage2Data():
    try:
        dir_path = os.path.join('kgserver', 'static', 'welcome_page2')
        if not os.path.exists(dir_path):
            return jsonify(data=[], code=200)
        imgNameList = os.listdir(dir_path)
        base = request.host_url.rstrip('/')
        res = [[f"{base}/welcome/page2/{name}", '#'] for name in imgNameList]
        return jsonify(data=res, code=200)
    except Exception as e:
        app.logger.error(f"welcomePage2Data error: {e}")
        return jsonify(data=[], code=200)


@app.route("/welcome/page2/<image>", methods=["get"])
def welcomePage2Img(image):
    image_path = os.path.join('static', 'welcome_page2', image)
    if os.path.exists(image_path):
        return send_file(image_path, mimetype='image/gif')
    return ('', 404)


# ============================================ 知识管理页接口 ============================================

@app.route("/manage/kg/getOneNode", methods=["get"])
def getOneNode():
    label = request.args.get("label")
    key = request.args.get("key")
    value = request.args.get("value")
    data = kgdb.getOneNode(key, value, label)
    if data is None:
        return jsonify(data={}, code=404, msg='not found')
    return jsonify(data=data, code=200)


# 节点属性中文名映射（长征事理图谱字段）
NAME_DICT = {
    'name': '名称', 'eventId': '事件ID', 'content': '事件内容',
    'date': '日期', 'location': '地点', 'commander': '指挥官',
    'troops': '参战部队', 'description': '描述', 'seq': '序号',
    'center': '中心点', 'area': '面积', 'unit': '计量单位',
    'author': '作者', 'company': '工作单位', 'link': '链接',
    'resolution': '分辨率', 'year': '年份', 'type': '类型',
    'id': 'ID', 'address': '地址', 'position': '职务'
}


@app.route("/manage/kg/getNodeInformation", methods=["get"])
def getNodeInformation():
    nodeid = request.args.get("nodeid")
    # 支持两种 nodeid 格式：
    # - 内部 numeric id（由 kgcontrol.getNodeInformation 使用 id(n)）
    # - 前端使用的事件标识前缀格式，如 'S_<eventId>' 或 'M_<eventId>'
    nodeInfo = {}
    try:
        if nodeid is None:
            return jsonify(data={}, column=[], code=400, msg='missing nodeid')

        # 如果是前端格式 S_XXXX 或 M_XXXX，则按 eventId 属性查询
        if isinstance(nodeid, str) and (nodeid.startswith('S_') or nodeid.startswith('M_')):
            prefix, eid = nodeid.split('_', 1)
            # 先尝试按 MajorEvent 或 MinorEvent 精确匹配
            if prefix == 'S':
                q = kgdb.g.run("MATCH (n:MajorEvent {eventId:$eid}) RETURN n LIMIT 1", eid=eid).data()
            else:
                q = kgdb.g.run("MATCH (n:MinorEvent {eventId:$eid}) RETURN n LIMIT 1", eid=eid).data()

            if q:
                nodeData = dict(q[0]['n'])
                nodeData['id'] = nodeid
                nodeInfo = nodeData
            else:
                # 回退：尝试任意标签按 eventId 查询
                q2 = kgdb.g.run("MATCH (n) WHERE n.eventId=$eid RETURN n LIMIT 1", eid=eid).data()
                if q2:
                    nodeData = dict(q2[0]['n'])
                    nodeData['id'] = nodeid
                    nodeInfo = nodeData
                else:
                    nodeInfo = {}
        else:
            # 作为 numeric id 处理（保持向后兼容）
            nodeInfo = kgdb.getNodeInformation(nodeid)
    except Exception as e:
        app.logger.error(f"❌ 获取节点信息失败: {e}")
        return jsonify(data={}, column=[], code=500, msg=str(e))
    data = {}
    column = []
    for key in nodeInfo:
        if key in NAME_DICT:
            data[key] = nodeInfo[key]
            column.append({'label': NAME_DICT[key], 'prop': key})
    return jsonify(data=data, column=column, code=200)


@app.route("/manage/kg/getRelationshipInformation", methods=["get"])
def getRelationshipInformation():
    relationshipId = request.args.get("relationshipId")
    relationshipType = request.args.get("relationshipType")
    relationshipInfo = kgdb.getRelationshipInformation(relationshipId)
    data = {}
    column = []
    for key in relationshipInfo:
        if key in NAME_DICT:
            data[key] = relationshipInfo[key]
            column.append({'label': NAME_DICT[key], 'prop': key})
    return jsonify(data=data, column=column, code=200)


@app.route("/manage/kg/runCypher", methods=["get"])
def runCypher():
    cypher = request.args.get("cypher")
    node = kgdb.runCypher(cypher)
    return jsonify(data=node, code=200)


@app.route("/manage/kg/createNode", methods=["get"])
def createNode():
    label = request.args.get("label")
    attribute = request.args.get("attribute")
    node = kgdb.addNode(label, attribute)
    return jsonify(data=node, code=200)


@app.route("/manage/kg/setNode", methods=["get"])
def setNode():
    id = request.args.get("id")
    attribute = request.args.get("attribute")
    node = kgdb.setNode(id, attribute)
    return jsonify(data=node, code=200)


@app.route("/manage/kg/delNode", methods=["get"])
def delNode():
    id = request.args.get("id")
    node = kgdb.delNode(id)
    return jsonify(data=node, code=200)


@app.route("/manage/kg/matchNode", methods=["get"])
def matchNode():
    label = request.args.get("label")
    whereAttribute = request.args.get("whereAttribute")
    node, msg = kgdb.matchNode(label, whereAttribute)
    return jsonify(data=node, msg=msg, code=200)


@app.route("/manage/kg/createEdge", methods=["get"])
def createEdge():
    hid = request.args.get("hid")
    tid = request.args.get("tid")
    rtype = request.args.get("type")
    attribute = request.args.get("attribute")
    node = kgdb.addedge(hid, tid, rtype, attribute)
    return jsonify(data=node, code=200)


@app.route("/manage/kg/setEdge", methods=["get"])
def setEdge():
    id = request.args.get("id")
    attribute = request.args.get("attribute")
    node = kgdb.setEdge(id, attribute)
    return jsonify(data=node, code=200)


@app.route("/manage/kg/delEdge", methods=["get"])
def delEdge():
    id = request.args.get("id")
    node = kgdb.delEdge(id)
    return jsonify(data=node, code=200)


@app.route("/manage/kg/matchEdge", methods=["get"])
def matchEdge():
    rtype = request.args.get("type")
    whereAttribute = request.args.get("whereAttribute")
    data, links, msg = kgdb.matchEdge(rtype, whereAttribute)
    return jsonify(data=data, links=links, msg=msg, code=200)


@app.route("/manage/kg/matchEdgeNode", methods=["get"])
def matchEdgeNode():
    hlabel = request.args.get("hlabel")
    hwhereAttribute = request.args.get("hwhereAttribute")
    tlabel = request.args.get("tlabel")
    twhereAttribute = request.args.get("twhereAttribute")
    rtype = request.args.get("type")
    rwhereAttribute = request.args.get("rwhereAttribute")
    data, links, msg = kgdb.matchEdgeNode(hlabel, hwhereAttribute, tlabel, twhereAttribute, rtype, rwhereAttribute)
    return jsonify(data=data, links=links, msg=msg, code=200)


# 批量导入接口
filePath = ''


@app.route("/manage/kg/xlsxFileLoad", methods=["get"])
def xlsxFileLoad():
    global df, filePath
    filePath = request.args.get("filePath")
    dataType = request.args.get("fileType")
    # ⚠️ 修改为你的实际路径
    filePath = os.path.join('multimodal_data', filePath)
    try:
        if dataType == '.xlsx':
            df = pd.read_excel(filePath)
        elif dataType == '.csv':
            df = pd.read_csv(filePath)
        data = df.to_dict('records')
        return jsonify(data=data, code=200)
    except Exception as e:
        app.logger.error(f"xlsxFileLoad error: {e}")
        return jsonify(data=[], code=500, msg=str(e))


@app.route("/manage/kg/xlsxCreateKg", methods=["get"])
def xlsxCreateKg():
    global df, filePath
    try:
        data = df.to_dict('records')
        node = kgdb.load_xlsx(os.path.basename(filePath).split('_')[0], data)
        return jsonify(data=node, code=200)
    except Exception as e:
        app.logger.error(f"xlsxCreateKg error: {e}")
        return jsonify(data=[], code=500, msg=str(e))


# ============================================ 智能问答页接口 ============================================

@app.route("/bot", methods=["get"])
def bot():
    spoken = request.args.get("spoken")
    
    # 1. 调用问答系统
    entities, answer = chatBot.chat_main(spoken)
    if answer != '':
        botAnswer = {'data': {'info': {'text': answer}}}
    else:
        # 兜底使用思知对话API
        appid = '521237838778735920fa1c8df3cb4a0b'
        userid = 'tiYCUZJP'
        url = f"https://api.ownthink.com/bot?appid={appid}&userid={userid}&spoken={spoken}"
        try:
            botAnswer = requests.request("GET", url, verify=False, timeout=5).json()
        except:
            botAnswer = {'data': {'info': {'text': '抱歉,暂时无法回答'}}}
    
    # 2. 查询事理图谱数据（替换原来的地名查询）
    nodeData = []
    linksData = []
    if len(entities):
        for entityName in entities:
            label = entities[entityName][0]
            # 使用 nodeReNodeAlias 查询事理图谱
            try:
                data, links = kgdb.nodeReNodeAlias(label, entityName)
                nodeData += data
                linksData += links
            except Exception as e:
                app.logger.error(f"bot graph query error: {e}")
    
    # 3. 知识卡片数据（改为查询事件节点属性）
    kgCardData = {}
    kgCardcolumn = []
    try:
        if len(entities):
            # 获取第一个实体的详细信息作为知识卡片
            entityName = list(entities.keys())[0]
            label = entities[entityName][0]
            
            # 查询节点详情
            event_info = kgdb.search_event_by_name(entityName, label)
            if event_info:
                # 事理图谱字段映射
                field_names = {
                    'name': '事件名称',
                    'eventId': '事件编号',
                    'content': '事件内容',
                    'commander': '指挥官',
                    'location': '地点',
                    'troops': '参战部队',
                    'description': '事件描述'
                }
                for key, value in event_info.items():
                    if key in field_names and value:
                        kgCardData[key] = value
                        kgCardcolumn.append({'label': field_names[key], 'prop': key})
    except Exception as e:
        app.logger.error(f"bot kgCard error: {e}")
    
    return jsonify(
        bot=botAnswer,
        kgnode=nodeData,
        kglinks=linksData,
        kgCardData=kgCardData,
        kgCardcolumn=kgCardcolumn,
        code=200
    )


# ============================================ 数据推荐页接口（长征事理图谱） ============================================

# 兼容前端的图谱接口 - 返回长征事理图谱主干（大事件->小事件）
# ============================================
# 完整替换方案 - 直接复制到你的 app.py 中
# ============================================

# 找到你的 app.py 中所有的 @app.route("/datarecommendation/knowledgeGraph")
# 全部删除，然后添加下面这个版本

@app.route("/datarecommendation/knowledgeGraph", methods=["GET"])
def knowledge_graph():
    """
    返回长征事理图谱 - 大事件和小事件的关系
    这个接口专门为前端 tongyongkg.vue 和 carddatadesc.vue 提供数据
    """
    try:
        # Cypher 查询：获取所有大事件和它包含的小事件
        cypher = """
            MATCH (s:MajorEvent)-[r:CONTAINS]->(m:MinorEvent)
            RETURN s.eventId AS sid, s.name AS sname, 
                   m.eventId AS mid, m.name AS mname, 
                   r.seq AS seq
            ORDER BY s.eventId, r.seq
        """
        
        # 执行查询
        rows = kgdb.g.run(cypher).data()
        
        # 构建节点和关系数据（ECharts 格式）
        nodes = []
        links = []
        seen_nodes = set()
        
        for row in rows:
            sid = row['sid']
            sname = row['sname']
            mid = row['mid']
            mname = row['mname']
            seq = row.get('seq')
            
            # 大事件节点ID（加前缀避免冲突）
            sid_id = f'S_{sid}'
            # 小事件节点ID
            mid_id = f'M_{mid}'
            
            # 添加大事件节点（去重）
            if sid_id not in seen_nodes:
                nodes.append({
                    'id': sid_id,
                    'name': sname,
                    'value': 'MajorEvent',
                    'symbolSize': 40,
                    'category': 20,  # CATEGORY_INDEX 中的 MajorEvent
                    'label': {'show': True}
                })
                seen_nodes.add(sid_id)
            
            # 添加小事件节点（去重）
            if mid_id not in seen_nodes:
                nodes.append({
                    'id': mid_id,
                    'name': mname,
                    'value': 'MinorEvent',
                    'symbolSize': 30,
                    'category': 21,  # CATEGORY_INDEX 中的 MinorEvent
                    'label': {'show': True}
                })
                seen_nodes.add(mid_id)
            
            # 添加关系
            link_id = f'L_{sid}_{mid}'
            links.append({
                'id': link_id,
                'source': sid_id,
                'target': mid_id,
                'value': 'CONTAINS',
                'name': f'包含(序号{seq})' if seq else 'CONTAINS'
            })
        
        # 记录日志
        app.logger.info(f"✅ 长征图谱查询成功: {len(nodes)}个节点, {len(links)}条关系")
        
        return jsonify(data=nodes, links=links, code=200)
    
    except Exception as e:
        app.logger.error(f"❌ 长征图谱查询失败: {e}")
        return jsonify(data=[], links=[], code=500, msg=str(e))


# ============================================
# 如果你的 app.py 中还有旧版本的这个接口（通常在 line 582-586）
# 比如下面这样的，请删除：
# ============================================

# ❌ 删除这个旧版本（如果存在）
# @app.route("/datarecommendation/knowledgeGraph", methods=["get"])
# def KnowledgeGraph():
#     productSN = request.args.get("productSN")
#     data, links = kgdb.getProductAttribute(productSN)
#     return jsonify(data=data, links=links, code=200)

@app.route("/datarecommendation/knowledgeGraph", methods=["GET"])
def knowledge_graph_longmarch():
    """
    返回长征事理图谱 - 大事件和小事件的关系
    """
    try:
        cypher = """
            MATCH (s:MajorEvent)-[r:CONTAINS]->(m:MinorEvent)
            RETURN s.eventId AS sid, s.name AS sname, 
                   m.eventId AS mid, m.name AS mname, 
                   r.seq AS seq
            ORDER BY s.eventId, r.seq
        """

        rows = kgdb.g.run(cypher).data()

        nodes = []
        links = []
        seen_nodes = set()

        for row in rows:
            sid = row['sid']
            sname = row['sname']
            mid = row['mid']
            mname = row['mname']
            seq = row.get('seq')

            sid_id = f'S_{sid}'
            mid_id = f'M_{mid}'

            if sid_id not in seen_nodes:
                nodes.append({
                    'id': sid_id,
                    'name': sname,
                    'value': 'MajorEvent',
                    'symbolSize': 40,
                    'category': 20,
                    'label': {'show': True}
                })
                seen_nodes.add(sid_id)

            if mid_id not in seen_nodes:
                nodes.append({
                    'id': mid_id,
                    'name': mname,
                    'value': 'MinorEvent',
                    'symbolSize': 30,
                    'category': 21,
                    'label': {'show': True}
                })
                seen_nodes.add(mid_id)

            links.append({
                'id': f'L_{sid}_{mid}',
                'source': sid_id,
                'target': mid_id,
                'value': 'CONTAINS',
                'name': f'包含(序号{seq})' if seq else 'CONTAINS'
            })

        app.logger.info(f"长征图谱加载成功: {len(nodes)}节点 {len(links)}关系")

        return jsonify(data=nodes, links=links, code=200)

    except Exception as e:
        app.logger.error(f"长征图谱加载失败: {e}")
        return jsonify(data=[], links=[], code=500, msg=str(e))

@app.route("/datarecommendation/productKgClick", methods=["get"])
def product_kg_click():
    """点击节点扩展"""
    node_id = request.args.get('id')
    if not node_id:
        return jsonify(data=[], links=[], code=400)
    
    # 如果是大事件，返回它包含的小事件
    if node_id.startswith('S_'):
        sid = node_id[2:]
        cy = (
            "MATCH (s:MajorEvent {eventId:$sid})-[r:CONTAINS]->(m:MinorEvent) "
            "RETURN m.eventId AS mid, m.name AS mname, r.seq AS seq ORDER BY r.seq"
        )
        rows = kgdb.g.run(cy, sid=sid).data()
        nodes = []
        links = []
        for r in rows:
            mid = r['mid']
            mname = r['mname']
            seq = r.get('seq')
            mid_id = 'M_' + str(mid)
            nodes.append({
                'id': mid_id,
                'name': mname,
                'value': 'MinorEvent',
                'symbolSize': 30,
                'category': 21,
                'label': {'show': True}
            })
            links.append({
                'id': f'L_{sid}_{mid}',
                'source': node_id,
                'target': mid_id,
                'value': 'CONTAINS',
                'name': f'包含(序号{seq})' if seq else 'CONTAINS'
            })
        return jsonify(data=nodes, links=links, code=200)
    
    # 如果是小事件，返回其直接关联的实体（地点/指挥官/军队/时间等）
    if node_id.startswith('M_'):
        mid = node_id[2:]
        cy_rel = (
            "MATCH (m:MinorEvent {eventId:$mid})-[r]->(t) "
            "RETURN type(r) AS rel, labels(t)[0] AS label, t.name AS name, "
            "COALESCE(t.eventId, id(t)) AS nodeKey, id(t) AS nid "
            "LIMIT 200"
        )
        rows = kgdb.g.run(cy_rel, mid=mid).data()
        nodes = []
        links = []
        seen = set()
        
        for r in rows:
            label = r.get('label') or 'Entity'
            name = r.get('name') or label
            nodeKey = str(r.get('nodeKey'))
            rel = r.get('rel', 'RELATES_TO')
            
            if nodeKey not in seen:
                nodes.append({
                    'id': nodeKey,
                    'name': name,
                    'value': label,
                    'symbolSize': 25,
                    'category': kgcontrol.CATEGORY_INDEX.get(label, -1),
                    'label': {'show': True}
                })
                seen.add(nodeKey)
            
            links.append({
                'id': f'R_M_{mid}_{nodeKey}',
                'source': node_id,
                'target': nodeKey,
                'value': rel,
                'name': rel
            })
        
        return jsonify(data=nodes, links=links, code=200)
    
    return jsonify(data=[], links=[], code=200)


# ============================================ 国土领域接口（通用图谱查询） ============================================

@app.route("/guotu/kg/init", methods=["get"])
def guotuKgInit():
    """初始化图谱展示 - 支持长征事理图谱"""
    label = request.args.get("label")
    alias = request.args.get("name")
    data, links = kgdb.nodeRelationshipNode(label, alias)
    return jsonify(data=data, links=links, code=200)


@app.route("/guotu/kg/update_from_nodeid", methods=["get"])
def guotuKgUpdateFromId():
    """点击节点展开子图"""
    node_id = request.args.get("id")
    data, links = kgdb.nodeReNodeId(node_id)
    return jsonify(data=data, links=links, code=200)


@app.route("/guotu/kg/update_from_geo", methods=["get"])
def guotuKgUpdateFromGeo():
    """根据地名更新图谱"""
    name = request.args.get("name")
    data, links = kgdb.nodeReNodeName(name)
    return jsonify(data=data, links=links, code=200)


# ============================================ 长征事理图谱专用接口 ============================================

@app.route("/events/majors", methods=["get"])
def list_major_events():
    """返回所有 MajorEvent 列表"""
    cypher = "MATCH (s:MajorEvent) RETURN s.eventId AS id, s.name AS name ORDER BY s.eventId"
    rows = kgdb.g.run(cypher).data()
    data = [{'id': r['id'], 'name': r['name']} for r in rows]
    return jsonify(data=data, code=200)


@app.route("/events/majorRelations", methods=["get"])
def major_relations():
    """返回大事件之间的关系（用于前端主脉络绘制）"""
    try:
        cypher = """
            MATCH (a:MajorEvent)-[r]->(b:MajorEvent)
            WHERE type(r) <> 'CONTAINS'
            RETURN a.eventId AS src, b.eventId AS tgt, type(r) AS rel_type, r.relType AS rel_cn
        """
        rows = kgdb.g.run(cypher).data()
        data = []
        for r in rows:
            data.append({
                'source': f"S_{r['src']}",
                'target': f"S_{r['tgt']}",
                'value': r.get('rel_type') or r.get('rel_cn') or 'REL',
                'name': r.get('rel_cn') or r.get('rel_type')
            })
        return jsonify(data=data, code=200)
    except Exception as e:
        app.logger.error(f"majorRelations error: {e}")
        return jsonify(data=[], code=500, msg=str(e))


@app.route("/events/minorsByMajor", methods=["get"])
def minors_by_major():
    """根据大事件 id 返回其包含的小事件"""
    sid = request.args.get('sid')
    if not sid:
        return jsonify(msg='missing sid', code=400)
    cypher = (
        "MATCH (s:MajorEvent {eventId:$sid})-[r:CONTAINS]->(m:MinorEvent) "
        "RETURN m.eventId AS id, m.name AS name, r.seq AS seq ORDER BY r.seq"
    )
    rows = kgdb.g.run(cypher, sid=sid).data()
    data = [{'id': r['id'], 'name': r['name'], 'seq': r.get('seq', None)} for r in rows]
    return jsonify(data=data, code=200)


@app.route("/events/minorDetail", methods=["get"])
def minor_detail():
    """返回小事件详情和其相关属性/关系"""
    mid = request.args.get('mid')
    if not mid:
        return jsonify(msg='missing mid', code=400)
    
    # 获取小事件节点属性
    cypher_node = "MATCH (m:MinorEvent {eventId:$mid}) RETURN m"
    node_rows = kgdb.g.run(cypher_node, mid=mid).data()
    if not node_rows:
        return jsonify(msg='not found', code=404)
    node = dict(node_rows[0]['m'])
    
    # 获取与小事件直接相连的实体
    cypher_rels = (
        "MATCH (m:MinorEvent {eventId:$mid})-[r]->(t) "
        "RETURN type(r) AS rel, labels(t)[0] AS label, t.name AS name, "
        "COALESCE(t.eventId, id(t)) AS entityId, r.seq AS seq "
        "LIMIT 100"
    )
    rels = kgdb.g.run(cypher_rels, mid=mid).data()
    related = []
    for r in rels:
        related.append({
            'rel': r.get('rel'),
            'label': r.get('label'),
            'name': r.get('name'),
            'entityId': r.get('entityId'),
            'seq': r.get('seq')
        })
    
    return jsonify(node=node, related=related, code=200)

# ============================================
# 增强版后端接口 - 添加到 app.py 中
# ============================================

# 1. 增强版知识图谱接口 - 显示完整事理关系网络
@app.route("/datarecommendation/knowledgeGraphEnhanced", methods=["GET"])
def knowledge_graph_enhanced():
    """
    返回完整的长征事理图谱 - 包含所有关系类型
    - 大事件之间的时间关系
    - 小事件之间的逻辑关系（FOLLOWS, CAUSES, ENABLES）
    - 事件与实体的关系（地点、指挥官、部队等）
    """
    try:
        # 查询所有大事件和小事件
        cypher_events = """
            MATCH (s:MajorEvent)
            OPTIONAL MATCH (s)-[r:CONTAINS]->(m:MinorEvent)
            RETURN s.eventId AS sid, s.name AS sname,
                   m.eventId AS mid, m.name AS mname,
                   r.seq AS seq
            ORDER BY s.eventId, r.seq
        """
        
        # 查询小事件之间的逻辑关系
        cypher_logic_rels = """
            MATCH (m1:MinorEvent)-[r]->(m2:MinorEvent)
            WHERE type(r) IN ['FOLLOWS', 'CAUSES', 'ENABLES']
            RETURN m1.eventId AS source_id, m2.eventId AS target_id,
                   type(r) AS rel_type
        """
        
        # 查询小事件与其他实体的关系（可选，用于更丰富的展示）
        cypher_entity_rels = """
            MATCH (m:MinorEvent)-[r]->(e)
            WHERE NOT e:MinorEvent AND NOT e:MajorEvent
            RETURN m.eventId AS event_id, labels(e)[0] AS entity_type,
                   e.name AS entity_name, type(r) AS rel_type
            LIMIT 100
        """
        
        # 执行查询
        event_rows = kgdb.g.run(cypher_events).data()
        logic_rows = kgdb.g.run(cypher_logic_rels).data()
        entity_rows = kgdb.g.run(cypher_entity_rels).data()
        
        nodes = []
        links = []
        seen_nodes = set()
        
        # 1. 添加大事件和小事件节点
        for row in event_rows:
            sid = row['sid']
            sname = row['sname']
            
            sid_id = f'S_{sid}'
            if sid_id not in seen_nodes:
                nodes.append({
                    'id': sid_id,
                    'name': sname,
                    'value': 'MajorEvent',
                    'symbolSize': 50,
                    'category': 0,
                    'label': {'show': True}
                })
                seen_nodes.add(sid_id)
            
            if row['mid']:
                mid = row['mid']
                mname = row['mname']
                mid_id = f'M_{mid}'
                
                if mid_id not in seen_nodes:
                    nodes.append({
                        'id': mid_id,
                        'name': mname,
                        'value': 'MinorEvent',
                        'symbolSize': 35,
                        'category': 1,
                        'label': {'show': True}
                    })
                    seen_nodes.add(mid_id)
                
                # CONTAINS 关系
                links.append({
                    'id': f'L_CONTAINS_{sid}_{mid}',
                    'source': sid_id,
                    'target': mid_id,
                    'value': 'CONTAINS',
                    'name': f'包含({row.get("seq", "")})',
                    'lineStyle': {'color': '#999', 'width': 2}
                })
        
        # 2. 添加小事件之间的逻辑关系
        for row in logic_rows:
            source_id = f'M_{row["source_id"]}'
            target_id = f'M_{row["target_id"]}'
            rel_type = row['rel_type']
            
            # 只添加已存在节点之间的关系
            if source_id in seen_nodes and target_id in seen_nodes:
                rel_name_map = {
                    'FOLLOWS': '顺承',
                    'CAUSES': '因果',
                    'ENABLES': '使能'
                }
                rel_name = rel_name_map.get(rel_type, rel_type)
                
                # 不同关系类型用不同颜色
                color_map = {
                    'FOLLOWS': '#67C23A',  # 绿色
                    'CAUSES': '#E6A23C',   # 橙色
                    'ENABLES': '#409EFF'   # 蓝色
                }
                
                links.append({
                    'id': f'L_{rel_type}_{row["source_id"]}_{row["target_id"]}',
                    'source': source_id,
                    'target': target_id,
                    'value': rel_name,
                    'name': rel_name,
                    'lineStyle': {
                        'color': color_map.get(rel_type, '#666'),
                        'width': 3,
                        'type': 'solid'
                    }
                })
        
        # 3. （可选）添加部分关键实体节点
        entity_count = {}
        for row in entity_rows:
            entity_type = row['entity_type']
            entity_count[entity_type] = entity_count.get(entity_type, 0) + 1
        
        # 只添加前10个最重要的实体（避免图谱过于复杂）
        added_entities = 0
        entity_category_map = {
            'Location': 2,
            'Commander': 3,
            'RedArmy': 4,
            'EnemyArmy': 5,
            'TimeSpan': 6
        }
        
        for row in entity_rows:
            if added_entities >= 20:  # 限制实体数量
                break
            
            event_id = f'M_{row["event_id"]}'
            if event_id not in seen_nodes:
                continue
            
            entity_type = row['entity_type']
            entity_name = row['entity_name']
            entity_id = f'E_{entity_type}_{entity_name}'
            
            if entity_id not in seen_nodes:
                nodes.append({
                    'id': entity_id,
                    'name': entity_name,
                    'value': entity_type,
                    'symbolSize': 25,
                    'category': entity_category_map.get(entity_type, 7),
                    'label': {'show': True}
                })
                seen_nodes.add(entity_id)
                added_entities += 1
            
            links.append({
                'id': f'L_{row["rel_type"]}_{row["event_id"]}_{entity_id}',
                'source': event_id,
                'target': entity_id,
                'value': row['rel_type'],
                'name': row['rel_type'],
                'lineStyle': {'color': '#CCC', 'width': 1, 'type': 'dashed'}
            })
        
        app.logger.info(f"✅ 增强图谱: {len(nodes)}节点, {len(links)}关系")
        
        return jsonify(data=nodes, links=links, code=200)
    
    except Exception as e:
        app.logger.error(f"❌ 增强图谱查询失败: {e}")
        return jsonify(data=[], links=[], code=500, msg=str(e))


# 2. 知识管理页面初始化接口 - 返回初始节点
@app.route("/manage/kg/getInitNode", methods=["GET"])
def get_init_node_for_manage():
    """
    为知识管理页面提供初始节点
    返回第一个大事件及其包含的小事件
    """
    try:
        # 改为逐行返回所有大事件及其小事件，避免 collect 聚合导致解析不一致
        cypher = """
            MATCH (s:MajorEvent)-[r:CONTAINS]->(m:MinorEvent)
            RETURN s.eventId AS sid, s.name AS sname, s.seq AS sseq,
                   m.eventId AS mid, m.name AS mname, r.seq AS mseq
            ORDER BY s.seq, r.seq
            LIMIT 1000
        """

        rows = kgdb.g.run(cypher).data()
        if not rows:
            return jsonify(data=[], links=[], code=404, msg='没有找到事件数据')

        nodes = []
        links = []
        seen_nodes = set()

        for row in rows:
            sid = row.get('sid')
            sname = row.get('sname')
            mid = row.get('mid')
            mname = row.get('mname')

            if not sid or not mid:
                continue

            major_id = f'S_{sid}'
            minor_id = f'M_{mid}'

            if major_id not in seen_nodes:
                nodes.append({
                    'id': major_id,
                    'name': sname or sid,
                    'value': 'MajorEvent',
                    'symbolSize': 50,
                    'category': kgcontrol.CATEGORY_INDEX.get('MajorEvent', 0),
                    'label': {'show': True}
                })
                seen_nodes.add(major_id)

            if minor_id not in seen_nodes:
                nodes.append({
                    'id': minor_id,
                    'name': mname or mid,
                    'value': 'MinorEvent',
                    'symbolSize': 35,
                    'category': kgcontrol.CATEGORY_INDEX.get('MinorEvent', 1),
                    'label': {'show': True}
                })
                seen_nodes.add(minor_id)

            links.append({
                'id': f'L_{sid}_{mid}',
                'source': major_id,
                'target': minor_id,
                'value': 'CONTAINS',
                'name': f'包含({row.get("mseq", "")})'
            })

        return jsonify(data=nodes, links=links, code=200)
    
    except Exception as e:
        app.logger.error(f"❌ 初始节点查询失败: {e}")
        return jsonify(data=[], links=[], code=500, msg=str(e))


# 3. 修复现有的 /manage/kg/getOneNode 接口，使其支持事理图谱
# 这个接口应该已经存在，只需确保它能查询 MajorEvent 和 MinorEvent

# 在原有 getOneNode 接口中，已经支持 label 参数，应该可以直接使用
# 但需要确保返回格式正确，包含 category 字段

@app.route("/manage/kg/getOneNodeEnhanced", methods=["GET"])
def getOneNodeEnhanced():
    """
    增强版 getOneNode - 同时返回节点及其一阶关系
    """
    label = request.args.get("label")
    key = request.args.get("key")
    value = request.args.get("value")
    
    try:
        # 查询节点本身
        node_data = kgdb.getOneNode(key, value, label)
        
        if node_data is None:
            return jsonify(data={}, links=[], code=404, msg='未找到节点')
        
        node_id = node_data['id']
        
        # 查询一阶关系
        cypher_rels = f"""
            MATCH (n)-[r]-(m)
            WHERE id(n) = {node_id}
            RETURN n.name AS n_name, labels(n)[0] AS n_label,
                   type(r) AS r_type, id(r) AS r_id,
                   m.name AS m_name, labels(m)[0] AS m_label,
                   id(m) AS m_id,
                   startNode(r) = n AS is_outgoing
            LIMIT 20
        """
        
        rel_rows = kgdb.g.run(cypher_rels).data()
        
        nodes = [node_data]
        links = []
        seen = {node_data['id']}
        
        for row in rel_rows:
            m_id = str(row['m_id'])
            if m_id not in seen:
                nodes.append({
                    'id': m_id,
                    'name': row['m_name'],
                    'value': row['m_label'],
                    'symbolSize': 30,
                    'category': kgcontrol.CATEGORY_INDEX.get(row['m_label'], -1),
                    'label': {'show': True}
                })
                seen.add(m_id)
            
            # 确定关系方向
            if row['is_outgoing']:
                source = node_data['id']
                target = m_id
            else:
                source = m_id
                target = node_data['id']
            
            links.append({
                'id': str(row['r_id']),
                'source': source,
                'target': target,
                'value': row['r_type'],
                'name': row['r_type']
            })
        
        return jsonify(data=nodes, links=links, code=200)
    
    except Exception as e:
        app.logger.error(f"❌ getOneNodeEnhanced 失败: {e}")
        return jsonify(data={}, links=[], code=500, msg=str(e))

# ============================================ 事理脉络新增接口 ============================================

@app.route("/api/graph/major-relations", methods=["GET"])
def api_graph_major_relations():
    """获取大事件之间的所有事理关系（非CONTAINS）"""
    try:
        cypher = """
            MATCH (a:MajorEvent)-[r]->(b:MajorEvent)
            WHERE type(r) <> 'CONTAINS'
            RETURN a.eventId AS source, b.eventId AS target,
                   type(r) AS type, r.relType AS relCn
            ORDER BY a.eventId, b.eventId
        """
        rows = kgdb.g.run(cypher).data()
        result = []
        for row in rows:
            rel_type = row.get('relCn') or row.get('type') or 'REL'
            # 翻译关系类型为中文
            rel_cn_map = {
                'FOLLOWS': '顺承',
                'CAUSES': '因果',
                'ENABLES': '使能',
                'CONTAINS': '包含'
            }
            result.append({
                'source': row['source'],
                'target': row['target'],
                'type': rel_cn_map.get(rel_type, rel_type)
            })
        return jsonify(result), 200
    except Exception as e:
        app.logger.error(f"/api/graph/major-relations error: {e}")
        return jsonify([]), 500


@app.route("/api/events/minor-by-major/<major_id>", methods=["GET"])
def api_events_minor_by_major(major_id):
    """获取某大事件包含的所有小事件"""
    try:
        cypher = """
            MATCH (m:MajorEvent {eventId: $major_id})-[:CONTAINS]->(n:MinorEvent)
            RETURN n.eventId AS eventId, n.name AS name,
                   coalesce(n.time, '') AS time,
                   coalesce(n.location, '') AS location,
                   coalesce(n.commander, '') AS commander,
                   coalesce(n.eventType, '') AS eventType,
                   coalesce(n.content, '') AS content
            ORDER BY n.eventId
        """
        rows = kgdb.g.run(cypher, major_id=major_id).data()
        result = [dict(row) for row in rows]
        return jsonify(result), 200
    except Exception as e:
        app.logger.error(f"/api/events/minor-by-major/{major_id} error: {e}")
        return jsonify([]), 500


# ============================================ 主程序入口 ============================================

if __name__ == '__main__':
    from kgserver.models import User
    from kgserver.utilsql import db
    
    # 创建所有表
    db.create_all()
    
    # 创建默认用户
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', password='123456')
        db.session.add(admin)
        db.session.commit()
        print("✅ 已创建默认用户 admin/123456")
    
    print("🚀 启动 Flask 服务器...")
    print("📍 访问地址: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)