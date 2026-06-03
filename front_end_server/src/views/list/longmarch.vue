<template>
  <div class="lm-root">
    <!-- 背景纹理层 -->
    <div class="lm-bg-texture"></div>

    <!-- 顶部标题栏 -->
    <div class="lm-header">
      <div class="lm-header-left">
        <button class="lm-btn lm-btn-back" @click="$router.back()">← 返回</button>
        <span class="lm-star">★</span>
        <div class="lm-title-block">
          <span class="lm-title-zh">长征事理图谱</span>
          <span class="lm-title-divider">|</span>
          <span class="lm-title-sub">脉络展开视图</span>
        </div>
      </div>
      <div class="lm-header-right">
        <div class="lm-stat-pill" v-if="nodeCount > 0">
          <span class="lm-stat-dot major"></span>
          <span>主要事件 {{ majorCount }}</span>
        </div>
        <div class="lm-stat-pill" v-if="nodeCount > 0">
          <span class="lm-stat-dot minor"></span>
          <span>关联事件 {{ minorCount }}</span>
        </div>
        <div class="lm-stat-pill" v-if="linkCount > 0">
          <span class="lm-stat-dot link"></span>
          <span>关系链 {{ linkCount }}</span>
        </div>
        <button class="lm-btn" @click="resetView">重置视图</button>
        <button class="lm-btn lm-btn-primary" @click="toggleLayout">
          {{ layoutMode === 'force' ? '时序排布' : '力导布局' }}
        </button>
      </div>
    </div>

    <!-- 图谱区域 -->
    <div class="lm-chart-wrap">
      <div ref="chart" class="lm-chart"></div>

      <!-- 加载蒙层 -->
      <transition name="lm-fade">
        <div v-if="loading" class="lm-loading">
          <div class="lm-loading-inner">
            <div class="lm-spinner"></div>
            <p class="lm-loading-text">史料图谱加载中…</p>
          </div>
        </div>
      </transition>

      <!-- 节点详情卡 -->
      <transition name="lm-slide">
        <div v-if="selectedNode" class="lm-detail-card">
          <div class="lm-detail-header">
            <span class="lm-detail-type-badge" :class="selectedNode.type === 'MajorEvent' ? 'major' : 'minor'">
              {{ selectedNode.type === 'MajorEvent' ? '大事件' : '小事件' }}
            </span>
            <button class="lm-detail-close" @click="selectedNode = null">✕</button>
          </div>
          <h3 class="lm-detail-name">{{ selectedNode.name }}</h3>
          <div class="lm-detail-body">
            <div class="lm-detail-row" v-if="selectedNode.time || selectedNode.timeSpan">
              <span class="lm-detail-label">时间</span>
              <span class="lm-detail-value">{{ selectedNode.time || selectedNode.timeSpan }}</span>
            </div>
            <div class="lm-detail-row" v-if="selectedNode.location">
              <span class="lm-detail-label">地点</span>
              <span class="lm-detail-value">{{ selectedNode.location }}</span>
            </div>
            <div class="lm-detail-row" v-if="selectedNode.commander">
              <span class="lm-detail-label">指挥</span>
              <span class="lm-detail-value">{{ selectedNode.commander }}</span>
            </div>
            <div class="lm-detail-row" v-if="selectedNode.eventType">
              <span class="lm-detail-label">类型</span>
              <span class="lm-detail-value">{{ selectedNode.eventType }}</span>
            </div>
            <div class="lm-detail-desc" v-if="selectedNode.content">
              {{ selectedNode.content }}
            </div>
          </div>
        </div>
      </transition>

      <!-- 右下角比例尺/操作提示 -->
      <div class="lm-tips">
        <span>滚轮缩放 · 拖拽平移 · 点击节点查看详情</span>
      </div>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'
import axios from 'axios'
import dataServerIp from '../../assets/js/dataserverip'

/* ── 主题色常量（暖色亮色体系） ── */
const C = {
  majorFill:   '#C0281A',   /* 中国红（大事件节点） */
  majorBorder: '#E0A020',   /* 金色边框 */
  majorGlow:   'rgba(192,40,26,0.40)',
  minorFill:   '#E0A020',   /* 金色（小事件节点） */
  minorBorder: '#C0281A',   /* 红色边框 */
  minorGlow:   'rgba(224,160,32,0.35)',
  edge:        'rgba(26,110,181,0.55)',  /* 蓝色连线（顺承） */
  edgeHover:   'rgba(26,110,181,0.90)',
  label:       '#3A1508',   /* 深棕（亮色背景下清晰） */
  labelMajor:  '#3A1508',   /* 深棕标注 */
  bg:          'transparent',
}

export default {
  name: 'LongMarch',

  data() {
    return {
      chart: null,
      loading: true,
      selectedNode: null,
      nodeCount: 0,
      majorCount: 0,
      minorCount: 0,
      linkCount: 0,
      layoutMode: 'force',
      rawGraph: null,
    }
  },
  computed: {
    focusEventId() {
      return String(this.$route.query.focus || this.$route.query.highlight || '').trim()
    }
  },
  watch: {
    '$route.query.focus'() {
      this.loadGraph()
    }
  },

  async mounted() {
    this.chart = echarts.init(this.$refs.chart, null, { renderer: 'canvas' })
    window.addEventListener('resize', this.onResize)
    await this.loadGraph()
  },

  beforeDestroy() {
    window.removeEventListener('resize', this.onResize)
    this.chart && this.chart.dispose()
  },

  methods: {
    onResize() {
      this.chart && this.chart.resize()
    },

    buildFocusedGraph(nodes, links, focusId) {
      if (!focusId) {
        return { nodes, links, categories: [{ name: 'MajorEvent' }, { name: 'MinorEvent' }] }
      }
      const includedIds = new Set([focusId])
      ;(links || []).forEach(link => {
        const source = String(link.source)
        const target = String(link.target)
        if (source === focusId || target === focusId) {
          includedIds.add(source)
          includedIds.add(target)
        }
      })
      ;(links || []).forEach(link => {
        const source = String(link.source)
        const target = String(link.target)
        if (includedIds.has(source) || includedIds.has(target)) {
          includedIds.add(source)
          includedIds.add(target)
        }
      })
      return {
        nodes: (nodes || []).filter(node => includedIds.has(String(node.eventId))),
        links: (links || []).filter(link => includedIds.has(String(link.source)) && includedIds.has(String(link.target))),
        categories: [{ name: 'MajorEvent' }, { name: 'MinorEvent' }]
      }
    },

    async loadGraph() {
      this.loading = true
      try {
        const res = await axios.get(`${dataServerIp.dataServerIp}/api/graph/full`)
        const payload = (res && res.data) || {}
        const nodes = payload.data || payload.nodes || []
        const links = payload.links || []
        const graph = this.buildFocusedGraph(nodes, links, this.focusEventId)
        this.rawGraph = graph
        this.nodeCount = graph.nodes.length
        this.linkCount = graph.links.length
        this.majorCount = graph.nodes.filter(n => n.label === 'MajorEvent').length
        this.minorCount = graph.nodes.filter(n => n.label === 'MinorEvent').length
        this.renderGraph(graph)
      } catch (e) {
        console.error('图谱加载失败:', e)
      } finally {
        this.loading = false
      }
    },

    buildOption(graph) {
      const nodes = graph.nodes.map(n => {
        const isMajor = n.label === 'MajorEvent'
        return {
          id: String(n.eventId),
          name: n.name,
          detail: {
            ...n,
            type: n.label
          },
          type: n.label,
          symbolSize: isMajor ? 28 : 14,
          itemStyle: {
            color: isMajor ? C.majorFill : C.minorFill,
            borderColor: isMajor ? C.majorBorder : C.minorBorder,
            borderWidth: isMajor ? 2.5 : 1.5,
            shadowBlur: isMajor ? 18 : 8,
            shadowColor: isMajor ? C.majorGlow : C.minorGlow,
          },
          label: {
            show: isMajor,
            color: isMajor ? C.labelMajor : C.label,
            fontSize: isMajor ? 13 : 11,
            fontWeight: isMajor ? '600' : '400',
            fontFamily: '"Noto Serif SC", "Source Han Serif CN", serif',
            textBorderColor: 'rgba(0,0,0,0.6)',
            textBorderWidth: 3,
            distance: 6,
          },
          emphasis: {
            symbolSize: isMajor ? 38 : 22,
            itemStyle: {
              shadowBlur: 30,
              shadowColor: isMajor ? C.majorGlow : C.minorGlow,
            },
            label: { show: true, fontSize: isMajor ? 14 : 12 }
          }
        }
      })

      const links = graph.links.map(l => ({
        ...l,
        lineStyle: {
          color: l.type === 'CAUSES' ? '#C0281A' : l.type === 'ENABLES' ? '#1A8050' : l.type === 'CONTAINS' ? '#8A8A7A' : '#1A6EB5',
          width: l.type === 'CAUSES' ? 2.2 : l.type === 'CONTAINS' ? 1 : 1.4,
          curveness: 0.18,
          opacity: 0.7,
          type: l.type === 'ENABLES' ? 'dashed' : 'solid'
        },
        emphasis: {
          lineStyle: { color: C.edgeHover, width: 2.5, opacity: 1 }
        },
      }))

      return {
        backgroundColor: 'transparent',
        tooltip: {
          show: false,  // 用自定义卡片替代
        },
        legend: {
          show: false,
        },
        series: [{
          type: 'graph',
          layout: this.layoutMode === 'force' ? 'force' : 'circular',
          roam: true,
          draggable: true,
          animation: true,
          animationDuration: 1200,
          animationEasingUpdate: 'quinticInOut',

          force: {
            repulsion: 280,
            edgeLength: [80, 180],
            gravity: 0.08,
            layoutAnimation: true,
            friction: 0.6,
          },

          circular: {
            rotateLabel: false,
          },

          lineStyle: { color: C.edge, width: 1.2, curveness: 0.18 },

          data: nodes,
          links,
          categories: graph.categories || [{ name: 'MajorEvent' }, { name: 'MinorEvent' }],

          emphasis: {
            focus: 'adjacency',
            blurScope: 'global',
          },
        }]
      }
    },

    renderGraph(graph) {
      const option = this.buildOption(graph)
      this.chart.setOption(option, true)

      /* 点击节点 → 显示详情卡 */
      this.chart.off('click')
      this.chart.on('click', params => {
        if (params.dataType === 'node') {
          this.selectedNode = params.data.detail
        } else {
          this.selectedNode = null
        }
      })
      if (this.focusEventId) {
        const graphNodes = graph.nodes || []
        const focusIndex = graphNodes.findIndex(node => String(node.eventId) === this.focusEventId)
        if (focusIndex >= 0) {
          this.$nextTick(() => {
            this.chart.dispatchAction({ type: 'highlight', seriesIndex: 0, dataIndex: focusIndex })
            this.chart.dispatchAction({ type: 'focusNodeAdjacency', seriesIndex: 0, dataIndex: focusIndex })
          })
          const raw = graphNodes[focusIndex]
          this.selectedNode = { ...raw, type: raw.label }
        }
      }
    },

    resetView() {
      this.chart && this.chart.dispatchAction({ type: 'restore' })
      this.selectedNode = null
    },

    toggleLayout() {
      this.layoutMode = this.layoutMode === 'force' ? 'circular' : 'force'
      if (this.rawGraph) this.renderGraph(this.rawGraph)
    },
  }
}
</script>

<style scoped>
/* ── 字体 ── */
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700&display=swap');

/* ── 根容器：暖色亮色背景 ── */
.lm-root {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 560px;
  background: var(--bg-main);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  font-family: "Noto Serif SC", "Source Han Serif CN", serif;
  color: var(--text-primary);
}

/* ── 背景纹理（极淡金色网格） ── */
.lm-bg-texture {
  position: absolute;
  inset: 0;
  background-image:
    repeating-linear-gradient(
      45deg,
      rgba(200,134,10,0.04) 0px,
      rgba(200,134,10,0.04) 1px,
      transparent 1px,
      transparent 40px
    ),
    repeating-linear-gradient(
      -45deg,
      rgba(200,134,10,0.03) 0px,
      rgba(200,134,10,0.03) 1px,
      transparent 1px,
      transparent 40px
    );
  pointer-events: none;
  z-index: 0;
}

/* ── 顶部标题栏（毛玻璃风格） ── */
.lm-header {
  position: relative;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 28px;
  background: var(--glass-bg);
  border-bottom: 1px solid var(--border-gold);
  backdrop-filter: blur(8px);
  box-shadow: 0 2px 12px var(--primary-glow);
  flex-wrap: wrap;
}

.lm-header-left {
  display: flex;
  align-items: center;
  gap: 14px;
}

.lm-star {
  font-size: 22px;
  color: var(--gold-bright);
  text-shadow: 0 0 8px rgba(224,160,32,0.5);
  line-height: 1;
}

.lm-title-block {
  display: flex;
  align-items: baseline;
  gap: 10px;
}

.lm-title-zh {
  font-size: 22px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--primary);
  text-shadow: 0 0 6px var(--primary-glow);
  font-family: "Source Han Serif CN", STSong, serif;
}

.lm-title-divider {
  color: rgba(200,134,10,0.4);
  font-weight: 300;
  font-size: 18px;
}

.lm-title-sub {
  font-size: 14px;
  color: var(--text-secondary);
  letter-spacing: 0.1em;
}

.lm-header-right {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  justify-content: flex-end;
  margin-left: auto;
}

/* 统计胶囊 */
.lm-stat-pill {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 14px;
  border-radius: 100px;
  background: var(--bg-card-warm);
  border: 0.5px solid var(--border-gold);
  font-size: 12px;
  color: var(--text-secondary);
  white-space: nowrap;
  box-shadow: 0 1px 4px rgba(200,134,10,0.08);
}

.lm-stat-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}
.lm-stat-dot.major { background: var(--primary); box-shadow: 0 0 4px var(--primary-glow); }
.lm-stat-dot.minor { background: var(--gold-mid); box-shadow: 0 0 4px var(--gold-glow); }
.lm-stat-dot.link  { background: #1A6EB5; box-shadow: 0 0 4px rgba(26,110,181,0.4); }

/* 按钮 */
.lm-btn {
  padding: 6px 16px;
  border-radius: 6px;
  border: 0.5px solid var(--border-light);
  background: transparent;
  color: var(--text-secondary);
  font-size: 13px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.2s;
  letter-spacing: 0.04em;
}
.lm-btn:hover {
  background: var(--bg-hover);
  border-color: var(--border-gold);
  color: var(--text-primary);
}

.lm-btn-back {
  padding: 6px 14px;
  border-radius: 6px;
  border: 0.5px solid var(--border-gold);
  background: rgba(255,248,235,0.6);
  color: var(--text-secondary);
  font-size: 13px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.2s;
  letter-spacing: 0.04em;
}
.lm-btn-back:hover {
  background: var(--bg-hover);
  border-color: var(--primary);
  color: var(--primary);
}

.lm-btn-primary {
  background: linear-gradient(135deg, var(--primary), var(--primary-dark));
  border-color: var(--primary);
  color: #fff;
  box-shadow: 0 2px 8px var(--primary-glow);
}
.lm-btn-primary:hover {
  background: linear-gradient(135deg, var(--primary-light), var(--primary));
  box-shadow: 0 4px 12px var(--primary-glow);
}

/* ── 图谱主区：暖色渐变背景 ── */
.lm-chart-wrap {
  position: relative;
  flex: 1;
  min-height: 0;
  background: radial-gradient(ellipse at 30% 40%, #FFF3D8 0%, #F9EDD8 50%, #F0E0C0 100%);
}

.lm-chart {
  width: 100%;
  height: 100%;
}

/* ── 加载蒙层 ── */
.lm-loading {
  position: absolute;
  inset: 0;
  background: rgba(249,237,216,0.85);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 30;
  backdrop-filter: blur(4px);
}

.lm-loading-inner {
  text-align: center;
}

.lm-spinner {
  width: 44px;
  height: 44px;
  border: 3px solid var(--border-light);
  border-top-color: var(--primary);
  border-radius: 50%;
  animation: lm-spin 0.9s linear infinite;
  margin: 0 auto 14px;
}

@keyframes lm-spin {
  to { transform: rotate(360deg); }
}

.lm-loading-text {
  font-size: 14px;
  color: var(--text-secondary);
  letter-spacing: 0.12em;
  margin: 0;
}

/* ── 节点详情卡（毛玻璃+暖白） ── */
.lm-detail-card {
  position: absolute;
  right: 24px;
  top: 24px;
  width: 300px;
  background: var(--glass-bg);
  border: 0.5px solid var(--border-gold);
  border-radius: 10px;
  padding: 16px 18px 18px;
  backdrop-filter: blur(12px);
  z-index: 20;
  box-shadow: var(--glass-shadow);
}

.lm-detail-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}

.lm-detail-type-badge {
  font-size: 11px;
  padding: 3px 10px;
  border-radius: 100px;
  letter-spacing: 0.06em;
  font-weight: 600;
}
.lm-detail-type-badge.major {
  background: var(--primary-bg);
  border: 0.5px solid var(--border-red);
  color: var(--primary);
}
.lm-detail-type-badge.minor {
  background: var(--gold-bg);
  border: 0.5px solid var(--border-gold);
  color: var(--gold);
}

.lm-detail-close {
  background: none;
  border: none;
  color: var(--text-muted);
  cursor: pointer;
  font-size: 14px;
  padding: 2px;
  line-height: 1;
  transition: color 0.15s;
}
.lm-detail-close:hover { color: var(--text-primary); }

.lm-detail-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 12px;
  line-height: 1.4;
  border-bottom: 1px solid var(--border-light);
  padding-bottom: 10px;
  font-family: "Source Han Serif CN", serif;
}

.lm-detail-body {
  /* 卡片内容容器 */
}

.lm-detail-row {
  display: flex;
  gap: 8px;
  margin-bottom: 7px;
  font-size: 13px;
}

.lm-detail-label {
  flex-shrink: 0;
  color: var(--text-muted);
  min-width: 28px;
  font-weight: 500;
}

.lm-detail-value {
  color: var(--text-secondary);
}

.lm-detail-desc {
  margin-top: 10px;
  font-size: 12px;
  line-height: 1.8;
  color: var(--text-secondary);
  border-top: 1px solid var(--border-light);
  padding-top: 10px;
  max-height: 160px;
  overflow-y: auto;
  background: #FFF8EE;
  border-radius: 4px;
  padding: 10px;
  border-left: 2px solid var(--primary);
}

/* ── 操作提示 ── */
.lm-tips {
  position: absolute;
  bottom: 16px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 11px;
  color: var(--text-muted);
  letter-spacing: 0.1em;
  pointer-events: none;
  white-space: nowrap;
}

/* ── 过渡动画 ── */
.lm-fade-enter-active,
.lm-fade-leave-active { transition: opacity 0.35s; }
.lm-fade-enter, .lm-fade-leave-to { opacity: 0; }

.lm-slide-enter-active,
.lm-slide-leave-active { transition: opacity 0.25s, transform 0.25s; }
.lm-slide-enter { opacity: 0; transform: translateX(20px); }
.lm-slide-leave-to { opacity: 0; transform: translateX(20px); }

@media (max-width: 1100px) {
  .lm-header {
    padding: 10px 14px;
  }
  .lm-title-zh {
    font-size: 18px;
  }
  .lm-title-sub {
    display: none;
  }
}
</style>
