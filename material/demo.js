const pptxgen = require("pptxgenjs");
const fs = require("fs");

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.3 x 7.5
pres.title = "基于事理图谱的红色文化数字化系统 —— 答辩汇报";

// ─── 颜色系统 ───
const C = {
  red:    "C0281A", redD:  "8B1A10", redL:  "E04030",
  gold:   "D4940A", goldL: "F0B830", goldX: "FFD700",
  navy:   "1A2A5E", blue:  "1A6EB5", green: "1A8050",
  teal:   "0E7C86", purp:  "7040A0",
  white:  "FFFFFF", cream: "FDF4E7", lightC:"FFF8EE",
  dark:   "1A0A05", gray:  "5A5A5A", lgray: "999999",
  panel:  "F8EEE0", panel2:"F0E8D8",
};

// ─── shadow helper ───
const sh = () => ({ type:"outer", blur:8, offset:3, angle:135, color:"000000", opacity:0.18 });

// ─── 通用装饰：顶部红色条 ───
function topBar(s, c=C.red, h=0.09) {
  s.addShape(pres.shapes.RECTANGLE, { x:0, y:0, w:13.3, h, fill:{color:c}, line:{color:c} });
}
function bottomBar(s, c=C.gold, h=0.07) {
  s.addShape(pres.shapes.RECTANGLE, { x:0, y:7.43, w:13.3, h, fill:{color:c}, line:{color:c} });
}
function leftAccent(s, c=C.red, w=0.08) {
  s.addShape(pres.shapes.RECTANGLE, { x:0, y:0.09, w, h:7.34, fill:{color:c}, line:{color:c} });
}

// 章节标签
function secTag(s, text, x, y, c=C.red) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w:1.6, h:0.34, fill:{color:c}, line:{color:c}, rectRadius:0.04 });
  s.addText(text, { x, y, w:1.6, h:0.34, fontSize:11, color:C.white, bold:true, align:"center", valign:"middle", margin:0 });
}

// 小标题（左色条）
function secTitle(s, text, x, y, w=10, c=C.red) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w:0.07, h:0.42, fill:{color:c}, line:{color:c} });
  s.addText(text, { x:x+0.16, y:y+0.01, w:w, h:0.4, fontSize:17, color:C.navy, bold:true, fontFace:"Microsoft YaHei", margin:0 });
}

// 白卡片
function card(s, x, y, w, h, fill=C.white) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill:{color:fill}, line:{color:"E8D8C0", width:0.5}, shadow:sh() });
}

// 数据大字卡
function statCard(s, num, unit, label, x, y, c=C.red) {
  card(s, x, y, 2.5, 1.5, C.white);
  s.addShape(pres.shapes.RECTANGLE, { x, y, w:2.5, h:0.06, fill:{color:c}, line:{color:c} });
  s.addText(num, { x, y:y+0.1, w:2.5, h:0.7, fontSize:40, color:c, bold:true, align:"center", fontFace:"Arial Black", margin:0 });
  s.addText(unit, { x, y:y+0.78, w:2.5, h:0.3, fontSize:13, color:C.gold, bold:true, align:"center", margin:0 });
  s.addText(label, { x, y:y+1.1, w:2.5, h:0.3, fontSize:11, color:C.gray, align:"center", margin:0 });
}

// 流程步骤箭头
function stepArrow(s, x, y) {
  s.addShape(pres.shapes.LINE, { x, y, w:0.35, h:0, line:{color:C.gold, width:2} });
  s.addText("▶", { x:x+0.28, y:y-0.12, w:0.2, h:0.26, fontSize:11, color:C.gold, margin:0 });
}

// 功能模块卡
function moduleCard(s, icon, title, desc, x, y, c=C.red) {
  card(s, x, y, 2.85, 1.8, C.white);
  s.addShape(pres.shapes.RECTANGLE, { x, y, w:2.85, h:0.5, fill:{color:c}, line:{color:c} });
  s.addText(`${icon}  ${title}`, { x:x+0.1, y:y+0.06, w:2.65, h:0.38, fontSize:13, color:C.white, bold:true, fontFace:"Microsoft YaHei", margin:0 });
  s.addText(desc, { x:x+0.12, y:y+0.6, w:2.65, h:1.1, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
}

// 技术栈行
function techRow(s, layer, tech, why, x, y, clr=C.navy) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w:1.6, h:0.56, fill:{color:clr}, line:{color:clr} });
  s.addText(layer, { x, y:y+0.09, w:1.6, h:0.38, fontSize:11, color:C.white, bold:true, align:"center", fontFace:"Microsoft YaHei", margin:0 });
  card(s, x+1.6, y, 2.2, 0.56, C.lightC);
  s.addText(tech, { x:x+1.62, y:y+0.09, w:2.16, h:0.38, fontSize:12, color:C.dark, bold:true, align:"center", fontFace:"Consolas", margin:0 });
  card(s, x+3.8, y, 5.4, 0.56, C.white);
  s.addText(why, { x:x+3.92, y:y+0.09, w:5.2, h:0.38, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
}

// 挑战-对策行
function chalRow(s, chal, sol, x, y) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w:0.06, h:0.72, fill:{color:C.red}, line:{color:C.red} });
  s.addText(chal, { x:x+0.14, y:y+0.02, w:4.5, h:0.32, fontSize:12, color:C.red, bold:true, fontFace:"Microsoft YaHei", margin:0 });
  s.addText(sol, { x:x+0.14, y:y+0.36, w:4.5, h:0.32, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
}

// ═══════════════════════════════════════════════════════════════
// Slide 1: 封面
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.dark };

  // 顶部金条
  s.addShape(pres.shapes.RECTANGLE, { x:0, y:0, w:13.3, h:0.12, fill:{color:C.gold}, line:{color:C.gold} });
  s.addShape(pres.shapes.RECTANGLE, { x:0, y:7.38, w:13.3, h:0.12, fill:{color:C.gold}, line:{color:C.gold} });

  // 左红条
  s.addShape(pres.shapes.RECTANGLE, { x:0, y:0.12, w:0.55, h:7.26, fill:{color:C.redD}, line:{color:C.redD} });

  // 右侧装饰圆
  s.addShape(pres.shapes.OVAL, { x:9.2, y:0.3, w:5.8, h:5.8, fill:{color:C.red, transparency:88}, line:{color:C.red, transparency:80} });
  s.addShape(pres.shapes.OVAL, { x:9.8, y:0.9, w:4.6, h:4.6, fill:{color:C.gold, transparency:92}, line:{color:C.gold, transparency:85} });

  // 五星装饰
  s.addText("★ ★ ★ ★ ★", { x:0.8, y:0.6, w:4, h:0.38, fontSize:18, color:C.goldX, bold:true, charSpacing:5, margin:0 });

  // 主标题
  s.addText("基于事理图谱的", { x:0.8, y:1.15, w:10, h:0.65, fontSize:28, color:C.goldL, bold:true, fontFace:"Microsoft YaHei", charSpacing:2, margin:0 });
  s.addText("红色文化数字化系统", { x:0.8, y:1.75, w:11, h:0.9, fontSize:46, color:C.white, bold:true, fontFace:"Microsoft YaHei", charSpacing:2, margin:0 });
  s.addText("分析与设计", { x:0.8, y:2.6, w:9, h:0.7, fontSize:36, color:C.white, bold:true, fontFace:"Microsoft YaHei", charSpacing:3, margin:0 });

  // 英文副标题
  s.addShape(pres.shapes.RECTANGLE, { x:0.8, y:3.45, w:7.5, h:0.03, fill:{color:C.gold, transparency:40}, line:{color:C.gold, transparency:40} });
  s.addText("Red Culture Intelligent Knowledge Service System (GKGS-master)", {
    x:0.8, y:3.6, w:9.5, h:0.32, fontSize:14, color:"C8B890", italic:true, charSpacing:1, margin:0
  });

  // 核心标签
  const tags = ["事理图谱驱动","GraphRAG推理","Neo4j图数据库","LLM智能服务"];
  tags.forEach((t,i) => {
    const bx = 0.8 + i*2.98;
    s.addShape(pres.shapes.RECTANGLE, { x:bx, y:4.15, w:2.7, h:0.4, fill:{color:C.redD}, line:{color:C.gold, width:0.8} });
    s.addText(t, { x:bx, y:4.15, w:2.7, h:0.4, fontSize:12, color:C.goldL, align:"center", valign:"middle", fontFace:"Microsoft YaHei", margin:0 });
  });

  // 信息行
  s.addText("信息系统分析与设计课程  ·  答辩汇报", { x:0.8, y:4.85, w:8, h:0.3, fontSize:14, color:"A09080", margin:0 });
  s.addShape(pres.shapes.RECTANGLE, { x:0.8, y:5.22, w:5, h:0.03, fill:{color:C.gold, transparency:50}, line:{color:C.gold, transparency:50} });
  s.addText("湖北工业大学  ·  23数管1班  ·  2025年5月", { x:0.8, y:5.38, w:8, h:0.3, fontSize:13, color:"907060", margin:0 });
}

// ═══════════════════════════════════════════════════════════════
// Slide 2: 目录
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.dark };
  topBar(s); bottomBar(s); leftAccent(s, C.redD);

  s.addText("汇报目录", { x:0.5, y:0.28, w:5, h:0.5, fontSize:24, color:C.goldL, bold:true, fontFace:"Microsoft YaHei", margin:0 });
  s.addText("CONTENTS", { x:0.5, y:0.76, w:4, h:0.3, fontSize:12, color:"806050", charSpacing:5, margin:0 });

  const items = [
    { no:"01", t:"研究背景与问题提出",    sub:"政策驱动  ·  技术窗口  ·  研究价值" },
    { no:"02", t:"系统分析与架构设计",    sub:"需求分析  ·  四层架构  ·  技术选型" },
    { no:"03", t:"事理图谱核心设计",      sub:"本体设计  ·  图谱构建  ·  关系推导" },
    { no:"04", t:"系统功能展示",          sub:"六大模块  ·  界面演示  ·  交互效果" },
    { no:"05", t:"GraphRAG智能问答",      sub:"推理链路  ·  问答效果  ·  路径可视化" },
    { no:"06", t:"系统成果与总结展望",    sub:"数据成果  ·  技术亮点  ·  后续规划" },
  ];

  items.forEach((item, i) => {
    const col = i < 3 ? 0 : 1;
    const row = i % 3;
    const bx = col === 0 ? 0.45 : 7.05;
    const by = 1.32 + row*1.9;
    const isEven = i % 2 === 0;

    s.addShape(pres.shapes.RECTANGLE, { x:bx, y:by, w:6.1, h:1.68, fill:{color:"221008"}, line:{color:"4A2010", width:0.5}, shadow:sh() });
    s.addShape(pres.shapes.RECTANGLE, { x:bx, y:by, w:0.72, h:1.68, fill:{color: isEven ? C.red : C.redD}, line:{color: isEven ? C.red : C.redD} });
    s.addText(item.no, { x:bx, y:by+0.44, w:0.72, h:0.68, fontSize:22, color:C.goldX, bold:true, align:"center", fontFace:"Arial Black", margin:0 });
    s.addText(item.t, { x:bx+0.84, y:by+0.2, w:5.1, h:0.52, fontSize:17, color:C.white, bold:true, fontFace:"Microsoft YaHei", margin:0 });
    s.addText(item.sub, { x:bx+0.84, y:by+0.78, w:5.1, h:0.34, fontSize:12, color:"A09080", margin:0 });
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 3: 研究背景与问题提出
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.cream };
  topBar(s); bottomBar(s);

  secTag(s, "01 · 研究背景", 0.4, 0.2);
  s.addText("研究背景与问题提出", { x:2.18, y:0.16, w:9, h:0.44, fontSize:22, color:C.red, bold:true, fontFace:"Microsoft YaHei", margin:0 });

  // 三列卡片
  const bg = [
    { icon:"🏛", c:C.red,  t:"国家政策驱动", lines:[
      "2022年《国家文化数字化战略》发布",
      "红色资源数字化列为重点任务",
      "要求"串点成线"整合历史资源",
      "政策推动红色文化全民共享"
    ]},
    { icon:"🔬", c:C.blue, t:"技术窗口期",   lines:[
      "事理图谱由刘挺团队2017年提出",
      "LLM+知识图谱成2024年研究热点",
      "GraphRAG支持复杂历史推理",
      "开源生态成熟，开发成本降低"
    ]},
    { icon:"⚡", c:C.green,t:"核心研究空白", lines:[
      "现有系统停留在"内容搬运"层面",
      "缺乏事件因果逻辑的结构化表达",
      "国内无红色文化专项事理图谱",
      "智能推理问答能力完全缺失"
    ]},
  ];
  bg.forEach((b,i) => {
    const cx = 0.35 + i*4.32;
    card(s, cx, 0.78, 4.1, 3.65);
    s.addShape(pres.shapes.RECTANGLE, { x:cx, y:0.78, w:4.1, h:0.52, fill:{color:b.c}, line:{color:b.c} });
    s.addText(`${b.icon}  ${b.t}`, { x:cx+0.1, y:0.84, w:3.9, h:0.4, fontSize:14, color:C.white, bold:true, fontFace:"Microsoft YaHei", margin:0 });
    b.lines.forEach((ln,j) => {
      s.addShape(pres.shapes.OVAL, { x:cx+0.2, y:1.52+j*0.7, w:0.11, h:0.11, fill:{color:b.c}, line:{color:b.c} });
      s.addText(ln, { x:cx+0.38, y:1.44+j*0.7, w:3.6, h:0.52, fontSize:12, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
    });
  });

  // 核心问题框
  s.addShape(pres.shapes.RECTANGLE, { x:0.35, y:4.6, w:12.6, h:1.08, fill:{color:C.redD}, line:{color:C.redD}, shadow:sh() });
  s.addShape(pres.shapes.RECTANGLE, { x:0.35, y:4.6, w:0.1, h:1.08, fill:{color:C.goldL}, line:{color:C.goldL} });
  s.addText("核心问题：", { x:0.6, y:4.67, w:2, h:0.38, fontSize:14, color:C.goldL, bold:true, fontFace:"Microsoft YaHei", margin:0 });
  s.addText("如何让系统不仅「存储」历史，更能「理解」历史事件之间的演化逻辑——构建以事理图谱为核心的红色文化智能知识服务系统？", {
    x:0.6, y:5.04, w:12.0, h:0.52, fontSize:13, color:"F0DCC0", fontFace:"Microsoft YaHei", margin:0
  });

  // 研究价值
  const vals = [
    {c:C.red,  t:"📚 教育价值", d:"培养历史思维，支持思政教学"},
    {c:C.blue, t:"🔬 技术价值", d:"验证LLM+KG人文领域可行性"},
    {c:C.green,t:"🌏 社会价值", d:"传承红色血脉，赓续革命精神"},
  ];
  vals.forEach((v,i) => {
    const vx = 0.35 + i*4.32;
    card(s, vx, 5.82, 4.1, 1.52, "FFF5EA");
    s.addShape(pres.shapes.RECTANGLE, { x:vx, y:5.82, w:4.1, h:0.06, fill:{color:v.c}, line:{color:v.c} });
    s.addText(v.t, { x:vx+0.15, y:5.96, w:3.8, h:0.38, fontSize:14, color:v.c, bold:true, fontFace:"Microsoft YaHei", margin:0 });
    s.addText(v.d, { x:vx+0.15, y:6.38, w:3.8, h:0.88, fontSize:12, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 4: 系统分析与架构设计
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.cream };
  topBar(s); bottomBar(s);

  secTag(s, "02 · 系统分析", 0.4, 0.2);
  s.addText("系统分析与架构设计", { x:2.18, y:0.16, w:9, h:0.44, fontSize:22, color:C.red, bold:true, fontFace:"Microsoft YaHei", margin:0 });

  // 左：用户需求
  secTitle(s, "用户需求分析（UML用例）", 0.35, 0.78, 5.5);
  const users = [
    { n:"普通学习者", cases:["浏览事理图谱","历史推理问答","学习路径推荐"] },
    { n:"教育工作者", cases:["事件脉络展示","史料快速检索","图谱数据导出"] },
    { n:"知识管理员", cases:["节点增删改查","事理关系管理","Cypher自定义查询"] },
  ];
  users.forEach((u,i) => {
    const uy = 1.28 + i*1.95;
    s.addShape(pres.shapes.OVAL, { x:0.35, y:uy, w:1.45, h:0.65, fill:{color:C.red}, line:{color:C.red} });
    s.addText(u.n, { x:0.35, y:uy, w:1.45, h:0.65, fontSize:11, color:C.white, bold:true, align:"center", valign:"middle", fontFace:"Microsoft YaHei", margin:0 });
    u.cases.forEach((c,j) => {
      const cy = uy - 0.08 + j*0.32;
      s.addShape(pres.shapes.LINE, { x:1.8, y:uy+0.3, w:0.4, h:0, line:{color:"C0A080", width:0.8, dashType:"dash"} });
      card(s, 2.2, cy, 2.3, 0.28, "FFF0E0");
      s.addText(c, { x:2.2, y:cy, w:2.3, h:0.28, fontSize:10, color:C.gray, align:"center", valign:"middle", fontFace:"Microsoft YaHei", margin:0 });
    });
  });

  // 右：四层架构图
  secTitle(s, "系统四层架构设计", 5.0, 0.78, 7.8, C.blue);
  const layers = [
    { lbl:"应用层", c:C.navy,  items:["知识管理","事理图谱","智能问答","学习推荐","人物图谱","长征地图"] },
    { lbl:"逻辑层", c:C.blue,  items:["GraphRAG推理引擎","Flask REST API","LLM服务封装","推荐算法"] },
    { lbl:"图谱层", c:"8B4010", items:["事理本体OWL","Neo4j 4.x","Cypher查询","知识抽取NER"] },
    { lbl:"数据层", c:C.green, items:["历史文献档案","口述历史数据","遗址影像","互联网文本"] },
  ];
  layers.forEach((layer,i) => {
    const ly = 1.28 + i*1.46;
    s.addShape(pres.shapes.RECTANGLE, { x:5.0, y:ly, w:1.1, h:1.26, fill:{color:layer.c}, line:{color:layer.c} });
    s.addText(layer.lbl, { x:5.0, y:ly+0.43, w:1.1, h:0.4, fontSize:13, color:C.white, bold:true, align:"center", fontFace:"Microsoft YaHei", margin:0 });

    const perRow = i===0 ? 3 : 2;
    layer.items.forEach((item,j) => {
      const col = j % perRow, row = Math.floor(j/perRow);
      const iw = i===0 ? 2.35 : (i===1 ? 3.5 : 3.5);
      const ix = 6.2 + col*(iw+0.1);
      const iy = ly + 0.1 + row*0.56;
      const ih = i===0 ? 0.52 : 0.52;
      const iw2 = i===0 ? 2.3 : (i===1 && layer.items.length>2 ? 3.5 : 3.5);
      card(s, ix, iy, i===0?2.3:3.5, ih, "FFFAF2");
      s.addText(item, { x:ix, y:iy, w:i===0?2.3:3.5, h:ih, fontSize:11, color:C.gray, align:"center", valign:"middle", fontFace:"Microsoft YaHei", margin:0 });
    });

    if (i<3) {
      s.addShape(pres.shapes.LINE, { x:5.55, y:ly+1.26, w:0, h:0.18, line:{color:"C0A080", width:1.5} });
      s.addText("▼", { x:5.41, y:ly+1.36, w:0.28, h:0.24, fontSize:11, color:C.gold, align:"center", margin:0 });
    }
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 5: 技术选型
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.cream };
  topBar(s); bottomBar(s);

  secTag(s, "02 · 技术选型", 0.4, 0.2);
  s.addText("核心技术选型与理由", { x:2.18, y:0.16, w:9, h:0.44, fontSize:22, color:C.red, bold:true, fontFace:"Microsoft YaHei", margin:0 });

  // 表头
  s.addShape(pres.shapes.RECTANGLE, { x:0.35, y:0.82, w:12.6, h:0.46, fill:{color:C.navy}, line:{color:C.navy} });
  ["技术层次","选用方案","对比说明与选型理由"].forEach((h,i) => {
    const wx=[1.6,2.5,8.5], xx=[0.35,1.95,4.45];
    s.addText(h, { x:xx[i], y:0.82, w:wx[i], h:0.46, fontSize:12, color:C.white, bold:true, align:"center", valign:"middle", fontFace:"Microsoft YaHei", margin:0 });
  });

  const rows = [
    ["图数据库","Neo4j 4.x","原生属性图存储，Cypher语言对事理关系查询最友好；中小规模性能最优；Python集成完善（py2neo）。对比JanusGraph/HugeGraph/NebulaGraph：后者优势在超大规模，对本项目属资源浪费。"],
    ["推理问答","自研GraphRAG","精确对接预定义事理本体（顺承/因果/使能/包含）；推理路径完全可控；本地化部署无需外部API。对比Microsoft GraphRAG：自动构建无法控制本体。对比LangChain：复杂查询Cypher生成不稳定。"],
    ["大语言模型","Ollama + qwen2.5:7b","本地部署无成本、无网络依赖；中文历史文本理解能力强；通过llm_service.py统一封装，可无缝切换至OpenAI兼容接口。"],
    ["前端框架","Vue.js 3 + ECharts 5","原GKGS系统基座兼容；echarts-for-vue生态成熟，Graph力导向图开箱即用；学习成本最低。对比React：重写成本高；对比Angular：TypeScript强约束不适合快速迭代。"],
    ["后端框架","Python Flask 2.x","原系统兼容；轻量灵活，py2neo和requests库集成最简洁；新增接口3-5行代码即可完成。对比FastAPI：异步编程增加不必要复杂度。"],
    ["数据存储","Neo4j + SQLite","图数据用Neo4j原生存储；用户认证等轻量业务用SQLite；两库职责清晰。"],
  ];
  rows.forEach((row, i) => {
    const ry = 1.32 + i*0.98;
    const bg = i%2===0 ? C.lightC : C.white;
    [C.lightC, "FFF5EA", C.white].forEach((fc, ci) => {
      const wxArr=[1.6,2.5,8.5], xxArr=[0.35,1.95,4.45];
      s.addShape(pres.shapes.RECTANGLE, { x:xxArr[ci], y:ry, w:wxArr[ci], h:0.92, fill:{color:i%2===0?C.lightC:C.white}, line:{color:"E8D8C0", width:0.5} });
    });
    s.addShape(pres.shapes.RECTANGLE, { x:0.35, y:ry, w:1.6, h:0.92, fill:{color:i%2===0?"FFF0E0":C.lightC}, line:{color:"E8D8C0", width:0.5} });
    s.addText(row[0], { x:0.35, y:ry, w:1.6, h:0.92, fontSize:12, color:C.navy, bold:true, align:"center", valign:"middle", fontFace:"Microsoft YaHei", margin:0 });
    s.addText(row[1], { x:1.95, y:ry, w:2.5, h:0.92, fontSize:12, color:C.redD, bold:true, align:"center", valign:"middle", fontFace:"Consolas", margin:0 });
    s.addText(row[2], { x:4.55, y:ry+0.06, w:8.3, h:0.8, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 6: 事理图谱核心设计
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:"180806" };
  topBar(s, C.red); bottomBar(s, C.gold);

  secTag(s, "03 · 图谱设计", 0.4, 0.2);
  s.addText("事理图谱核心设计", { x:2.18, y:0.16, w:9, h:0.44, fontSize:22, color:C.goldL, bold:true, fontFace:"Microsoft YaHei", margin:0 });

  // 左：本体设计
  secTitle(s, "事理图谱本体（Ontology）设计", 0.35, 0.78, 5.5, C.goldL);

  // 节点类型
  [
    {lbl:"MajorEvent", c:C.red,   x:1.0,  y:1.38, desc:"大事件节点\neventId: CZ-XX\nname / timeSpan / seq"},
    {lbl:"MinorEvent", c:C.gold,  x:3.85, y:1.38, desc:"小事件节点\neventId: CZ-XXX\nname/time/location/commander/content"},
    {lbl:"Person",     c:C.purp,  x:2.42, y:3.6,  desc:"人物节点\nname / role"},
  ].forEach(n => {
    s.addShape(pres.shapes.OVAL, { x:n.x, y:n.y, w:2.1, h:0.82, fill:{color:n.c}, line:{color:n.c}, shadow:sh() });
    s.addText(n.lbl, { x:n.x, y:n.y+0.08, w:2.1, h:0.42, fontSize:13, color:C.white, bold:true, align:"center", fontFace:"Consolas", margin:0 });
    s.addText(n.desc, { x:n.x-0.3, y:n.y+0.92, w:2.7, h:0.78, fontSize:9, color:"C8B890", align:"center", fontFace:"Consolas", margin:0 });
  });

  // 关系类型标注
  const rels = [
    {t:"FOLLOWS 顺承", c:C.blue,  x:0.35, y:2.62},
    {t:"CAUSES 因果",  c:C.red,   x:3.1,  y:2.62},
    {t:"ENABLES 使能", c:C.green, x:0.35, y:3.65},
    {t:"CONTAINS 包含",c:"808080", x:3.1, y:3.65},
    {t:"INVOLVED_IN 参与",c:C.purp,x:1.72,y:4.62},
  ];
  rels.forEach(r => {
    s.addShape(pres.shapes.RECTANGLE, { x:r.x, y:r.y, w:2.5, h:0.34, fill:{color:r.c, transparency:80}, line:{color:r.c, width:1} });
    s.addText(r.t, { x:r.x, y:r.y, w:2.5, h:0.34, fontSize:11, color:r.c, align:"center", valign:"middle", bold:true, fontFace:"Consolas", margin:0 });
  });

  // 右：图谱构建流程
  secTitle(s, "事理图谱构建技术路线", 6.6, 0.78, 6.2, C.goldL);

  const steps = [
    {no:"1",t:"多源数据采集",  d:"历史文献\n口述历史\n互联网文本",  c:C.redD},
    {no:"2",t:"LLM知识抽取", d:"NER实体识别\n事件触发词\n关系类型判断", c:C.blue},
    {no:"3",t:"专家校验修正", d:"人工审核\n关系验证\n质量控制",    c:"2A6030"},
    {no:"4",t:"Neo4j入库",    d:"MERGE节点\n关系创建\n索引建立",    c:"4A2080"},
  ];
  steps.forEach((st,i) => {
    const sy = 1.28 + i*1.52;
    s.addShape(pres.shapes.RECTANGLE, { x:6.6, y:sy, w:6.35, h:1.35, fill:{color:st.c, transparency:30}, line:{color:st.c, width:0.8}, shadow:sh() });
    s.addShape(pres.shapes.OVAL, { x:6.52, y:sy+0.28, w:0.5, h:0.5, fill:{color:C.gold}, line:{color:C.gold} });
    s.addText(st.no, { x:6.52, y:sy+0.28, w:0.5, h:0.5, fontSize:16, color:C.dark, bold:true, align:"center", fontFace:"Arial Black", margin:0 });
    s.addText(st.t, { x:7.15, y:sy+0.1, w:4.0, h:0.4, fontSize:14, color:C.goldL, bold:true, fontFace:"Microsoft YaHei", margin:0 });
    s.addText(st.d, { x:7.15, y:sy+0.52, w:3.8, h:0.72, fontSize:11, color:"C8B890", fontFace:"Microsoft YaHei", margin:0 });
    if (i<3) s.addText("▼", { x:9.6, y:sy+1.28, w:0.3, h:0.28, fontSize:14, color:C.gold, align:"center", margin:0 });
  });

  // 关键数据
  const data = [
    {n:"18", u:"个", l:"大事件"},
    {n:"55", u:"个", l:"小事件"},
    {n:"89+",u:"条", l:"事理关系边"},
    {n:"19", u:"条", l:"大事件间关系\n（推导生成）"},
  ];
  data.forEach((d,i) => {
    const dx = 6.6 + i*1.6;
    s.addShape(pres.shapes.RECTANGLE, { x:dx, y:7.08, w:1.52, h:0.28, fill:{color:"221008"}, line:{color:"4A2010", width:0.5} });
    s.addText(`${d.n}${d.u}  ${d.l}`, { x:dx, y:7.08, w:1.52, h:0.28, fontSize:10, color:C.goldL, align:"center", valign:"middle", margin:0 });
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 7: 系统功能全景
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.cream };
  topBar(s); bottomBar(s);

  secTag(s, "04 · 功能展示", 0.4, 0.2);
  s.addText("系统功能全景展示", { x:2.18, y:0.16, w:9, h:0.44, fontSize:22, color:C.red, bold:true, fontFace:"Microsoft YaHei", margin:0 });

  const mods = [
    {icon:"🗺️", t:"知识管理", c:C.red,   d:"• ECharts力导向图\n• 大事件红色大圆+使能绿虚线\n• 节点增删改查弹窗\n• Cypher自定义查询\n• 点击节点查看详情"},
    {icon:"⭐", t:"事理图谱", c:C.blue,  d:"• 左侧时间轴展开视图\n• 大事件序号+展开小事件\n• 前因/后续事理关系链\n• 关系类型颜色编码\n• 在知识图谱中查看联动"},
    {icon:"🧠", t:"智能问答", c:C.green, d:"• GraphRAG五步推理链路\n• 快速查询/推理问答双模式\n• 纵向推理路径步骤卡\n• 右侧推理路径+涉及节点\n• 支持本地Ollama"},
    {icon:"📚", t:"学习推荐", c:"8B4010",d:"• 事件搜索+热门事件\n• 顺承/因果/使能三类推荐\n• 推荐卡片可链式深入\n• 历史标签云导航\n• 使用引导与关系说明"},
    {icon:"👤", t:"人物图谱", c:C.purp,  d:"• 长征英雄人物档案\n• 人物照片+简介\n• 参与事件列表联动\n• 点击事件跳转图谱\n• 搜索人物姓名"},
    {icon:"🌏", t:"长征地图", c:C.teal,  d:"• ECharts geo真实地理坐标\n• 金色路线+流动动画\n• 大事件扩散动效\n• 点击标注显示详情\n• 年份时间筛选"},
  ];
  mods.forEach((m,i) => {
    const col = i%3, row = Math.floor(i/3);
    const mx = 0.35 + col*4.32, my = 0.78 + row*3.22;
    moduleCard(s, m.icon, m.t, m.d, mx, my, m.c);
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 8: 知识管理+事理图谱 界面展示
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.cream };
  topBar(s); bottomBar(s);

  secTag(s, "04 · 界面展示", 0.4, 0.2);
  s.addText("知识管理 & 事理图谱模块", { x:2.18, y:0.16, w:9, h:0.44, fontSize:22, color:C.red, bold:true, fontFace:"Microsoft YaHei", margin:0 });

  // 左：知识管理
  secTitle(s, "知识管理图谱（力导向图）", 0.35, 0.78, 6);

  // 截图占位框
  s.addShape(pres.shapes.RECTANGLE, { x:0.35, y:1.22, w:6.15, h:4.18, fill:{color:"F0E8D8"}, line:{color:"D0B090", width:1}, shadow:sh() });
  s.addText("[截图：知识管理图谱页面\n暖色背景+关系颜色区分+右侧事件详情面板]", {
    x:0.55, y:2.5, w:5.75, h:1.6, fontSize:13, color:"A88050", align:"center", fontFace:"Microsoft YaHei", italic:true, margin:0
  });

  // 图谱特性说明
  const kgFeats = [
    {c:C.red,   t:"● 大事件节点", d:"深红色大圆（直径44px）+金色描边+发光阴影"},
    {c:C.gold,  t:"● 小事件节点", d:"金色小圆（直径16px）+红色描边"},
    {c:C.blue,  t:"— 顺承关系",   d:"蓝色实线，表示时序演进"},
    {c:C.red,   t:"— 因果关系",   d:"红色粗实线，表示直接因果"},
    {c:C.green, t:"-- 使能关系",  d:"绿色虚线，表示条件使能"},
  ];
  kgFeats.forEach((f,i) => {
    s.addText(f.t, { x:0.4, y:5.52+i*0.27, w:2.5, h:0.25, fontSize:11, color:f.c, bold:true, fontFace:"Microsoft YaHei", margin:0 });
    s.addText(f.d, { x:2.85, y:5.52+i*0.27, w:3.5, h:0.25, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
  });

  // 右：事理图谱
  secTitle(s, "事理图谱脉络展开视图", 6.8, 0.78, 6, C.blue);
  s.addShape(pres.shapes.RECTANGLE, { x:6.8, y:1.22, w:6.15, h:4.18, fill:{color:"F0E8D8"}, line:{color:"D0B090", width:1}, shadow:sh() });
  s.addText("[截图：事理图谱页面\n左侧时间轴+展开小事件列表+右侧事理关系链详情]", {
    x:7.0, y:2.5, w:5.75, h:1.6, fontSize:13, color:"A88050", align:"center", fontFace:"Microsoft YaHei", italic:true, margin:0
  });

  // 特性说明
  const tpFeats = [
    "① 左侧时间轴按序号排列18个大事件",
    "② 点击「展开小事件」查看子事件列表",
    "③ 右侧显示选中事件完整属性与事理关系链",
    "④ 「前因事件」与「后续影响」分类展示",
    "⑤ 点击关联事件可跳转至知识管理高亮显示",
  ];
  tpFeats.forEach((f,i) => {
    s.addText(f, { x:6.85, y:5.52+i*0.27, w:6.0, h:0.25, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 9: GraphRAG智能问答详解
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.cream };
  topBar(s); bottomBar(s);

  secTag(s, "05 · GraphRAG", 0.4, 0.2);
  s.addText("GraphRAG智能问答技术路线", { x:2.18, y:0.16, w:9, h:0.44, fontSize:22, color:C.red, bold:true, fontFace:"Microsoft YaHei", margin:0 });

  // 五步流程
  const steps5 = [
    {t:"用户提问",    d:"自然语言输入\n如：遵义会议\n为什么召开？",  c:C.navy},
    {t:"LLM解析",    d:"提取实体\n识别问题意图\n→ JSON结构化",    c:C.blue},
    {t:"图谱检索",   d:"Cypher多跳查询\nNeo4j事理图谱\n返回事理路径", c:"8B4010"},
    {t:"构建上下文", d:"路径格式化\n拼接为知识\n上下文Prompt",      c:C.green},
    {t:"生成回答",   d:"LLM基于图谱\n生成推理回答\n+引用路径",      c:C.redD},
  ];
  steps5.forEach((st,i) => {
    const sx = 0.35 + i*2.58;
    card(s, sx, 0.82, 2.46, 2.52);
    s.addShape(pres.shapes.RECTANGLE, { x:sx, y:0.82, w:2.46, h:0.5, fill:{color:st.c}, line:{color:st.c} });
    s.addText(st.t, { x:sx+0.06, y:0.87, w:2.34, h:0.4, fontSize:13, color:C.white, bold:true, align:"center", fontFace:"Microsoft YaHei", margin:0 });
    s.addText(st.d, { x:sx+0.1, y:1.42, w:2.28, h:1.76, fontSize:12, color:C.gray, align:"center", fontFace:"Microsoft YaHei", margin:0 });
    s.addShape(pres.shapes.OVAL, { x:sx+0.94, y:0.62, w:0.56, h:0.56, fill:{color:C.gold}, line:{color:C.gold} });
    s.addText(String(i+1), { x:sx+0.94, y:0.63, w:0.56, h:0.52, fontSize:18, color:C.dark, bold:true, align:"center", fontFace:"Arial Black", margin:0 });
    if (i<4) s.addText("▶", { x:sx+2.4, y:1.52, w:0.24, h:0.32, fontSize:14, color:C.gold, margin:0 });
  });

  // Cypher 示例
  secTitle(s, "Cypher查询示例（因果推理）", 0.35, 3.52, 5.8);
  s.addShape(pres.shapes.RECTANGLE, { x:0.35, y:3.98, w:5.8, h:2.92, fill:{color:"1A1A1A"}, line:{color:"333333"}, shadow:sh() });
  const code = [
    "// 查询导致「遵义会议」召开的前因事件",
    "MATCH (cause)-[:CAUSES|ENABLES]->(e:MajorEvent)",
    "WHERE e.name CONTAINS '遵义会议'",
    "RETURN cause.name AS 前因事件,",
    "       cause.timeSpan AS 时间,",
    "       type(r) AS 关系类型",
    "ORDER BY cause.eventId",
  ];
  code.forEach((ln,i) => {
    s.addText(ln, { x:0.52, y:4.08+i*0.38, w:5.55, h:0.34, fontSize:11, color: i===0?"6A9955":"4FC1FF", fontFace:"Consolas", margin:0 });
  });

  // 回答示例
  secTitle(s, "推理回答效果（示意）", 6.35, 3.52, 6.6, C.blue);
  card(s, 6.35, 3.98, 6.6, 2.92, "FFFAF2");
  s.addShape(pres.shapes.RECTANGLE, { x:6.35, y:3.98, w:6.6, h:0.42, fill:{color:C.navy}, line:{color:C.navy} });
  s.addText("🤖 红色文化智能问答助手  ·  推理问答模式", { x:6.45, y:4.0, w:6.4, h:0.36, fontSize:12, color:C.white, bold:true, fontFace:"Microsoft YaHei", margin:0 });
  s.addText("遵义会议的召开有深刻的事理逻辑：\n①【湘江战役】（因果）→ 中央红军伤亡惨重，博古李德战略失误引发全军质疑；\n②【通道转兵】（顺承）→ 否定中央苏区路线，政治局实际已转向正确路线；\n③【猴场会议】（使能）→ 确立渡江方针，为遵义会议召开创造条件。\n\n📍 推理路径：湘江战役 →[因果]→ 通道转兵 →[顺承]→ 遵义会议", {
    x:6.45, y:4.48, w:6.38, h:2.34, fontSize:11.5, color:C.gray, fontFace:"Microsoft YaHei", margin:0
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 10: 人物图谱 + 长征地图
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.cream };
  topBar(s); bottomBar(s);

  secTag(s, "04 · 界面展示", 0.4, 0.2);
  s.addText("人物图谱 & 长征地图模块", { x:2.18, y:0.16, w:9, h:0.44, fontSize:22, color:C.red, bold:true, fontFace:"Microsoft YaHei", margin:0 });

  // 左：人物图谱
  secTitle(s, "长征英雄人物图谱", 0.35, 0.78, 6, C.purp);
  s.addShape(pres.shapes.RECTANGLE, { x:0.35, y:1.22, w:6.15, h:3.88, fill:{color:"F0E8D8"}, line:{color:"D0B090"}, shadow:sh() });
  s.addText("[截图：人物图谱页面\n左侧人物卡片网格（毛泽东/朱德/周恩来/贺龙/徐向前/彭德怀）\n右侧人物详情：照片+职务+简介+参与事件列表]", {
    x:0.55, y:2.4, w:5.75, h:1.6, fontSize:12, color:"A88050", align:"center", fontFace:"Microsoft YaHei", italic:true, margin:0
  });

  const pFeats = [
    "✦ 人物照片（hby/hxc等）+简介",
    "✦ 参与事件列表联动（INVOLVED_IN关系查询）",
    "✦ 点击事件条目跳转至事理图谱高亮",
    "✦ 人物搜索过滤功能",
  ];
  pFeats.forEach((f,i) => {
    s.addText(f, { x:0.45, y:5.22+i*0.28, w:5.9, h:0.26, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
  });

  // 右：长征地图
  secTitle(s, "长征路线地图（ECharts geo）", 6.8, 0.78, 6, C.teal);
  s.addShape(pres.shapes.RECTANGLE, { x:6.8, y:1.22, w:6.15, h:3.88, fill:{color:"F0E8D8"}, line:{color:"D0B090"}, shadow:sh() });
  s.addText("[截图：长征地图页面\n中国地图+金色路线流动动画+大事件扩散标注点\n右侧选中「瑞金出发」事件详情卡片]", {
    x:7.0, y:2.4, w:5.75, h:1.6, fontSize:12, color:"A88050", align:"center", fontFace:"Microsoft YaHei", italic:true, margin:0
  });

  const mFeats = [
    "✦ ECharts geo真实地理坐标，精准标注13+关键事件",
    "✦ 金色流动路线动画（effectLines效果）",
    "✦ 大事件呼吸扩散动效（effectScatter）",
    "✦ 1934/1935/1936年时间筛选按钮",
  ];
  mFeats.forEach((f,i) => {
    s.addText(f, { x:6.85, y:5.22+i*0.28, w:6.0, h:0.26, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
  });

  // 学习推荐
  secTitle(s, "学习推荐模块（事理路径推荐）", 0.35, 5.72, 12.6, "8B4010");
  s.addShape(pres.shapes.RECTANGLE, { x:0.35, y:6.14, w:12.6, h:1.18, fill:{color:C.white}, line:{color:"E8D8C0"}, shadow:sh() });
  const recTypes = [
    {c:C.blue, t:"顺承推荐", d:"按FOLLOWS边推荐时序后继事件"},
    {c:C.red,  t:"因果推荐", d:"按CAUSES边推荐直接历史后果"},
    {c:C.green,t:"使能推荐", d:"按ENABLES边推荐被创造条件的事件"},
    {c:"8B4010",t:"链式探索",d:"点击推荐卡可持续深入探索事理链"},
  ];
  recTypes.forEach((r,i) => {
    const rx = 0.55 + i*3.15;
    s.addShape(pres.shapes.RECTANGLE, { x:rx, y:6.22, w:0.15, h:1.02, fill:{color:r.c}, line:{color:r.c} });
    s.addText(r.t, { x:rx+0.22, y:6.28, w:2.7, h:0.38, fontSize:13, color:r.c, bold:true, fontFace:"Microsoft YaHei", margin:0 });
    s.addText(r.d, { x:rx+0.22, y:6.68, w:2.7, h:0.42, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 11: 系统成果数据
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:"180806" };
  topBar(s, C.red); bottomBar(s, C.gold);

  secTag(s, "06 · 系统成果", 0.4, 0.2);
  s.addText("系统实现成果", { x:2.18, y:0.16, w:9, h:0.44, fontSize:22, color:C.goldL, bold:true, fontFace:"Microsoft YaHei", margin:0 });

  // 核心数据
  statCard(s, "18", "个",  "大事件节点",    0.35, 0.85, C.red);
  statCard(s, "55", "个",  "小事件节点",    2.95, 0.85, C.gold);
  statCard(s, "89+","条",  "事理关系边",    5.55, 0.85, C.blue);
  statCard(s, "19", "条",  "大事件间关系\n(推导生成)", 8.15, 0.85, C.green);
  statCard(s, "6",  "个",  "功能模块",      10.75, 0.85, C.purp);

  // 完成度进度条
  secTitle(s, "各模块完成情况", 0.35, 2.58, 12.5, C.goldL);
  const mods = [
    {n:"系统首页（登录+Hero+多版块滚动）",   p:100, c:C.green},
    {n:"知识管理（图谱可视化+CRUD弹窗）",    p:92,  c:C.green},
    {n:"事理图谱（时间轴脉络+事理链展示）",  p:90,  c:C.green},
    {n:"人物图谱（人物档案+参与事件联动）",  p:88,  c:C.green},
    {n:"长征地图（ECharts geo+流动路线）",   p:85,  c:C.blue},
    {n:"学习推荐（三类推荐+标签云+引导）",   p:82,  c:C.blue},
    {n:"智能问答（GraphRAG+纵向推理路径）",  p:78,  c:C.gold},
  ];
  mods.forEach((m,i) => {
    const my = 3.06 + i*0.6;
    s.addText(m.n, { x:0.35, y:my+0.06, w:4.4, h:0.38, fontSize:11, color:"C8B890", fontFace:"Microsoft YaHei", margin:0 });
    s.addShape(pres.shapes.RECTANGLE, { x:4.85, y:my+0.1, w:7.1, h:0.3, fill:{color:"2A1008"}, line:{color:"4A2010"} });
    s.addShape(pres.shapes.RECTANGLE, { x:4.85, y:my+0.1, w:7.1*m.p/100, h:0.3, fill:{color:m.c}, line:{color:m.c} });
    s.addText(`${m.p}%`, { x:12.04, y:my+0.06, w:0.6, h:0.38, fontSize:12, color:m.c, bold:true, align:"center", margin:0 });
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 12: 技术亮点与创新
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.cream };
  topBar(s); bottomBar(s);

  secTag(s, "06 · 技术亮点", 0.4, 0.2);
  s.addText("核心技术亮点与创新点", { x:2.18, y:0.16, w:9, h:0.44, fontSize:22, color:C.red, bold:true, fontFace:"Microsoft YaHei", margin:0 });

  const highlights = [
    {
      no:"亮点01", c:C.red,
      t:"事理图谱首次应用于红色历史文化领域",
      d:"现有事理图谱研究集中于金融、出行、安全等商业领域，本项目首次将事理图谱（顺承/因果/使能/包含）系统性应用于中国近现代革命史，填补了该领域的研究空白。构建的长征事理图谱通过「大事件间关系推导」算法自动生成19条大事件间逻辑关系，实现了从"存储历史"到"理解历史"的跨越。",
    },
    {
      no:"亮点02", c:C.blue,
      t:"自研GraphRAG推理链路精确对接事理本体",
      d:"有别于Microsoft GraphRAG（自动图构建，无法控制本体）和LangChain（复杂多跳Cypher不稳定），本项目自研五步GraphRAG链路：LLM实体提取→意图分类→Cypher图路径查询→上下文构建→LLM生成推理回答，完全对接预定义事理本体，推理路径可视化返回，实现高度可解释的历史问答。",
    },
    {
      no:"亮点03", c:C.green,
      t:"LLM辅助+专家校验的人机协同知识构建范式",
      d:"传统知识抽取成本极高（估算150人·时/专题）。本项目提出「LLM辅助初稿+专家精修」范式：Qwen2.5:7b通过少样本学习完成事件触发词识别和关系类型判断初稿，历史专业人员负责核实修正，使构建成本降低约65%，同时对"为……奠定基础""由此促成"等隐式历史关系表达具有更强识别能力。",
    },
    {
      no:"亮点04", c:"8B4010",
      t:"ISAD方法论规范化全程指导系统开发",
      d:"全程遵循信息系统分析与设计方法论：需求分析阶段以用例驱动方法识别三类用户角色；系统设计阶段以分层架构（数据层→图谱层→逻辑层→应用层）和UML时序图描述核心流程；数据库设计建立Neo4j本体约束与索引；工程实现层面采用RESTful API、参数化Cypher防注入、降级容错设计等规范化工程实践。",
    },
  ];

  highlights.forEach((h,i) => {
    const col = i%2, row = Math.floor(i/2);
    const hx = 0.35 + col*6.5, hy = 0.78 + row*3.3;
    card(s, hx, hy, 6.2, 3.1);
    s.addShape(pres.shapes.RECTANGLE, { x:hx, y:hy, w:6.2, h:0.52, fill:{color:h.c}, line:{color:h.c} });
    s.addText(`${h.no}`, { x:hx+0.1, y:hy+0.07, w:1.0, h:0.38, fontSize:13, color:C.goldL, bold:true, fontFace:"Arial Black", margin:0 });
    s.addText(h.t, { x:hx+1.0, y:hy+0.07, w:5.05, h:0.38, fontSize:13, color:C.white, bold:true, fontFace:"Microsoft YaHei", margin:0 });
    s.addText(h.d, { x:hx+0.15, y:hy+0.65, w:5.9, h:2.32, fontSize:11.5, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 13: 挑战与对策
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.cream };
  topBar(s); bottomBar(s);

  secTag(s, "06 · 挑战对策", 0.4, 0.2);
  s.addText("建设挑战与应对对策", { x:2.18, y:0.16, w:9, h:0.44, fontSize:22, color:C.red, bold:true, fontFace:"Microsoft YaHei", margin:0 });

  // 左：挑战
  secTitle(s, "核心建设挑战（四维分析）", 0.35, 0.78, 6);
  const chals = [
    {t:"知识表示瓶颈", d:"传统实体KG无法表达事件动态演化逻辑，"湘江战役→遵义会议"的因果链无法结构化表达"},
    {t:"历史文本抽取难", d:"史料叙事性强、关系隐含（"为……奠定基础"=使能关系），传统NLP方法难以准确识别"},
    {t:"多元用户需求矛盾", d:"学习者需可视化、教师需脉络展示、研究者需Cypher查询，单一架构难以满足"},
    {t:"LLM幻觉风险", d:"LLM直接历史问答可能生成错误史实，对思政教育场景不可接受"},
  ];
  chals.forEach((c,i) => {
    chalRow(s, c.t, c.d, 0.35, 1.28+i*1.48);
    card(s, 0.35+0.1, 1.28+i*1.48, 5.8, 1.32, "FFF5EA");
    s.addShape(pres.shapes.RECTANGLE, { x:0.35, y:1.28+i*1.48, w:0.06, h:1.32, fill:{color:C.red}, line:{color:C.red} });
    s.addText(c.t, { x:0.52, y:1.3+i*1.48, w:5.45, h:0.38, fontSize:13, color:C.red, bold:true, fontFace:"Microsoft YaHei", margin:0 });
    s.addText(c.d, { x:0.52, y:1.7+i*1.48, w:5.45, h:0.78, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
  });

  // 右：对策
  secTitle(s, "应对对策体系", 6.6, 0.78, 6.3, C.green);
  const sols = [
    {t:"✅ 事理图谱取代实体KG", d:"以动词性事件为节点、以顺承/因果/使能为边，天然表达历史叙事的动态逻辑", c:C.red},
    {t:"✅ LLM少样本+专家校验", d:"Qwen2.5生成初稿→历史专家审核，成本降低65%，同时保证领域准确性", c:C.blue},
    {t:"✅ 四层分离+模块化设计", d:"数据/图谱/逻辑/应用四层清晰分离，各层技术独立替换，满足多元用户需求", c:C.green},
    {t:"✅ GraphRAG锚定图谱事实", d:"LLM回答严格基于Neo4j图路径，推理路径可见可验证，幻觉率大幅降低", c:"8B4010"},
  ];
  sols.forEach((sl,i) => {
    card(s, 6.6, 1.28+i*1.48, 6.35, 1.32, C.white);
    s.addShape(pres.shapes.RECTANGLE, { x:6.6, y:1.28+i*1.48, w:0.06, h:1.32, fill:{color:sl.c}, line:{color:sl.c} });
    s.addText(sl.t, { x:6.75, y:1.3+i*1.48, w:6.1, h:0.38, fontSize:13, color:sl.c, bold:true, fontFace:"Microsoft YaHei", margin:0 });
    s.addText(sl.d, { x:6.75, y:1.7+i*1.48, w:6.1, h:0.78, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 14: 后续规划与展望
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.cream };
  topBar(s); bottomBar(s);

  secTag(s, "06 · 展望", 0.4, 0.2);
  s.addText("后续规划与系统展望", { x:2.18, y:0.16, w:9, h:0.44, fontSize:22, color:C.red, bold:true, fontFace:"Microsoft YaHei", margin:0 });

  // 近期（已规划）
  secTitle(s, "近期规划（已明确方向）", 0.35, 0.78, 6.0);
  const near = [
    {t:"GraphRAG推理链路深化",  d:"完善多跳因果路径准确率，引入路径重排序（Reranking）机制"},
    {t:"图谱专题扩展",          d:"将事理图谱从长征专题扩展至井冈山、延安等红色历史专题"},
    {t:"用户行为驱动推荐",      d:"在学习推荐中引入用户浏览历史，实现个性化学习路径规划"},
    {t:"RBAC权限控制",          d:"实现管理员/教师/学生三级角色权限，支持多用户并发"},
  ];
  near.forEach((n,i) => {
    card(s, 0.35, 1.25+i*1.42, 6.05, 1.28, "FFF5EA");
    s.addShape(pres.shapes.RECTANGLE, { x:0.35, y:1.25+i*1.42, w:0.06, h:1.28, fill:{color:C.gold}, line:{color:C.gold} });
    s.addShape(pres.shapes.OVAL, { x:0.3, y:1.3+i*1.42, w:0.44, h:0.44, fill:{color:C.gold}, line:{color:C.gold} });
    s.addText(String(i+1), { x:0.3, y:1.31+i*1.42, w:0.44, h:0.44, fontSize:16, color:C.white, bold:true, align:"center", fontFace:"Arial Black", margin:0 });
    s.addText(n.t, { x:0.88, y:1.32+i*1.42, w:5.42, h:0.38, fontSize:13, color:C.navy, bold:true, fontFace:"Microsoft YaHei", margin:0 });
    s.addText(n.d, { x:0.88, y:1.72+i*1.42, w:5.42, h:0.68, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
  });

  // 远期展望
  secTitle(s, "远期展望（技术前沿方向）", 6.6, 0.78, 6.3, C.blue);
  const far = [
    {icon:"🤖", t:"多模态红色文化图谱",  d:"将文字、图片、音频、影像等多模态历史档案统一表示到事理图谱中"},
    {icon:"🌐", t:"跨机构联邦化知识图谱",d:"将长征、井冈山、延安等多专题图谱通过联邦学习技术进行跨域融合"},
    {icon:"🎮", t:"VR/AR沉浸式体验",    d:"基于事理图谱叙事引擎，生成可交互的历史场景，支持沉浸式体验"},
    {icon:"📊", t:"GNN事件重要性评估",   d:"引入图神经网络对事件节点进行重要性评分，支持智能教学序列规划"},
  ];
  far.forEach((f,i) => {
    card(s, 6.6, 1.25+i*1.42, 6.35, 1.28, C.white);
    s.addText(f.icon, { x:6.65, y:1.3+i*1.42, w:0.68, h:0.88, fontSize:28, align:"center", margin:0 });
    s.addText(f.t, { x:7.4, y:1.32+i*1.42, w:5.4, h:0.38, fontSize:13, color:C.blue, bold:true, fontFace:"Microsoft YaHei", margin:0 });
    s.addText(f.d, { x:7.4, y:1.72+i*1.42, w:5.4, h:0.68, fontSize:11, color:C.gray, fontFace:"Microsoft YaHei", margin:0 });
  });
}

// ═══════════════════════════════════════════════════════════════
// Slide 15: 结束页
// ═══════════════════════════════════════════════════════════════
{
  const s = pres.addSlide();
  s.background = { color:C.dark };

  s.addShape(pres.shapes.RECTANGLE, { x:0, y:0, w:13.3, h:0.12, fill:{color:C.gold}, line:{color:C.gold} });
  s.addShape(pres.shapes.RECTANGLE, { x:0, y:7.38, w:13.3, h:0.12, fill:{color:C.gold}, line:{color:C.gold} });
  s.addShape(pres.shapes.RECTANGLE, { x:0, y:0.12, w:0.55, h:7.26, fill:{color:C.redD}, line:{color:C.redD} });
  s.addShape(pres.shapes.OVAL, { x:-1, y:-0.5, w:6.5, h:6.5, fill:{color:C.red, transparency:90}, line:{color:C.red, transparency:85} });
  s.addShape(pres.shapes.OVAL, { x:9.5, y:2.2, w:5.5, h:5.5, fill:{color:C.gold, transparency:92}, line:{color:C.gold, transparency:88} });

  s.addText("★", { x:0.8, y:1.4, w:0.55, h:0.55, fontSize:26, color:C.goldX, bold:true, margin:0 });
  s.addText("感谢聆听", { x:0.8, y:1.95, w:11, h:1.15, fontSize:58, color:C.white, bold:true, fontFace:"Microsoft YaHei", charSpacing:8, margin:0 });
  s.addText("THANK YOU", { x:0.8, y:3.0, w:8.5, h:0.55, fontSize:22, color:"806050", charSpacing:10, italic:true, margin:0 });
  s.addShape(pres.shapes.RECTANGLE, { x:0.8, y:3.65, w:7, h:0.04, fill:{color:C.gold, transparency:50}, line:{color:C.gold, transparency:50} });
  s.addText("Q & A", { x:0.8, y:3.82, w:5.5, h:0.72, fontSize:38, color:C.goldL, bold:true, charSpacing:14, fontFace:"Arial Black", margin:0 });
  s.addText("敬请批评指正", { x:0.8, y:4.6, w:5, h:0.38, fontSize:18, color:"C8B890", fontFace:"Microsoft YaHei", margin:0 });
  s.addText("基于事理图谱的红色文化数字化系统分析与设计", { x:0.8, y:5.22, w:9.5, h:0.36, fontSize:15, color:"C8B890", fontFace:"Microsoft YaHei", margin:0 });
  s.addText("信息系统分析与设计课程  ·  23数管1班  ·  湖北工业大学  ·  2025年5月", { x:0.8, y:5.6, w:9.5, h:0.32, fontSize:13, color:"806050", fontFace:"Microsoft YaHei", margin:0 });

  // 右侧信息卡
  s.addShape(pres.shapes.RECTANGLE, { x:9.9, y:1.5, w:3.0, h:5.4, fill:{color:"220E08"}, line:{color:"4A2010", width:0.5}, shadow:sh() });
  s.addShape(pres.shapes.RECTANGLE, { x:9.9, y:1.5, w:3.0, h:0.44, fill:{color:C.red}, line:{color:C.red} });
  s.addText("项目信息", { x:9.9, y:1.54, w:3.0, h:0.36, fontSize:13, color:C.white, bold:true, align:"center", fontFace:"Microsoft YaHei", margin:0 });
  const info = ["GKGS-master  v1.0","Neo4j + Vue3 + Flask","GraphRAG + Ollama","事理图谱 18+55+89","长征专题  全程覆盖","2025年5月完成"];
  info.forEach((t,i) => {
    s.addText(t, { x:10.05, y:2.08+i*0.72, w:2.7, h:0.56, fontSize:12, color:"C8B890", fontFace:"Consolas", margin:0 });
  });
}

// ═══ 写文件 ═══
const outPath = "/home/claude/GKGS-master最终答辩PPT.pptx";
pres.writeFile({ fileName: outPath }).then(() => {
  console.log("✅ PPT生成成功:", outPath);
}).catch(e => {
  console.error("❌", e.message);
  process.exit(1);
});