# GKGS 地学知识图谱服务平台 — 系统流程图集

---

## 一、系统整体架构流程图

```mermaid
graph TB
    subgraph 客户端["🖥️ 客户端层"]
        Browser["Web浏览器<br/>localhost:8000"]
    end

    subgraph 前端["📦 前端层 (Vue.js + MyWebUI)"]
        direction TB
        Router["Vue Router<br/>路由分发"]
        Login["_login.vue<br/>登录页"]
        Home["Home/index.vue<br/>首页门户"]
        KGView["KnowledgeGraph/index.vue<br/>知识图谱可视化"]
        EventView["EventLogicView/index.vue<br/>事理脉络视图"]
        QARobot["qarobot.vue<br/>智能问答"]
        CardList["list/card.vue<br/>数据推荐"]
        LongMarchMap["LongMarchMap/index.vue<br/>长征地图"]
        PersonKG["PersonKG/index.vue<br/>人物图谱"]
        KGManage["kgmanage_self.vue<br/>知识管理面板"]
        TongyongKG["tongyongkg.vue<br/>通用图谱组件"]
    end

    subgraph 后端["🔧 后端层 (Flask + Python)"]
        direction TB
        FlaskApp["Flask App (app.py)<br/>主路由控制器<br/>端口:5000"]
        Auth["认证模块<br/>login/register"]
        KGAPI["知识图谱API<br/>/manage/kg/*"]
        EventAPI["事件API<br/>/api/graph/*<br/>/api/events/*"]
        QAAPI["智能问答API<br/>/api/qa<br/>/bot"]
        RecommendAPI["数据推荐API<br/>/datarecommendation/*"]
        GuotuAPI["国土领域API<br/>/guotu/kg/*"]
        WelcomeAPI["欢迎页API<br/>/welcome/*"]
    end

    subgraph AI["🤖 AI智能层"]
        ChatBot["ChatBotGraph<br/>问答主控"]
        LLM["LLMInterface<br/>DeepSeek大模型"]
        KGAgent["KGAgent<br/>图谱查询代理"]
        RAG["RAGRetriever<br/>向量检索器"]
    end

    subgraph 数据["💾 数据存储层"]
        Neo4j[("Neo4j<br/>图数据库<br/>bolt://localhost:7687")]
        SQLite[("SQLite<br/>用户/产品数据<br/>instance/kgsql.db")]
        ChromaDB[("ChromaDB<br/>向量知识库<br/>chroma_db/")]
        FileData[("CSV/XLSX<br/>长征事件原始数据<br/>tableprocess/长征/")]
    end

    subgraph 构建["🏗️ 知识构建层"]
        KGConstruct["kgconstruct.py<br/>CSV→Neo4j图谱构建"]
        KGBuilder["knowledge_base_builder.py<br/>Neo4j→ChromaDB<br/>知识库构建"]
    end

    Browser -->|"HTTP请求"| Router
    Router --> Login
    Router --> Home
    Router --> KGView
    Router --> EventView
    Router --> QARobot
    Router --> CardList
    Router --> LongMarchMap
    Router --> PersonKG

    KGView --> TongyongKG
    KGView --> KGManage

    Login -->|"POST /login"| Auth
    Home -->|"GET /welcome/*"| WelcomeAPI
    KGView -->|"GET /datarecommendation/knowledgeGraph"| RecommendAPI
    KGManage -->|"CRUD /manage/kg/*"| KGAPI
    EventView -->|"GET /api/graph/*"| EventAPI
    QARobot -->|"POST /api/qa"| QAAPI
    CardList -->|"GET /datarecommendation/*"| RecommendAPI
    LongMarchMap -->|"GET /api/events/*"| EventAPI
    PersonKG -->|"GET /api/persons/*"| EventAPI

    Auth --> SQLite
    WelcomeAPI --> FileData

    KGAPI --> Neo4j
    EventAPI --> Neo4j
    RecommendAPI --> Neo4j
    RecommendAPI --> SQLite
    GuotuAPI --> Neo4j

    QAAPI --> ChatBot
    ChatBot --> LLM
    ChatBot --> KGAgent
    ChatBot --> RAG
    KGAgent --> Neo4j
    RAG --> ChromaDB
    LLM -->|"DeepSeek API"| DeepSeekCloud[("☁️ DeepSeek<br/>云端大模型")]

    KGConstruct -->|"读取CSV数据"| FileData
    KGConstruct -->|"写入图谱节点/关系"| Neo4j
    KGBuilder -->|"提取事件数据"| Neo4j
    KGBuilder -->|"向量化存储"| ChromaDB

    style 客户端 fill:#e1f5fe,stroke:#0288d1
    style 前端 fill:#fff3e0,stroke:#f57c00
    style 后端 fill:#e8f5e9,stroke:#388e3c
    style AI fill:#f3e5f5,stroke:#7b1fa2
    style 数据 fill:#fce4ec,stroke:#c62828
    style 构建 fill:#e0f2f1,stroke:#00695c
```

---

## 二、系统整体程序流程图

```mermaid
flowchart TD
    Start([系统启动]) --> StartNeo4j[启动 Neo4j 图数据库]
    StartNeo4j --> StartFlask[启动 Flask 后端<br/>python main.py]
    StartFlask --> InitDB[初始化 SQLite 数据库<br/>创建 User 表]
    InitDB --> CreateAdmin{admin用户<br/>是否存在?}
    CreateAdmin -->|否| AddAdmin[创建默认用户<br/>admin/123456]
    CreateAdmin -->|是| InitKG
    AddAdmin --> InitKG[连接 Neo4j 图数据库<br/>初始化 Kgdb 实例]
    InitKG --> InitQA[初始化 ChatBotGraph<br/>问答系统实例]
    InitQA --> InitLLM[初始化 LLMInterface<br/>连接 DeepSeek API]
    InitLLM --> InitRAG[初始化 RAGRetriever<br/>连接 ChromaDB]
    InitRAG --> LoadModel[加载 sentence-transformers<br/>Embedding 模型]
    LoadModel --> FlaskReady[Flask 服务就绪<br/>监听 0.0.0.0:5000]

    FlaskReady --> StartFrontend[启动前端开发服务器<br/>npm run serve :8000]
    StartFrontend --> FrontendReady[Vue 应用就绪<br/>监听 localhost:8000]

    FrontendReady --> UserAccess[用户访问<br/>localhost:8000]
    UserAccess --> RouteGuard{Vue Router<br/>路由守卫检查}

    RouteGuard -->|未登录| LoginPage[跳转登录页 /login]
    RouteGuard -->|已登录| TargetPage[加载目标页面]

    LoginPage --> UserLogin[用户输入账号密码]
    UserLogin --> LoginAPI[POST /login → Flask]
    LoginAPI --> VerifyUser{SQLite验证<br/>用户凭证}
    VerifyUser -->|成功| SetToken[设置 sessionStorage Token<br/>跳转 /layout]
    VerifyUser -->|失败| ShowError[显示错误信息]
    ShowError --> UserLogin

    SetToken --> TargetPage

    TargetPage --> LoadComponent{加载哪个<br/>页面组件?}

    LoadComponent -->|/welcome| WelcomePage[首页门户<br/>展示功能导航卡片]
    LoadComponent -->|/knowledge-management| KGPage[知识图谱页<br/>力导向图可视化]
    LoadComponent -->|/knowledge-graph| EventPage[事理脉络页<br/>时间轴事件展示]
    LoadComponent -->|/qa| QAPage[智能问答页<br/>对话机器人界面]
    LoadComponent -->|/recommend| RecommendPage[数据推荐页<br/>产品/事件推荐]
    LoadComponent -->|/persons| PersonPage[人物图谱页<br/>人物-事件关联]
    LoadComponent -->|/map| MapPage[长征地图页<br/>地理可视化]

    WelcomePage --> CallWelcomeAPI[调用 /welcome/* API]
    KGPage --> CallKGAPI[调用 /datarecommendation/knowledgeGraph]
    EventPage --> CallEventAPI[调用 /api/graph/full + /api/events/*]
    QAPage --> CallQAAPI[调用 POST /api/qa]
    RecommendPage --> CallRecommendAPI[调用 /datarecommendation/*]
    PersonPage --> CallPersonAPI[调用 /api/persons/*]
    MapPage --> CallMapAPI[调用 /api/events/with-location]

    CallKGAPI --> Neo4jQuery[(Neo4j查询)]
    CallEventAPI --> Neo4jQuery
    CallRecommendAPI --> Neo4jQuery
    CallPersonAPI --> Neo4jQuery
    CallMapAPI --> Neo4jQuery

    CallQAAPI --> QAPipeline[进入智能问答管道]
    QAPipeline --> IntentRecog[Step1: 意图识别]
    IntentRecog --> BranchIntent{意图类型?}
    BranchIntent -->|kg_query| GenCypher[Step2a: LLM生成Cypher]
    BranchIntent -->|rag_query| VectorSearch[Step2b: ChromaDB向量检索]
    BranchIntent -->|chat| DirectAnswer[Step2c: 直接LLM对话]
    GenCypher --> ExecCypher[KGAgent执行Cypher]
    ExecCypher --> Neo4jQuery
    VectorSearch --> ChromaQuery[(ChromaDB检索)]
    ExecCypher --> GenAnswer[Step3: LLM生成最终答案]
    ChromaQuery --> GenAnswer
    DirectAnswer --> GenAnswer
    GenAnswer --> ReturnQA[返回答案+图谱数据]

    Neo4jQuery --> ReturnData[返回JSON数据]
    ChromaQuery --> ReturnData
    ReturnData --> RenderUI[前端渲染UI组件<br/>ECharts图表/列表/卡片]
    ReturnQA --> RenderUI

    RenderUI --> UserInteract{用户交互?}
    UserInteract -->|点击节点| ExpandNode[展开子图/详情面板]
    UserInteract -->|搜索事件| SearchEvent[事件搜索API]
    UserInteract -->|管理操作| CRUD_Op[增删改节点/关系]
    UserInteract -->|切换页面| RouteGuard

    ExpandNode --> Neo4jQuery
    SearchEvent --> Neo4jQuery
    CRUD_Op --> Neo4jQuery

    style Start fill:#4caf50,color:#fff
    style FlaskReady fill:#4caf50,color:#fff
    style FrontendReady fill:#4caf50,color:#fff
    style RenderUI fill:#2196f3,color:#fff
    style Neo4jQuery fill:#ff9800,color:#fff
    style QAPipeline fill:#9c27b0,color:#fff
```

---

## 三、核心功能程序流程图

### 3.1 用户认证流程

```mermaid
flowchart TD
    A([用户访问系统]) --> B{已登录?}
    B -->|是| C[进入主页 /layout]
    B -->|否| D[跳转登录页 /login]

    D --> E[输入用户名和密码]
    E --> F[点击登录]
    F --> G[POST /login<br/>发送JSON凭证]

    G --> H["Flask app.py<br/>login()处理"]
    H --> I["utilsql.hasUser()<br/>查询SQLite User表"]

    I --> J{查询结果?}
    J -->|返回1| K[验证成功<br/>返回 code=200]
    J -->|返回2| L[密码错误<br/>返回 code=401]
    J -->|返回0| M[用户不存在<br/>返回 code=401]

    K --> N[前端设置<br/>sessionStorage Token]
    N --> O["Vue Router守卫释放<br/>跳转 /layout"]
    O --> P[加载主布局和子页面]

    L --> Q[显示'密码错误'提示]
    M --> R[显示'用户不存在'提示]
    Q --> E
    R --> E

    D --> S[点击注册]
    S --> T[输入用户名和密码]
    T --> U[POST /register]
    U --> V{用户是否已存在?}
    V -->|是| W[返回'用户已存在']
    V -->|否| X["utilsql.addUser()<br/>写入SQLite"]
    X --> Y[注册成功<br/>跳回登录页]
    W --> T
    Y --> E

    style K fill:#4caf50,color:#fff
    style X fill:#4caf50,color:#fff
    style L fill:#f44336,color:#fff
    style M fill:#f44336,color:#fff
```

### 3.2 知识图谱管理 CRUD 流程

```mermaid
flowchart TD
    Start([进入知识管理页面]) --> InitKG["GET /manage/kg/getInitNode<br/>获取初始图谱数据"]

    InitKG --> QueryMajor["Neo4j: MATCH (s:MajorEvent)<br/>-[:CONTAINS]->(m:MinorEvent)"]
    QueryMajor --> ReturnInit["返回节点+关系列表<br/>{data: nodes[], links: links[]}"]
    ReturnInit --> RenderGraph["前端 ECharts 力导向图<br/>渲染初始图谱"]

    RenderGraph --> UserAction{用户操作?}

    UserAction -->|"查询节点"| SearchNode["GET /manage/kg/matchNode<br/>?label=X&whereAttribute=Y"]
    SearchNode --> KgdbMatch["Kgdb.matchNode()<br/>MATCH (n:label {attr}) RETURN n"]
    KgdbMatch --> UpdateGraph["更新图谱展示"]

    UserAction -->|"查看详情"| GetDetail["GET /manage/kg/getNodeInformation<br/>?nodeid=X"]
    GetDetail --> KgdbInfo["Kgdb.getNodeInformation()<br/>MATCH (n) WHERE id(n)=X RETURN n"]
    KgdbInfo --> ShowDetail["右侧面板展示<br/>节点属性详情"]

    UserAction -->|"创建节点"| CreateNode["GET /manage/kg/createNode<br/>?label=X&attribute=Y"]
    CreateNode --> KgdbAdd["Kgdb.addNode()<br/>CREATE (n:label {attr}) RETURN n"]
    KgdbAdd --> RefreshGraph["刷新图谱"]

    UserAction -->|"修改节点"| UpdateNode["GET /manage/kg/setNode<br/>?id=X&attribute=Y"]
    UpdateNode --> KgdbSet["Kgdb.setNode()<br/>MATCH (n) SET n+={attr}"]
    KgdbSet --> RefreshGraph

    UserAction -->|"删除节点"| DeleteNode["GET /manage/kg/delNode<br/>?id=X"]
    DeleteNode --> KgdbDel["Kgdb.delNode()<br/>DETACH DELETE n"]
    KgdbDel --> RefreshGraph

    UserAction -->|"创建关系"| CreateEdge["GET /manage/kg/createEdge<br/>?hid=X&tid=Y&type=R"]
    CreateEdge --> KgdbAddEdge["Kgdb.addedge()<br/>CREATE (n1)-[r:R]->(n2)"]
    KgdbAddEdge --> RefreshGraph

    UserAction -->|"查询关系"| SearchEdge["GET /manage/kg/matchEdge<br/>?type=R&whereAttribute=Y"]
    SearchEdge --> KgdbMatchEdge["Kgdb.matchEdge()<br/>MATCH (n1)-[r:R]->(n2) RETURN *"]
    KgdbMatchEdge --> UpdateGraph

    UserAction -->|"删除关系"| DeleteEdge["GET /manage/kg/delEdge<br/>?id=X"]
    DeleteEdge --> KgdbDelEdge["Kgdb.delEdge()<br/>MATCH ()-[r]-() DELETE r"]
    KgdbDelEdge --> RefreshGraph

    UserAction -->|"展开子图"| ExpandNode["GET /guotu/kg/update_from_nodeid<br/>?id=X"]
    ExpandNode --> KgdbExpand["Kgdb.nodeReNodeId()<br/>MATCH (n1)-[r]->(n2) WHERE id(n1)=X"]
    KgdbExpand --> MergeGraph["合并子图数据<br/>更新图谱"]

    UserAction -->|"原始Cypher"| RunCypher["GET /manage/kg/runCypher<br/>?cypher=..."]
    RunCypher --> KgdbCypher["Kgdb.runCypher()<br/>直接执行Cypher语句"]
    KgdbCypher --> ReturnResult["返回执行结果"]

    UpdateGraph --> RenderGraph
    RefreshGraph --> RenderGraph
    MergeGraph --> RenderGraph

    style Start fill:#2196f3,color:#fff
    style RenderGraph fill:#4caf50,color:#fff
```

### 3.3 智能问答系统流程 (核心AI管道)

```mermaid
flowchart TD
    Start(["用户输入问题"]) --> InputQ["前端 qarobot.vue<br/>用户输入框"]
    InputQ --> SendAPI["POST /api/qa<br/>{question, mode}"]

    SendAPI --> ModeCheck{mode 参数?}

    ModeCheck -->|"mode='fast'"| FastMode["快速模式"]
    FastMode --> FastLLM["调用 llm_service.chat()<br/>直接LLM对话"]
    FastLLM --> FastFallback{返回为空?}
    FastFallback -->|是| FallbackQA["回退: chatBot.chat_main()"]
    FastFallback -->|否| ReturnFast["返回 fast-llm 答案"]
    FallbackQA --> ReturnFast

    ModeCheck -->|"mode='reason'"| ReasonMode["推理模式<br/>完整KG+RAG管道"]

    ReasonMode --> Step1["⏐ Step1: 意图识别 ⏐<br/>llm.intent_recognition(question, history)"]
    Step1 --> BuildPrompt1["构建System Prompt<br/>说明kg_query/rag_query/chat区别"]
    BuildPrompt1 --> CallLLM1["调用 DeepSeek API<br/>temperature=0.1"]
    CallLLM1 --> ParseIntent["解析返回结果<br/>识别为3种意图之一"]

    ParseIntent --> IntentBranch{意图类型?}

    IntentBranch -->|"kg_query<br/>知识图谱查询"| Step2a["⏐ Step2a: KG查询路径 ⏐"]
    Step2a --> GenCypher["llm.generate_cypher(question)<br/>根据KG Schema生成Cypher"]
    GenCypher --> BuildPrompt2["构建System Prompt<br/>含完整Neo4j Schema<br/>(节点/关系/属性)"]
    BuildPrompt2 --> CallLLM2["调用 DeepSeek API<br/>temperature=0.1"]
    CallLLM2 --> ParseCypher["解析返回的Cypher语句<br/>提取MATCH/CALL开头行"]
    ParseCypher --> HasCypher{生成成功?}
    HasCypher -->|失败/NO_QUERY| EmptyKG["返回空KG结果"]
    HasCypher -->|成功| ExecCypher["kg_agent.query(cyphers)<br/>逐条执行Cypher"]
    ExecCypher --> Neo4jExec["Neo4j: 执行查询<br/>返回结构化数据"]
    Neo4jExec --> KGResult["获得 KG结构化结果<br/>List[Dict]"]
    EmptyKG --> ExtractEntities["从问题中提取<br/>实体关键词"]

    IntentBranch -->|"rag_query<br/>知识库检索"| Step2b["⏐ Step2b: RAG检索路径 ⏐"]
    Step2b --> CheckRAG{ChromaDB<br/>是否为空?}
    CheckRAG -->|为空| FallbackKG["回退到KG查询<br/>_handle_kg_query()"]
    CheckRAG -->|不为空| DoRAG["retriever.get_context(question, top_k=3)"]
    DoRAG --> GetEmbed["获取问题向量<br/>sentence-transformers encode"]
    GetEmbed --> ChromaSearch["ChromaDB.query()<br/>余弦相似度检索"]
    ChromaSearch --> FormatContext["格式化检索结果<br/>拼接为上下文字符串"]
    FormatContext --> RAGResult["获得 RAG上下文<br/>String"]
    FallbackKG --> KGResult

    IntentBranch -->|"chat<br/>闲聊对话"| Step2c["⏐ Step2c: 闲聊路径 ⏐"]
    Step2c --> SkipRetrieval["跳过知识检索<br/>kg_result=None<br/>rag_context=None"]

    KGResult --> Step3["⏐ Step3: 生成最终答案 ⏐"]
    RAGResult --> Step3
    SkipRetrieval --> Step3
    EmptyKG --> Step3
    ExtractEntities --> ExtractEntityGraph["获取图谱可视化数据<br/>chatBot.get_graph_data()"]

    Step3 --> BuildAnswerPrompt["构建答案生成Prompt<br/>融合: KG结果+RAG上下文+对话历史"]
    BuildAnswerPrompt --> CallLLM3["调用 DeepSeek API<br/>temperature=0.3 (问答)<br/>temperature=0.7 (闲聊)"]
    CallLLM3 --> FinalAnswer["获得自然语言答案"]

    FinalAnswer --> UpdateHistory["更新对话历史<br/>保留最近10轮"]
    UpdateHistory --> BuildPath["构建推理路径<br/>_build_reasoning_path()<br/>优先级: CAUSES>ENABLES>FOLLOWS"]
    BuildPath --> FormatNodes["格式化节点/关系为前端格式<br/>_format_graph_nodes/links()"]

    FormatNodes --> APIResponse["返回完整JSON:<br/>{answer, path, relatedNodes,<br/> relatedLinks, source}"]
    APIResponse --> FrontRender["前端渲染:<br/>- 左侧对话气泡<br/>- 右侧知识卡片<br/>- 右下图谱子图"]

    ReturnFast --> FrontRender
    FrontRender --> WaitNext(["等待下一个问题"])

    style Step1 fill:#ff9800,color:#fff
    style Step2a fill:#2196f3,color:#fff
    style Step2b fill:#9c27b0,color:#fff
    style Step2c fill:#607d8b,color:#fff
    style Step3 fill:#4caf50,color:#fff
    style FrontRender fill:#00bcd4,color:#fff
```

### 3.4 事理脉络视图流程 (EventLogicView)

```mermaid
flowchart TD
    Start([用户进入事理脉络页<br/>/knowledge-graph]) --> Mount["EventLogicView/index.vue<br/>组件挂载"]

    Mount --> CheckNeo4j{Neo4j<br/>是否可用?}

    CheckNeo4j -->|可用| LoadReal["加载真实数据"]
    CheckNeo4j -->|不可用| LoadDemo["加载静态演示数据<br/>demo.js 内置数据"]

    LoadReal --> CallFull["GET /api/graph/full<br/>获取完整事理图谱"]
    CallFull --> Neo4jFull["Neo4j:<br/>MATCH (n:MajorEvent|MinorEvent)<br/>MATCH (a)-[r]->(b)"]
    Neo4jFull --> ReturnFull["返回 {nodes, links}<br/>含 大事件→小事件 层级"]

    LoadReal --> CallMajor["GET /api/events/major<br/>获取大事件列表"]
    CallMajor --> Neo4jMajor["Neo4j:<br/>MATCH (n:MajorEvent) RETURN n<br/>ORDER BY coalesce(n.seq)"]
    Neo4jMajor --> ReturnMajor["返回 MajorEvent[]"]

    LoadReal --> CallMajorRel["GET /api/events/majorRelations<br/>获取大事件间关系"]
    CallMajorRel --> Neo4jMajorRel["Neo4j:<br/>MATCH (a:MajorEvent)-[r]->(b:MajorEvent)<br/>WHERE type(r)<>'CONTAINS'"]
    Neo4jMajorRel --> ReturnMajorRel["返回大事件间<br/>顺承/因果/使能关系"]

    ReturnFull --> BuildTimeline["构建时间轴视图"]
    ReturnMajor --> BuildTimeline
    ReturnMajorRel --> BuildRelChains["构建事件关系链"]

    BuildTimeline --> RenderTimeline["渲染左侧<br/>时间轴面板"]
    BuildRelChains --> RenderChains["渲染中间<br/>事理逻辑关系图"]

    RenderTimeline --> ShowMajorEvents["展示大事件卡片<br/>按时间/序号排列"]
    ShowMajorEvents --> UserClickMajor{用户点击<br/>大事件?}
    UserClickMajor -->|是| ExpandMinor["展开该大事件<br/>包含的小事件列表"]

    ExpandMinor --> CallMinorAPI["GET /api/events/minor-by-major/{id}"]
    CallMinorAPI --> Neo4jMinor["Neo4j:<br/>MATCH (m:MajorEvent)-[:CONTAINS]->(n:MinorEvent)"]
    Neo4jMinor --> ShowMinorList["展示小事件列表<br/>含时间/地点/指挥官"]

    ShowMinorList --> UserClickMinor{用户点击<br/>小事件?}
    UserClickMinor -->|是| ShowMinorDetail["GET /api/events/minorDetail<br/>获取小事件详情+关联实体"]
    ShowMinorDetail --> Neo4jDetail["Neo4j:<br/>MATCH (m:MinorEvent)-[r]->(t)<br/>RETURN m, type(r), labels(t)"]
    Neo4jDetail --> RenderDetail["右侧详情面板<br/>展示属性+关联实体"]

    UserClickMinor -->|否| UserClickRel{用户点击<br/>关系连线?}
    UserClickRel -->|是| ShowRelInfo["展示关系详情<br/>类型/源事件/目标事件"]
    ShowRelInfo --> HighlightPath["高亮关联路径<br/>顺承=绿/因果=橙/使能=蓝"]

    LoadDemo --> BuildTimeline

    RenderDetail --> EventCRUD{管理操作?}
    EventCRUD -->|新建事件| CreateEventAPI["POST /api/nodes<br/>创建 MajorEvent/MinorEvent"]
    EventCRUD -->|编辑事件| UpdateEventAPI["PUT /api/nodes/{id}<br/>更新事件属性"]
    EventCRUD -->|删除事件| DeleteEventAPI["DELETE /api/nodes/{id}<br/>删除事件+关联关系"]
    EventCRUD -->|新建关系| CreateRelAPI["POST /api/relations<br/>创建 FOLLOWS/CAUSES/ENABLES"]

    CreateEventAPI --> RefreshTimeline["刷新时间轴"]
    UpdateEventAPI --> RefreshTimeline
    DeleteEventAPI --> RefreshTimeline
    CreateRelAPI --> RefreshTimeline

    RefreshTimeline --> BuildTimeline

    style Start fill:#2196f3,color:#fff
    style BuildTimeline fill:#ff9800,color:#fff
    style RenderTimeline fill:#4caf50,color:#fff
    style RenderDetail fill:#9c27b0,color:#fff
```

### 3.5 数据推荐流程

```mermaid
flowchart TD
    Start([进入数据推荐页<br/>/recommend]) --> Mount["list/card.vue<br/>组件挂载"]

    Mount --> LoadKG["GET /datarecommendation/<br/>knowledgeGraphEnhanced<br/>获取增强版事理图谱"]

    LoadKG --> Neo4jEnhanced["Neo4j三连查:<br/>1. MATCH (s:MajorEvent)-[:CONTAINS]->(m:MinorEvent)<br/>2. MATCH (m1)-[FOLLOWS|CAUSES|ENABLES]->(m2)<br/>3. MATCH (m)-[r]->(e:非Event实体)"]

    Neo4jEnhanced --> BuildEnhanced["构建增强图谱<br/>- 大事件节点(symbolSize=50)<br/>- 小事件节点(symbolSize=35)<br/>- 实体节点(symbolSize=25)<br/>- 含逻辑关系+属性关系"]

    BuildEnhanced --> RenderEnhanced["ECharts渲染<br/>完整事理关系网络"]

    RenderEnhanced --> UserClick{用户点击节点?}

    UserClick -->|点击大事件| ExpandMajor["GET /datarecommendation/<br/>productKgClick?id=S_xxx"]
    ExpandMajor --> QueryMinors["Neo4j:<br/>MATCH (s:MajorEvent)-[:CONTAINS]->(m:MinorEvent)<br/>返回其下所有小事件"]
    QueryMinors --> AddMinors["图谱追加小事件节点<br/>逐一展示"]

    UserClick -->|点击小事件| ExpandMinor["GET /datarecommendation/<br/>productKgClick?id=M_xxx"]
    ExpandMinor --> QueryEntities["Neo4j:<br/>MATCH (m:MinorEvent {eventId})-[:LOCATED_AT<br/>|COMMANDED_BY|PARTICIPATED_BY<br/>|HAS_SPECIFIC_TIME|IS_TYPE]->(t)"]
    QueryEntities --> AddEntities["图谱追加关联实体<br/>地点/指挥官/部队/时间"]

    UserClick -->|查看推荐| ShowRecommend["GET /api/recommend/{event_id}"]
    ShowRecommend --> QueryRecommend["Neo4j:<br/>MATCH (a)-[r:FOLLOWS|CAUSES|ENABLES]->(b)<br/>按关系类型分组返回"]
    QueryRecommend --> GroupByType["按关系类型分组:<br/>FOLLOWS=顺承(蓝)<br/>CAUSES=因果(红)<br/>ENABLES=使能(绿)"]
    GroupByType --> ShowRecommendCards["展示推荐事件卡片<br/>含类型标签+事件概要"]

    UserClick -->|搜索事件| SearchEvent["GET /api/events/search?q=xxx"]
    SearchEvent --> SearchNeo4j["Neo4j 模糊搜索:<br/>WHERE n.name CONTAINS $kw"]
    SearchNeo4j --> ShowSearchResults["展示搜索结果列表"]

    AddMinors --> RenderEnhanced
    AddEntities --> RenderEnhanced
    ShowRecommendCards --> RenderEnhanced
    ShowSearchResults --> RenderEnhanced

    style Start fill:#2196f3,color:#fff
    style BuildEnhanced fill:#ff9800,color:#fff
    style RenderEnhanced fill:#4caf50,color:#fff
    style ShowRecommendCards fill:#9c27b0,color:#fff
```

### 3.6 RAG 知识库构建流程

```mermaid
flowchart TD
    Start([构建知识库]) --> Script["执行 build_knowledge_base.py"]

    Script --> InitBuilder["初始化 KnowledgeBaseBuilder"]
    InitBuilder --> ConnectNeo4j["连接 Neo4j<br/>bolt://localhost:7687"]

    ConnectNeo4j --> ExtractEvents["提取事件节点<br/>MATCH (n:MajorEvent|MinorEvent)<br/>RETURN n.name, n.content, n.description"]
    ExtractEvents --> ExtractRelations["提取关系数据<br/>MATCH (a)-[r]->(b)<br/>RETURN a.name, type(r), b.name"]
    ExtractRelations --> ExtractEntities["提取关联实体<br/>Location/Commander/RedArmy/<br/>EnemyArmy/TimeSpan"]

    ExtractEntities --> FormatDocs["格式化为文档对象<br/>{id, text, metadata}"]
    FormatDocs --> ExampleDoc["文档示例:<br/>id: 'event_遵义会议'<br/>text: '遵义会议是...'<br/>metadata: {source:'kg', type:'MinorEvent'}"]

    ExampleDoc --> InitChroma["初始化 RAGRetriever<br/>连接 ChromaDB"]
    InitChroma --> GetOrCreate{ChromaDB<br/>集合是否存在?}
    GetOrCreate -->|存在| LoadCollection["加载已有集合<br/>kg_qa_knowledge"]
    GetOrCreate -->|不存在| CreateCollection["创建新集合<br/>kg_qa_knowledge"]

    LoadCollection --> LoadEmbedModel["加载 Embedding 模型<br/>sentence-transformers<br/>paraphrase-multilingual-MiniLM-L12-v2"]
    CreateCollection --> LoadEmbedModel

    LoadEmbedModel --> BatchEmbed["分批向量化<br/>batch_size=100"]
    BatchEmbed --> ForEachBatch["对每批文档:"]
    ForEachBatch --> GetVectors["model.encode(texts)<br/>生成768维向量"]
    GetVectors --> AddToChroma["collection.add()<br/>ids + embeddings + documents + metadatas"]
    AddToChroma --> MoreBatches{还有更多批次?}
    MoreBatches -->|是| ForEachBatch
    MoreBatches -->|否| BuildComplete["知识库构建完成"]

    BuildComplete --> VerifyRAG["验证: retriever.count()<br/>确认文档数量"]
    VerifyRAG --> Ready["ChromaDB就绪<br/>等待问答查询"]

    Ready --> OnQuery["用户发起问答"]
    OnQuery --> QueryVector["get_embedding(question)<br/>问题向量化"]
    QueryVector --> SimilarSearch["collection.query()<br/>余弦相似度 Top-K"]
    SimilarSearch --> ReturnContext["返回相关文档片段<br/>作为LLM上下文"]

    style Start fill:#2196f3,color:#fff
    style BuildComplete fill:#4caf50,color:#fff
    style Ready fill:#ff9800,color:#fff
```

### 3.7 批量导入流程 (CSV/XLSX → Neo4j)

```mermaid
flowchart TD
    Start([数据批量导入]) --> Source["原始数据文件<br/>tableprocess/长征/<br/>- 大小事件总表.csv<br/>- 大小事件间关系.xlsx<br/>- 人物职务对照表.xlsx"]

    Source --> ReadData["kgconstruct.py<br/>读取CSV/XLSX数据"]
    ReadData --> ForwardFill["数据预处理<br/>pandas ffill() 前向填充<br/>处理稀疏表格数据"]

    ForwardFill --> BuildNodes["构建节点数据"]
    BuildNodes --> MajorNodes["创建 MajorEvent 节点<br/>属性: eventId, name<br/>content, seq"]
    BuildNodes --> MinorNodes["创建 MinorEvent 节点<br/>属性: eventId, name, content<br/>time, location, commander<br/>troops, description"]
    BuildNodes --> EntityNodes["创建实体节点<br/>Location, Commander, Position<br/>RedArmy, EnemyArmy<br/>TimeSpan, EventType"]

    MajorNodes --> WriteNeo4j["批量写入 Neo4j<br/>kgdb.g.run(cypher)"]
    MinorNodes --> WriteNeo4j
    EntityNodes --> WriteNeo4j

    WriteNeo4j --> BuildRelations["构建关系数据"]
    BuildRelations --> ContainRels["CONTAINS 关系<br/>(MajorEvent)→(MinorEvent)<br/>属性: seq序号"]
    BuildRelations --> LogicRels["事理逻辑关系<br/>FOLLOWS 顺承<br/>CAUSES 因果<br/>ENABLES 使能"]
    BuildRelations --> AttrRels["属性关系<br/>LOCATED_AT 位于<br/>COMMANDED_BY 指挥<br/>PARTICIPATED_BY 参与<br/>HAS_SPECIFIC_TIME 时间<br/>IS_TYPE 类型<br/>BELONGS_TO 属于<br/>HOLDS_POSITION 任职"]
    BuildRelations --> InvolveRels["INVOLVED_IN 关系<br/>人物→事件参与"]

    ContainRels --> WriteRels["批量写入关系<br/>kgdb.g.run(cypher)"]
    LogicRels --> WriteRels
    AttrRels --> WriteRels
    InvolveRels --> WriteRels

    WriteRels --> VerifyImport["验证导入结果<br/>- MATCH (n) RETURN count(n)<br/>- MATCH ()-[r]->() RETURN count(r)"]
    VerifyImport --> ImportDone["导入完成<br/>Neo4j 知识图谱就绪"]

    ImportDone --> WebImport["Web端批量导入<br/>/manage/kg/xlsxFileLoad"]
    WebImport --> Upload["前端上传 XLSX/CSV 文件"]
    Upload --> ParseFile["pandas 解析文件<br/>read_excel/read_csv"]
    ParseFile --> Preview["返回数据预览<br/>to_dict('records')"]
    Preview --> ConfirmImport["用户确认导入"]
    ConfirmImport --> WebCreate["/manage/kg/xlsxCreateKg<br/>kgdb.load_xlsx()"]
    WebCreate --> WriteNeo4j

    style Start fill:#2196f3,color:#fff
    style WriteNeo4j fill:#ff9800,color:#fff
    style WriteRels fill:#ff9800,color:#fff
    style ImportDone fill:#4caf50,color:#fff
```

---

## 四、核心数据模型

```mermaid
erDiagram
    MajorEvent {
        string eventId PK "大事件ID"
        string name "事件名称"
        string content "事件内容"
        int seq "排序序号"
    }

    MinorEvent {
        string eventId PK "小事件ID"
        string name "事件名称"
        string content "事件内容"
        string description "事件描述"
        string time "发生时间"
        string location "发生地点"
        string commander "指挥官"
        string troops "参战部队"
        string eventType "事件类型"
    }

    Location {
        string name "地点名称"
    }

    Commander {
        string name "指挥官姓名"
    }

    Position {
        string name "职务名称"
    }

    RedArmy {
        string name "红军部队名称"
    }

    EnemyArmy {
        string name "敌军部队名称"
    }

    TimeSpan {
        string name "时间区间"
    }

    EventType {
        string name "事件类型名称"
    }

    Person {
        string name "人物姓名"
    }

    User {
        int id PK
        string username
        string password
    }

    MajorEvent ||--o{ MinorEvent : "CONTAINS (包含)"
    MinorEvent ||--o| Location : "LOCATED_AT (位于)"
    MinorEvent ||--o| Commander : "COMMANDED_BY (指挥)"
    MinorEvent ||--o| RedArmy : "PARTICIPATED_BY (参战)"
    MinorEvent ||--o| EnemyArmy : "PARTICIPATED_BY (参战)"
    MinorEvent ||--o| TimeSpan : "HAS_SPECIFIC_TIME (时间)"
    MinorEvent ||--o| EventType : "IS_TYPE (类型)"
    MinorEvent ||--o| MajorEvent : "BELONGS_TO (属于)"
    Commander ||--o| Position : "HOLDS_POSITION (任职)"
    MinorEvent ||--o| MinorEvent : "FOLLOWS (顺承)"
    MinorEvent ||--o| MinorEvent : "CAUSES (因果)"
    MinorEvent ||--o| MinorEvent : "ENABLES (使能)"
    Person ||--o| MinorEvent : "INVOLVED_IN (参与)"
    MajorEvent ||--o| MajorEvent : "FOLLOWS/CAUSES/ENABLES"
```

---

## 五、技术栈总览

| 层级 | 技术 | 说明 |
|------|------|------|
| **前端框架** | Vue.js 2.6 + @xdh/my (MyWebUI) | 企业级中后台框架 |
| **UI组件** | ElementUI + ECharts | 界面组件 + 图表/图谱可视化 |
| **后端框架** | Python Flask 2.0 | RESTful API 服务 |
| **图数据库** | Neo4j 4.x (py2neo驱动) | 知识图谱存储与查询 |
| **关系数据库** | SQLite (SQLAlchemy ORM) | 用户认证 + 产品元数据 |
| **向量数据库** | ChromaDB | RAG 知识库向量检索 |
| **大模型** | DeepSeek API (OpenAI SDK) | 意图识别/Cypher生成/答案生成 |
| **Embedding** | sentence-transformers | 文本向量化 (768维) |
| **静态服务** | Node.js Express | 生产环境静态资源部署 |
| **地理处理** | geopandas | 地理空间数据处理 |
