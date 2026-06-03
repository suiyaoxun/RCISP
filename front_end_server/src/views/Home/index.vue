<template>
  <div class="home-page" ref="homePage">

    <!-- ═══ 版块1: Hero Banner ═══ -->
    <section class="section hero-section">
      <!-- 背景：渐变+粒子canvas -->
      <canvas ref="particleCanvas" class="particle-canvas"></canvas>
      <div class="hero-bg-gradient"></div>

      <!-- 主内容 -->
      <div class="hero-content">
        <!-- 顶部装饰：五角星 -->
        <div class="hero-stars">
          <span class="star" v-for="i in 5" :key="i">★</span>
        </div>

        <!-- 主标题（打字机效果） -->
        <h1 class="hero-title">
          <span class="title-cn">{{ displayTitle }}</span>
          <span class="cursor" :class="{blink: titleDone}">|</span>
        </h1>
        <p class="hero-subtitle-en">
          Red Culture Intelligent Knowledge Service System
        </p>
        <p class="hero-tagline">
          <span class="tag-item">📜 事理图谱驱动</span>
          <span class="tag-sep">·</span>
          <span class="tag-item">🧠 智能推理问答</span>
          <span class="tag-sep">·</span>
          <span class="tag-item">🎯 红色文化传承</span>
        </p>

        <!-- CTA按钮组 -->
        <div class="hero-actions">
          <button class="btn-hero-primary" @click="goTo('/knowledge-graph')">
            <span>探索事理图谱</span>
            <span class="btn-arrow">→</span>
          </button>
          <button class="btn-hero-secondary" @click="goTo('/qa')">
            <span>智能问答</span>
          </button>
        </div>

        <!-- 底部滚动提示 -->
        <div class="scroll-hint" @click="scrollToNext">
          <span>向下探索</span>
          <div class="scroll-arrow">↓</div>
        </div>
      </div>

      <!-- 右侧装饰图：红军剪影 SVG -->
      <div class="hero-deco">
        <div class="deco-circle-outer">
          <div class="deco-circle-inner">
            <div class="deco-emblem">
              <div class="emblem-text">为人民服务</div>
            </div>
          </div>
        </div>
        <!-- 数据浮动卡片 -->
        <div class="float-card card-1">
          <div class="fc-num">18</div>
          <div class="fc-label">大事件</div>
        </div>
        <div class="float-card card-2">
          <div class="fc-num">55</div>
          <div class="fc-label">小事件</div>
        </div>
        <div class="float-card card-3">
          <div class="fc-num">GraphRAG</div>
          <div class="fc-label">智能推理</div>
        </div>
      </div>
    </section>

    <!-- ═══ 版块2: 数据概览 ═══ -->
    <section class="section stats-section" ref="statsSection">
      <div class="section-inner">
        <div class="section-header" data-animate="fadeInUp">
          <div class="sec-label">系统概况</div>
          <h2 class="sec-title">红色文化知识图谱数据全览</h2>
          <div class="sec-line"></div>
        </div>

        <div class="stats-grid" data-animate="fadeInUp" style="--delay:0.2s">
          <div class="stat-card" v-for="stat in statsData" :key="stat.key"
               @mouseenter="stat.hovered=true" @mouseleave="stat.hovered=false">
            <div class="stat-icon">{{ stat.icon }}</div>
            <div class="stat-num">
              <span class="count-num" :data-target="stat.value">{{ stat.displayed }}</span>
              <span class="stat-unit">{{ stat.unit }}</span>
            </div>
            <div class="stat-label">{{ stat.label }}</div>
            <div class="stat-desc">{{ stat.desc }}</div>
            <div class="stat-bar">
              <div class="stat-bar-fill" :style="{width: stat.hovered ? '100%' : '60%'}"></div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ═══ 版块3: 事理图谱预览 ═══ -->
    <section class="section graph-preview-section" ref="graphSection">
      <div class="section-inner graph-layout">
        <!-- 左：说明文字 -->
        <div class="graph-left" data-animate="fadeInLeft">
          <div class="sec-label">核心技术</div>
          <h2 class="sec-title-light">事理图谱<br>让历史脉络清晰可见</h2>
          <p class="graph-desc">
            以长征历史为样本，构建包含<strong>因果</strong>、<strong>顺承</strong>、
            <strong>使能</strong>等事理关系的知识图谱，揭示历史事件背后的演化逻辑。
          </p>

          <!-- 关系类型说明 -->
          <div class="rel-list">
            <div class="rel-item" v-for="rel in relTypes" :key="rel.type"
                 @click="highlightRel(rel.type)">
              <span class="rel-dot" :style="{background: rel.color}"></span>
              <span class="rel-name" :style="{color: rel.color}">{{ rel.label }}</span>
              <span class="rel-ex">{{ rel.example }}</span>
            </div>
          </div>

          <button class="btn-explore" @click="goTo('/knowledge-graph')">
            进入完整图谱 →
          </button>
        </div>

        <!-- 右：迷你ECharts预览图 -->
        <div class="graph-right" data-animate="fadeInRight">
          <div ref="miniGraph" class="mini-graph"></div>
          <div class="graph-caption">点击节点查看事件详情</div>
        </div>
      </div>
    </section>

    <!-- ═══ 版块4: 功能模块导航 ═══ -->
    <section class="section features-section" ref="featuresSection">
      <div class="section-inner">
        <div class="section-header" data-animate="fadeInUp">
          <div class="sec-label">功能导航</div>
          <h2 class="sec-title">系统核心功能</h2>
          <div class="sec-line"></div>
        </div>

        <div class="features-grid" data-animate="fadeInUp" style="--delay:0.15s">
          <div class="feature-card" v-for="(feat, i) in features" :key="feat.key"
               :style="{'--delay': `${i * 0.1}s`}"
               @click="goTo(feat.path)"
               @mouseenter="feat.active=true"
               @mouseleave="feat.active=false">
            <div class="fc-bg" :style="{background: feat.gradient}"></div>
            <div class="fc-icon">{{ feat.icon }}</div>
            <div class="fc-content">
              <div class="fc-title">{{ feat.title }}</div>
              <div class="fc-subtitle">{{ feat.subtitle }}</div>
              <ul class="fc-points">
                <li v-for="p in feat.points" :key="p">{{ p }}</li>
              </ul>
            </div>
            <div class="fc-footer">
              <span class="fc-link">进入功能</span>
              <span class="fc-arrow" :class="{active: feat.active}">→</span>
            </div>
            <div class="fc-num-deco">0{{ i+1 }}</div>
          </div>
        </div>
      </div>
    </section>

    <!-- ═══ 版块5: 长征历史时间轴 ═══ -->
    <section class="section timeline-section" ref="timelineSection">
      <div class="section-inner">
        <div class="section-header light" data-animate="fadeInUp">
          <div class="sec-label-light">历史脉络</div>
          <h2 class="sec-title-light">长征事理时间轴</h2>
          <div class="sec-line-light"></div>
          <p class="sec-desc-light">沿着事件演化链，重走长征路</p>
        </div>

        <div class="timeline-wrapper" data-animate="fadeInUp" style="--delay:0.2s">
          <div class="timeline-track" ref="timelineTrack"
               @wheel.prevent="onTimelineWheel">
            <div class="tl-line"></div>

            <div class="tl-item"
                 v-for="(event, i) in timelineEvents"
                 :key="event.id"
                 :class="{active: activeEvent===event.id, above: i%2===0, below: i%2===1}"
                 :style="{left: `${i * 200 + 60}px`}"
                 @click="selectEvent(event)">
              <div class="tl-dot" :class="event.type">
                <div class="tl-dot-inner"></div>
              </div>
              <div class="tl-label">
                <div class="tl-date">{{ event.date }}</div>
                <div class="tl-name">{{ event.name }}</div>
              </div>
              <div class="tl-rel-badge" v-if="event.relToNext"
                   :style="{color: getRelColor(event.relToNext)}">
                {{ event.relToNext }}
              </div>
            </div>
          </div>

          <div class="timeline-hint">← 鼠标滚轮横向滚动 →</div>
        </div>

        <transition name="expand">
          <div class="event-detail-panel" v-if="selectedEvent">
            <div class="edp-left">
              <div class="edp-type-badge" :class="selectedEvent.type">
                {{ selectedEvent.type==='major' ? '大事件' : '小事件' }}
              </div>
              <h3 class="edp-name">{{ selectedEvent.name }}</h3>
              <div class="edp-meta">
                <span>📅 {{ selectedEvent.date }}</span>
                <span v-if="selectedEvent.location">📍 {{ selectedEvent.location }}</span>
              </div>
              <p class="edp-desc">{{ selectedEvent.desc }}</p>
            </div>
            <div class="edp-right">
              <div class="edp-relations-title">相关事理关系</div>
              <div class="edp-rel-item" v-for="rel in selectedEvent.relations" :key="rel.target">
                <span class="edp-rel-type" :style="{color: getRelColor(rel.type)}">
                  {{ rel.type }}
                </span>
                <span class="edp-rel-arrow">→</span>
                <span class="edp-rel-target">{{ rel.target }}</span>
              </div>
            </div>
            <button class="edp-close" @click="selectedEvent=null">×</button>
          </div>
        </transition>
      </div>
    </section>

    <!-- ═══ 版块6: 知识动态 ═══ -->
    <section class="section news-section" ref="newsSection">
      <div class="section-inner news-layout">
        <div class="news-left" data-animate="fadeInLeft">
          <div class="sec-label">知识动态</div>
          <h2 class="sec-title">最新历史知识更新</h2>
          <div class="sec-line"></div>

          <div class="news-list">
            <div class="news-item" v-for="item in newsItems" :key="item.id"
                 @click="goTo('/knowledge-graph')">
              <div class="ni-date">{{ item.date }}</div>
              <div class="ni-content">
                <div class="ni-tag" :style="{color: item.color, borderColor: item.color}">
                  {{ item.tag }}
                </div>
                <div class="ni-title">{{ item.title }}</div>
                <div class="ni-desc">{{ item.desc }}</div>
              </div>
              <div class="ni-arrow">→</div>
            </div>
          </div>
        </div>

        <div class="news-right" data-animate="fadeInRight">
          <div class="rank-header">
            <span class="rank-title">🔥 热门事件</span>
            <span class="rank-sub">点击次数排行</span>
          </div>
          <div class="rank-list">
            <div class="rank-item" v-for="(item, i) in rankItems" :key="item.id"
                 @click="goTo('/knowledge-graph')">
              <div class="rank-num" :class="`rank-${i+1}`">{{ i+1 }}</div>
              <div class="rank-content">
                <div class="rank-name">{{ item.name }}</div>
                <div class="rank-bar-wrap">
                  <div class="rank-bar" :style="{width: item.pct+'%', background: item.color}"></div>
                </div>
              </div>
              <div class="rank-count">{{ item.count }}</div>
            </div>
          </div>

          <div class="quick-entries">
            <div class="qe-title">快速入口</div>
            <div class="qe-grid">
              <div class="qe-item" v-for="qe in quickEntries" :key="qe.key"
                   @click="goTo(qe.path)">
                <span class="qe-icon">{{ qe.icon }}</span>
                <span class="qe-label">{{ qe.label }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ═══ 版块7: 页脚 ═══ -->
    <footer class="home-footer">
      <div class="footer-inner">
        <div class="footer-left">
          <div class="footer-logo">
            <span class="fl-icon">⭐</span>
            <span class="fl-title">红色文化智能知识服务系统</span>
          </div>
          <p class="footer-desc">
            基于事理图谱技术，构建红色历史知识服务平台<br>
            传承革命精神，赓续红色血脉
          </p>
          <div class="footer-tags">
            <span class="ft-tag">事理图谱</span>
            <span class="ft-tag">GraphRAG</span>
            <span class="ft-tag">Neo4j</span>
            <span class="ft-tag">红色文化</span>
          </div>
        </div>
        <div class="footer-right">
          <div class="footer-links">
            <div class="fl-group" v-for="group in footerLinks" :key="group.title">
              <div class="fl-group-title">{{ group.title }}</div>
              <a class="fl-link" v-for="link in group.links" :key="link.label"
                 @click="goTo(link.path)">{{ link.label }}</a>
            </div>
          </div>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© 2025 红色文化智能知识服务系统（GKGS-master）</span>
        <span>信息系统分析与设计课程项目</span>
      </div>
    </footer>

  </div>
</template>

<script>
import * as echarts from 'echarts';
import axios from 'axios';

export default {
  name: 'HomePage',

  data() {
    return {
      displayTitle: '',
      titleDone: false,
      fullTitle: '红色文化智能知识服务系统',

      statsData: [
        { key:'events',  icon:'🏛',  value:18,   displayed:0,  unit:'个', label:'大事件节点',   desc:'长征全程18个主要历史阶段',        hovered:false },
        { key:'minor',   icon:'📌',  value:55,   displayed:0,  unit:'个', label:'小事件节点',   desc:'具体历史行动与关键决策',           hovered:false },
        { key:'rels',    icon:'🔗',  value:89,   displayed:0,  unit:'条', label:'事理关系边',   desc:'因果·顺承·使能三类逻辑关系',      hovered:false },
        { key:'persons', icon:'👤',  value:24,   displayed:0,  unit:'位', label:'历史人物',     desc:'参与长征的核心指挥官与英雄',       hovered:false },
      ],

      relTypes: [
        { type:'FOLLOWS', label:'顺承关系', color:'#1A6EB5', example:'湘江战役 → 通道转兵' },
        { type:'CAUSES',  label:'因果关系', color:'#C0281A', example:'战略失误 → 惨烈伤亡' },
        { type:'ENABLES', label:'使能关系', color:'#1A8050', example:'遵义会议 → 战略转变' },
      ],

      features: [
        {
          key: 'kg', icon: '🗺️', title: '知识管理', subtitle: '图谱数据录入与维护',
          path: '/knowledge-management',
          gradient: 'linear-gradient(135deg, rgba(192,40,26,0.08), rgba(224,160,32,0.05))',
          points: ['事件节点增删改查', '事理关系可视化编辑', 'Cypher自定义查询'],
          active: false,
        },
        {
          key: 'graph', icon: '✨', title: '事理图谱', subtitle: '历史事件演化可视化',
          path: '/knowledge-graph',
          gradient: 'linear-gradient(135deg, rgba(26,110,181,0.08), rgba(192,40,26,0.05))',
          points: ['力导向图交互展示', '关系类型颜色区分', '时间轴联动筛选'],
          active: false,
        },
        {
          key: 'qa', icon: '🧠', title: '智能问答', subtitle: 'GraphRAG推理问答',
          path: '/qa',
          gradient: 'linear-gradient(135deg, rgba(26,128,80,0.08), rgba(224,160,32,0.05))',
          points: ['自然语言历史问题', '事理路径可视化推理', '多跳因果链追踪'],
          active: false,
        },
        {
          key: 'persons', icon: '👤', title: '人物图谱', subtitle: '长征英雄人物',
          path: '/persons',
          gradient: 'linear-gradient(135deg, rgba(212,148,10,0.08), rgba(192,40,26,0.05))',
          points: ['核心人物卡片', '人物事件关联', '红色英雄档案'],
          active: false,
        },
        {
          key: 'map', icon: '🗺️', title: '长征地图', subtitle: '历史路线可视化',
          path: '/map',
          gradient: 'linear-gradient(135deg, rgba(26,110,181,0.08), rgba(192,40,26,0.05))',
          points: ['路线节点标注', '长征关键站点', '事件地理分布'],
          active: false,
        },
        {
          key: 'rec', icon: '📚', title: '学习推荐', subtitle: '个性化事件链推荐',
          path: '/recommend',
          gradient: 'linear-gradient(135deg, rgba(112,64,160,0.08), rgba(192,40,26,0.05))',
          points: ['沿事理关系推荐学习', '热门历史事件排行', '个性化学习路径'],
          active: false,
        },
      ],

      timelineEvents: [
        { id:'CZ-01', type:'major', date:'1934.10',      name:'序幕与准备',    location:'瑞金',   relToNext:'顺承', desc:'中央苏区进行扩红与物资筹集，红7军团北上抗日先遣队出发。', relations:[{type:'顺承',target:'长征开始'}] },
        { id:'CZ-02', type:'major', date:'1934.10-11',   name:'突破封锁线',   location:'赣南',   relToNext:'顺承', desc:'中央红军从瑞金出发，相继突破国民党第一、二、三道封锁线。', relations:[{type:'顺承',target:'湘江战役'},{type:'因果',target:'战略失误'}] },
        { id:'CZ-03', type:'major', date:'1934.11',      name:'湘江战役',     location:'湘江',   relToNext:'因果', desc:'中央红军付出巨大牺牲强渡湘江，突破第四道封锁线，人员锐减。', relations:[{type:'因果',target:'通道转兵'},{type:'顺承',target:'通道转兵'}] },
        { id:'CZ-04', type:'major', date:'1934.12',      name:'通道转兵',     location:'通道',   relToNext:'顺承', desc:'占领通道城后实施战略转兵，召开黎平会议决定向黔北发展。', relations:[{type:'顺承',target:'遵义会议'}] },
        { id:'CZ-05', type:'major', date:'1935.01',      name:'遵义会议',     location:'遵义',   relToNext:'使能', desc:'政治局扩大会议，纠正"左"倾错误，确立毛泽东领导地位，是历史转折点。', relations:[{type:'使能',target:'四渡赤水'},{type:'因果',target:'战略转变'}] },
        { id:'CZ-06', type:'major', date:'1935.01-05',   name:'四渡赤水',     location:'赤水河', relToNext:'顺承', desc:'毛泽东指挥红军四渡赤水，灵活机动，跳出重围，展现高超军事艺术。', relations:[{type:'顺承',target:'巧渡金沙江'}] },
        { id:'CZ-07', type:'major', date:'1935.05',      name:'巧渡金沙江',   location:'金沙江', relToNext:'顺承', desc:'红军巧渡金沙江，彻底摆脱国民党军队围追堵截，取得战略主动。', relations:[{type:'顺承',target:'强渡大渡河'}] },
        { id:'CZ-08', type:'major', date:'1935.05-06',   name:'强渡大渡河',   location:'大渡河', relToNext:'顺承', desc:'飞夺泸定桥，强渡大渡河，创造了人类战争史上的奇迹。', relations:[{type:'顺承',target:'翻越雪山'}] },
        { id:'CZ-09', type:'major', date:'1935.06-08',   name:'翻雪山过草地', location:'四川',   relToNext:'顺承', desc:'翻越夹金山等雪山，穿越茫茫草地，条件极为艰苦，意志坚如钢铁。', relations:[{type:'顺承',target:'会宁会师'}] },
        { id:'CZ-10', type:'major', date:'1936.10',      name:'三军会师',     location:'会宁',   relToNext:null,   desc:'红军一、二、四方面军在甘肃会宁会师，长征胜利结束。', relations:[] },
      ],
      activeEvent: null,
      selectedEvent: null,

      newsItems: [
        { id:1, date:'2025-04', tag:'图谱更新', color:'#C0281A', title:'长征事理图谱新增55条小事件节点', desc:'覆盖从序幕准备到三军会师的完整历史脉络…' },
        { id:2, date:'2025-03', tag:'功能上线', color:'#1A6EB5', title:'GraphRAG智能问答模块正式上线', desc:'支持"为什么"型历史推理问题，返回可视化推理路径…' },
        { id:3, date:'2025-02', tag:'数据收录', color:'#1A8050', title:'人物关系图谱新增24位长征核心人物', desc:'包括指挥官、政委、战斗英雄等多类历史人物档案…' },
        { id:4, date:'2025-01', tag:'研究成果', color:'#7040A0', title:'基于事理图谱的红色文化推荐算法研究', desc:'沿FOLLOWS/CAUSES边构建个性化学习路径推荐…' },
      ],

      rankItems: [
        { id:'CZ-05', name:'遵义会议', count:2847, pct:100, color:'#C0281A' },
        { id:'CZ-03', name:'湘江战役', count:2314, pct:81,  color:'#E0A020' },
        { id:'CZ-06', name:'四渡赤水', count:1986, pct:70,  color:'#1A6EB5' },
        { id:'CZ-08', name:'飞夺泸定桥', count:1743, pct:61, color:'#1A8050' },
        { id:'CZ-10', name:'三军会师', count:1521, pct:53,  color:'#7040A0' },
      ],

      quickEntries: [
        { key:'graph', icon:'✨', label:'事理图谱', path:'/knowledge-graph' },
        { key:'qa',    icon:'🧠', label:'智能问答', path:'/qa' },
        { key:'persons', icon:'👤', label:'人物图谱', path:'/persons' },
        { key:'map',   icon:'🗺️', label:'长征地图', path:'/map' },
        { key:'rec',   icon:'📚', label:'学习推荐', path:'/recommend' },
        { key:'km',    icon:'📋', label:'知识管理', path:'/knowledge-management' },
      ],

      footerLinks: [
        { title:'功能模块', links:[
          { label:'知识管理', path:'/knowledge-management' },
          { label:'事理图谱', path:'/knowledge-graph' },
          { label:'智能问答', path:'/qa' },
          { label:'学习推荐', path:'/recommend' },
        ]},
        { title:'关于系统', links:[
          { label:'系统介绍', path:'/welcome' },
          { label:'技术架构', path:'/welcome' },
          { label:'数据来源', path:'/welcome' },
        ]},
      ],
    };
  },

  mounted() {
    this.startTypingEffect();
    this.initParticles();
    this.initMiniGraph();
    this.startCountAnimation();
    this.initScrollAnimations();
    this.loadGraphDataForMini();
  },

  beforeDestroy() {
    if (this.particleAnim) cancelAnimationFrame(this.particleAnim);
    if (this.miniChart) { this.miniChart.dispose(); this.miniChart = null; }
  },

  methods: {
    startTypingEffect() {
      let i = 0;
      const type = () => {
        if (i <= this.fullTitle.length) {
          this.displayTitle = this.fullTitle.slice(0, i++);
          setTimeout(type, 120);
        } else {
          this.titleDone = true;
        }
      };
      setTimeout(type, 400);
    },

    initParticles() {
      const canvas = this.$refs.particleCanvas;
      if (!canvas) return;
      const ctx = canvas.getContext('2d');
      canvas.width = canvas.offsetWidth;
      canvas.height = canvas.offsetHeight;

      const particles = Array.from({ length: 60 }, () => ({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        r: Math.random() * 2 + 0.5,
        dx: (Math.random() - 0.5) * 0.4,
        dy: (Math.random() - 0.5) * 0.4,
        opacity: Math.random() * 0.5 + 0.2,
      }));

      const draw = () => {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        particles.forEach(p => {
          ctx.beginPath();
          ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(255, 215, 0, ${p.opacity})`;
          ctx.fill();
          p.x += p.dx; p.y += p.dy;
          if (p.x < 0 || p.x > canvas.width)  p.dx *= -1;
          if (p.y < 0 || p.y > canvas.height) p.dy *= -1;
        });
        this.particleAnim = requestAnimationFrame(draw);
      };
      draw();
    },

    initMiniGraph() {
      const dom = this.$refs.miniGraph;
      if (!dom) return;
      this.miniChart = echarts.init(dom);
    },

    async loadGraphDataForMini() {
      try {
        const { data } = await axios.get('/api/graph/full');
        const nodes = (data.nodes || [])
          .filter(n => n.label === 'MajorEvent')
          .slice(0, 12)
          .map(n => ({
            id: String(n.eventId), name: n.name,
            symbolSize: 36,
            itemStyle: { color:'#C0281A', borderColor:'#E0A020', borderWidth:2, shadowBlur:10, shadowColor:'rgba(192,40,26,0.5)' },
            label: { show:true, color:'#3A1508', fontSize:10, fontWeight:700, fontFamily:'"Source Han Serif CN",serif', backgroundColor:'rgba(253,244,231,0.8)', borderRadius:3, padding:[2,4] },
          }));
        const nodeIds = new Set(nodes.map(n => n.id));
        const links = (data.links || [])
          .filter(l => nodeIds.has(String(l.source)) && nodeIds.has(String(l.target)) && l.type !== 'CONTAINS')
          .map(l => ({
            source: String(l.source), target: String(l.target),
            lineStyle: {
              color: l.type==='CAUSES' ? '#C0281A' : l.type==='ENABLES' ? '#1A8050' : '#1A6EB5',
              width: l.type==='CAUSES' ? 2.5 : 1.5, curveness: 0.2, opacity: 0.8,
            },
          }));

        this.miniChart.setOption({
          backgroundColor: 'transparent',
          series: [{
            type:'graph', layout:'force',
            data: nodes, links: links,
            roam: true, draggable: true,
            force: { repulsion:120, edgeLength:80, gravity:0.05 },
            emphasis: { focus:'adjacency' },
          }]
        });

        this.miniChart.on('click', params => {
          if (params.dataType === 'node') {
            const ev = this.timelineEvents.find(e => e.id === params.data.id);
            if (ev) this.selectEvent(ev);
          }
        });
      } catch (e) {
        this.renderMiniGraphStatic();
      }
    },

    renderMiniGraphStatic() {
      if (!this.miniChart) return;
      const names = ['序幕准备','突破封锁','湘江战役','遵义会议','四渡赤水','巧渡金沙','飞夺泸定','三军会师'];
      const nodes = names.map((n, i) => ({
        id: String(i), name: n, symbolSize: i===3?46:34,
        itemStyle: { color: i===3?'#E0A020':'#C0281A', borderColor:'#E0A020', borderWidth:2, shadowBlur:i===3?16:8, shadowColor:'rgba(192,40,26,0.5)' },
        label: { show:true, color:'#3A1508', fontSize:10, fontWeight:700, backgroundColor:'rgba(253,244,231,0.8)', borderRadius:3, padding:[2,4] },
      }));
      const links = [
        {source:'0',target:'1',lineStyle:{color:'#1A6EB5',width:1.5,curveness:0.1}},
        {source:'1',target:'2',lineStyle:{color:'#1A6EB5',width:1.5,curveness:0.1}},
        {source:'2',target:'3',lineStyle:{color:'#C0281A',width:2.5,curveness:0.2}},
        {source:'3',target:'4',lineStyle:{color:'#1A8050',width:2,curveness:0.15}},
        {source:'4',target:'5',lineStyle:{color:'#1A6EB5',width:1.5,curveness:0.1}},
        {source:'5',target:'6',lineStyle:{color:'#1A6EB5',width:1.5,curveness:0.1}},
        {source:'6',target:'7',lineStyle:{color:'#1A6EB5',width:1.5,curveness:0.1}},
      ];
      this.miniChart.setOption({
        backgroundColor:'transparent',
        series:[{type:'graph',layout:'force',data:nodes,links,roam:true,draggable:true,force:{repulsion:100,edgeLength:70,gravity:0.08},emphasis:{focus:'adjacency'}}]
      });
    },

    startCountAnimation() {
      const observer = new IntersectionObserver(entries => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            this.statsData.forEach(stat => {
              let start = 0;
              const end = stat.value;
              const step = Math.ceil(end / 40);
              const timer = setInterval(() => {
                start = Math.min(start + step, end);
                stat.displayed = start;
                if (start >= end) clearInterval(timer);
              }, 30);
            });
            observer.disconnect();
          }
        });
      }, { threshold: 0.3 });
      this.$nextTick(() => {
        const el = this.$refs.statsSection;
        if (el) observer.observe(el);
      });
    },

    initScrollAnimations() {
      const observer = new IntersectionObserver(entries => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            entry.target.classList.add('animated');
          }
        });
      }, { threshold: 0.15, rootMargin: '0px 0px -60px 0px' });

      this.$nextTick(() => {
        document.querySelectorAll('[data-animate]').forEach(el => observer.observe(el));
        document.querySelectorAll('.anim-item').forEach(el => observer.observe(el));
      });
    },

    onTimelineWheel(e) {
      const track = this.$refs.timelineTrack;
      if (track) track.scrollLeft += e.deltaY;
    },

    selectEvent(event) {
      this.activeEvent = event.id;
      this.selectedEvent = this.selectedEvent && this.selectedEvent.id === event.id ? null : event;
    },

    getRelColor(type) {
      const m = { '顺承':'#1A6EB5', '因果':'#C0281A', '使能':'#1A8050', 'FOLLOWS':'#1A6EB5', 'CAUSES':'#C0281A', 'ENABLES':'#1A8050' };
      return m[type] || '#8A8A7A';
    },

    goTo(path) { this.$router.push(path).catch(() => {}); },
    scrollToNext() { window.scrollBy({ top: window.innerHeight, behavior: 'smooth' }); },
    highlightRel(type) { /* 可扩展：高亮迷你图中对应类型的边 */ },
  },
};
</script>

<style scoped>
.home-page {
  width: 100%;
  overflow-x: hidden;
  font-family: "Source Han Sans CN", "PingFang SC", sans-serif;
}

.section { width: 100%; position: relative; }
.section-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 80px 40px;
}

[data-animate],
.anim-item {
  opacity: 0;
  transform: translateY(30px);
  transition: opacity 0.7s ease, transform 0.7s ease;
  transition-delay: var(--delay, 0s);
}
[data-animate].animated,
.anim-item.animated {
  opacity: 1;
  transform: none;
}
[data-animate='fadeInLeft'] { transform: translateX(-30px); }
[data-animate='fadeInLeft'].animated { transform: none; }
[data-animate='fadeInRight'] { transform: translateX(30px); }
[data-animate='fadeInRight'].animated { transform: none; }

.hero-section {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 80px;
  background: linear-gradient(135deg, #B5390A 0%, #D4600A 25%, #E8920A 55%, #F0C040 100%);
  position: relative;
  overflow: hidden;
}

.particle-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.hero-bg-gradient {
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at 30% 60%, rgba(255,255,255,0.08) 0%, transparent 60%);
  pointer-events: none;
}

.hero-content {
  position: relative;
  z-index: 2;
  flex: 1;
  max-width: 620px;
}

.hero-stars {
  display: flex;
  gap: 6px;
  margin-bottom: 16px;
}
.star {
  color: #FFD700;
  font-size: 22px;
  text-shadow: 0 0 10px rgba(255,215,0,0.6);
  animation: starPulse 2s ease-in-out infinite;
}
.star:nth-child(n+2) { font-size: 14px; margin-top: 4px; }
@keyframes starPulse { 0%,100%{opacity:1} 50%{opacity:0.7} }

.hero-title {
  font-size: clamp(32px, 3.2vw, 52px);
  font-weight: 900;
  color: #fff;
  font-family: "Source Han Serif CN", STSong, serif;
  letter-spacing: 0.04em;
  line-height: 1.2;
  margin-bottom: 12px;
  text-shadow: 0 2px 20px rgba(0,0,0,0.3);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.cursor { color: #FFD700; animation: none; }
.cursor.blink { animation: blink 1s step-end infinite; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0} }

.hero-subtitle-en {
  font-size: 15px;
  color: rgba(255,255,255,0.82);
  letter-spacing: 0.08em;
  margin-bottom: 10px;
}

.hero-tagline {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  color: rgba(255,255,255,0.9);
  margin-bottom: 36px;
}
.tag-item { background: rgba(255,255,255,0.15); padding: 4px 12px; border-radius: 14px; backdrop-filter: blur(4px); }
.tag-sep   { color: rgba(255,255,255,0.5); }

.hero-actions { display: flex; gap: 14px; margin-bottom: 48px; }
.btn-hero-primary {
  display: flex; align-items: center; gap: 8px;
  padding: 13px 32px;
  background: #fff;
  color: #C0281A;
  border: none; border-radius: 8px;
  font-size: 15px; font-weight: 700;
  cursor: pointer; transition: all 0.2s;
  box-shadow: 0 4px 20px rgba(0,0,0,0.2);
}
.btn-hero-primary:hover { transform: translateY(-2px); box-shadow: 0 8px 28px rgba(0,0,0,0.25); }
.btn-arrow { font-size: 18px; transition: transform 0.2s; }
.btn-hero-primary:hover .btn-arrow { transform: translateX(4px); }

.btn-hero-secondary {
  padding: 13px 28px;
  background: transparent;
  color: #fff;
  border: 1.5px solid rgba(255,255,255,0.7);
  border-radius: 8px;
  font-size: 15px; font-weight: 600;
  cursor: pointer; transition: all 0.2s;
  backdrop-filter: blur(4px);
}
.btn-hero-secondary:hover { background: rgba(255,255,255,0.15); border-color: #fff; }

.scroll-hint {
  display: flex; flex-direction: column; align-items: center; gap: 4px;
  font-size: 12px; color: rgba(255,255,255,0.65);
  cursor: pointer; transition: color 0.2s;
}
.scroll-hint:hover { color: #FFD700; }
.scroll-arrow { font-size: 18px; animation: bounce 1.5s ease infinite; }
@keyframes bounce { 0%,100%{transform:translateY(0)} 50%{transform:translateY(6px)} }

.hero-deco {
  position: relative;
  width: 420px; height: 420px;
  flex-shrink: 0;
  z-index: 2;
}
.deco-circle-outer {
  width: 320px; height: 320px;
  border-radius: 50%;
  border: 3px solid rgba(255,215,0,0.6);
  display: flex; align-items: center; justify-content: center;
  animation: rotate 20s linear infinite;
  background: rgba(255,255,255,0.05);
  backdrop-filter: blur(8px);
}
@keyframes rotate { to { transform: rotate(360deg); } }
.deco-circle-inner {
  width: 240px; height: 240px;
  border-radius: 50%;
  border: 2px solid rgba(255,215,0,0.4);
  display: flex; align-items: center; justify-content: center;
  animation: rotate 20s linear infinite reverse;
  background: rgba(192,40,26,0.3);
}
.deco-emblem {
  width: 160px; height: 160px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(192,40,26,0.9), rgba(150,20,10,0.95));
  border: 3px solid #FFD700;
  display: flex; align-items: center; justify-content: center;
  animation: rotate 20s linear infinite;
}
.emblem-text {
  color: #FFD700;
  font-size: 16px; font-weight: 700;
  font-family: "Source Han Serif CN", serif;
  letter-spacing: 0.08em;
  text-align: center;
}

.float-card {
  position: absolute;
  background: rgba(255,255,255,0.92);
  border-radius: 12px;
  padding: 12px 18px;
  backdrop-filter: blur(8px);
  box-shadow: 0 4px 20px rgba(0,0,0,0.15);
  border: 1px solid rgba(255,215,0,0.4);
  animation: float 3s ease-in-out infinite;
}
.card-1 { top: 20px;  right: 30px;  animation-delay: 0s; }
.card-2 { bottom: 60px; left: 0;   animation-delay: 1s; }
.card-3 { bottom: 20px; right: 20px; animation-delay: 2s; }
@keyframes float { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-10px)} }
.fc-num   { font-size: 24px; font-weight: 800; color: #C0281A; line-height: 1; }
.fc-label { font-size: 12px; color: #7A3520; margin-top: 2px; }

.stats-section { background: #FDF4E7; }

.section-header { text-align: center; margin-bottom: 48px; }
.sec-label {
  font-size: 13px; font-weight: 500; letter-spacing: 0.15em;
  color: #C0281A; text-transform: uppercase;
  margin-bottom: 8px;
}
.sec-title {
  font-size: 32px; font-weight: 700; color: #3A1508;
  font-family: "Source Han Serif CN", serif;
  margin-bottom: 14px;
}
.sec-line {
  width: 60px; height: 3px; margin: 0 auto;
  background: linear-gradient(90deg, #C0281A, #E0A020);
  border-radius: 2px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}
.stat-card {
  background: #fff;
  border-radius: 14px;
  padding: 28px 24px;
  border: 1px solid rgba(200,134,10,0.15);
  transition: all 0.25s;
  cursor: default;
  position: relative;
  overflow: hidden;
}
.stat-card::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 3px;
  background: linear-gradient(90deg, #C0281A, #E0A020);
  opacity: 0;
  transition: opacity 0.25s;
}
.stat-card:hover { transform: translateY(-4px); box-shadow: 0 12px 36px rgba(192,40,26,0.12); }
.stat-card:hover::before { opacity: 1; }
.stat-icon  { font-size: 32px; margin-bottom: 12px; }
.stat-num   { display: flex; align-items: baseline; gap: 4px; margin-bottom: 6px; }
.count-num  { font-size: 42px; font-weight: 800; color: #C0281A; line-height: 1; }
.stat-unit  { font-size: 16px; color: #A86040; }
.stat-label { font-size: 15px; font-weight: 600; color: #3A1508; margin-bottom: 4px; }
.stat-desc  { font-size: 12px; color: #A86040; line-height: 1.5; margin-bottom: 12px; }
.stat-bar   { height: 3px; background: #F0E0C0; border-radius: 2px; overflow: hidden; }
.stat-bar-fill { height: 100%; background: linear-gradient(90deg, #C0281A, #E0A020); border-radius: 2px; transition: width 0.6s ease; }

.graph-preview-section {
  background: linear-gradient(135deg, #9B1F13 0%, #C0281A 40%, #8B1509 100%);
  padding: 0;
}
.graph-layout {
  display: flex;
  align-items: center;
  gap: 60px;
  padding: 80px 40px;
  max-width: 1200px;
  margin: 0 auto;
}
.graph-left { flex: 1; }
.sec-label-light { font-size: 13px; font-weight: 500; letter-spacing: 0.15em; color: rgba(255,215,0,0.8); margin-bottom: 10px; }
.sec-title-light { font-size: 36px; font-weight: 700; color: #fff; font-family: "Source Han Serif CN", serif; line-height: 1.3; margin-bottom: 20px; }
.graph-desc { font-size: 15px; color: rgba(255,255,255,0.8); line-height: 1.8; margin-bottom: 24px; }
.graph-desc strong { color: #FFD700; }
.rel-list { display: flex; flex-direction: column; gap: 12px; margin-bottom: 32px; }
.rel-item {
  display: flex; align-items: center; gap: 12px;
  padding: 10px 14px;
  background: rgba(255,255,255,0.08);
  border-radius: 8px; cursor: pointer;
  transition: all 0.2s;
  border: 0.5px solid rgba(255,255,255,0.1);
}
.rel-item:hover { background: rgba(255,255,255,0.15); transform: translateX(4px); }
.rel-dot  { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.rel-name { font-size: 13px; font-weight: 600; min-width: 64px; }
.rel-ex   { font-size: 12px; color: rgba(255,255,255,0.65); }
.btn-explore {
  padding: 12px 28px;
  background: #FFD700; border: none;
  color: #9B1F13; font-size: 14px; font-weight: 700;
  border-radius: 8px; cursor: pointer;
  transition: all 0.2s;
}
.btn-explore:hover { background: #fff; transform: translateY(-2px); }

.graph-right { flex: 0 0 480px; }
.mini-graph {
  width: 480px; height: 400px;
  background: rgba(0,0,0,0.25);
  border-radius: 14px;
  border: 1px solid rgba(255,215,0,0.25);
  backdrop-filter: blur(8px);
}
.graph-caption { text-align: center; font-size: 12px; color: rgba(255,255,255,0.5); margin-top: 8px; }

.features-section { background: #F9EDD8; }
.features-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}
.feature-card {
  background: #fff;
  border-radius: 14px;
  padding: 28px 22px;
  border: 1px solid rgba(200,134,10,0.15);
  cursor: pointer;
  transition: all 0.25s;
  position: relative;
  overflow: hidden;
  display: flex; flex-direction: column;
  animation-delay: var(--delay, 0s);
}
.feature-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 16px 48px rgba(192,40,26,0.14);
  border-color: rgba(200,134,10,0.35);
}
.fc-bg {
  position: absolute; inset: 0;
  transition: opacity 0.25s;
  opacity: 0.5;
}
.feature-card:hover .fc-bg { opacity: 1; }
.fc-icon { font-size: 36px; margin-bottom: 14px; position: relative; }
.fc-content { flex: 1; position: relative; }
.fc-title    { font-size: 18px; font-weight: 700; color: #3A1508; font-family: "Source Han Serif CN", serif; margin-bottom: 4px; }
.fc-subtitle { font-size: 12px; color: #A86040; margin-bottom: 14px; }
.fc-points   { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 6px; }
.fc-points li {
  font-size: 12px; color: #7A3520;
  padding-left: 14px; position: relative; line-height: 1.5;
}
.fc-points li::before { content: '▸'; position: absolute; left: 0; color: #C0281A; }
.fc-footer   { display: flex; align-items: center; justify-content: space-between; margin-top: 20px; padding-top: 14px; border-top: 0.5px solid rgba(200,134,10,0.15); position: relative; }
.fc-link     { font-size: 12px; color: #C0281A; font-weight: 500; }
.fc-arrow    { font-size: 16px; color: #C0281A; transition: transform 0.2s; }
.fc-arrow.active { transform: translateX(6px); }
.fc-num-deco { position: absolute; bottom: 16px; right: 20px; font-size: 52px; font-weight: 800; color: rgba(192,40,26,0.05); pointer-events: none; line-height: 1; }

.timeline-section {
  background: linear-gradient(180deg, #1A0A05 0%, #2A1008 100%);
  overflow: hidden;
}
.section-header.light { text-align: center; margin-bottom: 48px; }
.sec-label-light  { font-size: 13px; font-weight: 500; letter-spacing: 0.15em; color: rgba(255,215,0,0.75); margin-bottom: 8px; }
.sec-title-light  { font-size: 32px; font-weight: 700; color: #fff; font-family: "Source Han Serif CN", serif; margin-bottom: 14px; }
.sec-line-light   { width: 60px; height: 3px; margin: 0 auto 12px; background: linear-gradient(90deg, #C0281A, #E0A020); border-radius: 2px; }
.sec-desc-light   { font-size: 14px; color: rgba(255,255,255,0.55); }

.timeline-wrapper { position: relative; }
.timeline-track {
  position: relative;
  overflow-x: auto;
  overflow-y: visible;
  padding: 80px 40px 120px;
  height: 340px;
  scrollbar-width: none;
  cursor: grab;
}
.timeline-track::-webkit-scrollbar { display: none; }
.timeline-track:active { cursor: grabbing; }

.tl-line {
  position: absolute;
  top: 50%;
  left: 40px;
  width: 2200px;
  height: 2px;
  background: linear-gradient(90deg, #C0281A, #E0A020, #C0281A);
  transform: translateY(-50%);
}

.tl-item {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  cursor: pointer;
  transition: all 0.2s;
}
.tl-item:hover .tl-dot-inner { transform: scale(1.4); }
.tl-item.active .tl-dot { box-shadow: 0 0 20px rgba(255,215,0,0.8); }

.tl-dot {
  width: 20px; height: 20px;
  border-radius: 50%;
  background: #C0281A;
  border: 2px solid #E0A020;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 0 12px rgba(192,40,26,0.6);
  z-index: 1;
  transition: box-shadow 0.2s;
}
.tl-dot.major { width: 24px; height: 24px; box-shadow: 0 0 16px rgba(192,40,26,0.8); }
.tl-dot-inner {
  width: 8px; height: 8px;
  border-radius: 50%; background: #FFD700;
  transition: transform 0.2s;
}

.tl-item.above .tl-label { order: -1; margin-bottom: 12px; text-align: center; }
.tl-item.below .tl-label { order: 1;  margin-top: 12px;  text-align: center; }
.tl-date { font-size: 10px; color: rgba(255,255,255,0.5); margin-bottom: 2px; }
.tl-name { font-size: 12px; font-weight: 600; color: #fff; white-space: nowrap; font-family: "Source Han Serif CN", serif; }

.tl-rel-badge {
  position: absolute;
  top: 50%;
  right: -60px;
  font-size: 10px;
  font-weight: 500;
  white-space: nowrap;
  transform: translateY(-50%);
}

.timeline-hint { text-align: center; font-size: 11px; color: rgba(255,255,255,0.3); margin-top: 8px; }

.event-detail-panel {
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,215,0,0.2);
  border-radius: 12px;
  padding: 28px;
  display: flex;
  gap: 40px;
  position: relative;
  margin-top: 16px;
  backdrop-filter: blur(8px);
}
.edp-left { flex: 1; }
.edp-type-badge {
  display: inline-block; font-size: 11px; padding: 2px 10px; border-radius: 10px;
  margin-bottom: 10px; font-weight: 500;
}
.edp-type-badge.major { background: rgba(192,40,26,0.2); color: #E05C4A; border: 0.5px solid #C0281A; }
.edp-type-badge.minor { background: rgba(224,160,32,0.2); color: #E0A020; border: 0.5px solid #E0A020; }
.edp-name { font-size: 20px; font-weight: 700; color: #fff; font-family: "Source Han Serif CN", serif; margin-bottom: 8px; }
.edp-meta { display: flex; gap: 16px; font-size: 12px; color: rgba(255,255,255,0.55); margin-bottom: 14px; }
.edp-desc { font-size: 14px; color: rgba(255,255,255,0.75); line-height: 1.7; }
.edp-right { width: 240px; flex-shrink: 0; }
.edp-relations-title { font-size: 13px; color: rgba(255,215,0,0.8); font-weight: 600; margin-bottom: 12px; }
.edp-rel-item { display: flex; align-items: center; gap: 8px; padding: 7px 0; border-bottom: 0.5px solid rgba(255,255,255,0.08); font-size: 13px; }
.edp-rel-type { font-weight: 600; min-width: 40px; }
.edp-rel-arrow { color: rgba(255,255,255,0.4); }
.edp-rel-target { color: rgba(255,255,255,0.8); }
.edp-close {
  position: absolute; top: 16px; right: 16px;
  background: transparent; border: none;
  color: rgba(255,255,255,0.4); font-size: 20px;
  cursor: pointer; transition: color 0.15s; width: 28px; height: 28px;
}
.edp-close:hover { color: #fff; }

.expand-enter-active { transition: all 0.35s ease; }
.expand-enter { opacity: 0; transform: translateY(-16px); }

.news-section { background: #FDF4E7; }
.news-layout {
  display: flex; gap: 50px; align-items: flex-start;
  padding: 80px 40px;
  max-width: 1200px; margin: 0 auto;
}
.news-left { flex: 1; }
.sec-title  { font-size: 28px; font-weight: 700; color: #3A1508; font-family: "Source Han Serif CN", serif; margin: 8px 0 14px; }
.sec-line   { width: 50px; height: 3px; background: linear-gradient(90deg, #C0281A, #E0A020); border-radius: 2px; margin-bottom: 32px; }
.news-list  { display: flex; flex-direction: column; gap: 4px; }
.news-item  {
  display: flex; gap: 16px; align-items: flex-start;
  padding: 16px 14px; border-radius: 10px;
  cursor: pointer; transition: all 0.2s;
  border: 0.5px solid transparent;
}
.news-item:hover { background: #fff; border-color: rgba(200,134,10,0.2); transform: translateX(4px); }
.ni-date  { font-size: 11px; color: #A86040; white-space: nowrap; min-width: 60px; margin-top: 3px; }
.ni-content { flex: 1; }
.ni-tag   { display: inline-block; font-size: 10px; padding: 1px 8px; border-radius: 8px; border: 0.5px solid; margin-bottom: 4px; font-weight: 500; }
.ni-title { font-size: 14px; font-weight: 600; color: #3A1508; margin-bottom: 4px; line-height: 1.4; }
.ni-desc  { font-size: 12px; color: #A86040; line-height: 1.5; }
.ni-arrow { color: #C0281A; font-size: 16px; flex-shrink: 0; margin-top: 2px; opacity: 0; transition: opacity 0.2s; }
.news-item:hover .ni-arrow { opacity: 1; }

.news-right { width: 320px; flex-shrink: 0; }
.rank-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; }
.rank-title  { font-size: 16px; font-weight: 700; color: #3A1508; font-family: "Source Han Serif CN", serif; }
.rank-sub    { font-size: 11px; color: #A86040; }
.rank-list   { display: flex; flex-direction: column; gap: 12px; margin-bottom: 28px; }
.rank-item   { display: flex; align-items: center; gap: 12px; padding: 10px 14px; background: #fff; border-radius: 8px; border: 0.5px solid rgba(200,134,10,0.12); cursor: pointer; transition: all 0.2s; }
.rank-item:hover { border-color: rgba(200,134,10,0.35); transform: translateX(4px); }
.rank-num { width: 24px; height: 24px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 800; flex-shrink: 0; }
.rank-1 { background: #C0281A; color: #fff; }
.rank-2 { background: #E0A020; color: #fff; }
.rank-3 { background: #7A3520; color: #fff; }
.rank-num:not(.rank-1):not(.rank-2):not(.rank-3) { background: #F0E0C0; color: #7A3520; }
.rank-content { flex: 1; }
.rank-name    { font-size: 13px; font-weight: 600; color: #3A1508; margin-bottom: 5px; }
.rank-bar-wrap{ height: 4px; background: #F0E0C0; border-radius: 2px; overflow: hidden; }
.rank-bar     { height: 100%; border-radius: 2px; transition: width 1s ease; }
.rank-count   { font-size: 12px; color: #A86040; white-space: nowrap; }

.quick-entries { }
.qe-title { font-size: 14px; font-weight: 600; color: #3A1508; margin-bottom: 12px; font-family: "Source Han Serif CN", serif; }
.qe-grid  { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
.qe-item  {
  display: flex; align-items: center; gap: 8px;
  padding: 12px 16px; background: #fff;
  border-radius: 8px; cursor: pointer;
  border: 0.5px solid rgba(200,134,10,0.15);
  transition: all 0.2s; font-size: 13px; font-weight: 500; color: #3A1508;
}
.qe-item:hover { border-color: #C0281A; color: #C0281A; transform: translateY(-2px); background: #FFF8EE; }
.qe-icon { font-size: 18px; }

.home-footer {
  background: linear-gradient(135deg, #6A1208, #9B1F13);
  padding: 0;
}
.footer-inner {
  max-width: 1200px; margin: 0 auto;
  padding: 48px 40px 32px;
  display: flex; gap: 60px;
}
.footer-left { flex: 1; }
.footer-logo  { display: flex; align-items: center; gap: 10px; margin-bottom: 14px; }
.fl-icon      { font-size: 22px; color: #FFD700; }
.fl-title     { font-size: 16px; font-weight: 700; color: #fff; font-family: "Source Han Serif CN", serif; }
.footer-desc  { font-size: 13px; color: rgba(255,255,255,0.65); line-height: 1.8; margin-bottom: 16px; }
.footer-tags  { display: flex; flex-wrap: wrap; gap: 8px; }
.ft-tag       { font-size: 11px; padding: 3px 10px; border-radius: 10px; background: rgba(255,255,255,0.1); color: rgba(255,255,255,0.7); border: 0.5px solid rgba(255,255,255,0.15); }

.footer-right { display: flex; align-items: flex-start; }
.footer-links { display: flex; gap: 48px; }
.fl-group     { display: flex; flex-direction: column; gap: 10px; }
.fl-group-title { font-size: 13px; font-weight: 600; color: rgba(255,215,0,0.8); margin-bottom: 4px; }
.fl-link      { font-size: 12px; color: rgba(255,255,255,0.6); cursor: pointer; transition: color 0.15s; }
.fl-link:hover { color: #FFD700; }

.footer-bottom {
  border-top: 0.5px solid rgba(255,255,255,0.1);
  padding: 16px 40px;
  display: flex; justify-content: space-between;
  font-size: 12px; color: rgba(255,255,255,0.35);
  max-width: 1200px; margin: 0 auto;
}

@media (max-width: 1024px) {
  .hero-section  { padding: 0 40px; flex-direction: column; justify-content: center; gap: 40px; }
  .hero-deco     { width: 300px; height: 300px; }
  .deco-circle-outer { width: 240px; height: 240px; }
  .deco-circle-inner { width: 180px; height: 180px; }
  .stats-grid    { grid-template-columns: repeat(2, 1fr); }
  .features-grid { grid-template-columns: repeat(2, 1fr); }
  .graph-layout  { flex-direction: column; }
  .graph-right   { align-self: center; }
  .news-layout   { flex-direction: column; }
  .news-right    { width: 100%; }
}
</style>
