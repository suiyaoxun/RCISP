<template>
  <div class="kg-container" :style="{ height: containerHeight }">
    <!-- 左侧图谱区 -->
    <div class="kg-main">
      <div class="kg-header">
        <h2 class="kg-title">红色文化知识管理图谱</h2>
        <div class="kg-legend">
          <span class="legend-item">
            <span class="legend-dot legend-major"></span>
            大事件（MajorEvent）
          </span>
          <span class="legend-item">
            <span class="legend-dot legend-minor"></span>
            小事件（MinorEvent）
          </span>
          <span class="legend-item">
            <span class="legend-line" style="background:#3498DB"></span>
            顺承
          </span>
          <span class="legend-item">
            <span class="legend-line" style="background:#E74C3C"></span>
            因果
          </span>
          <span class="legend-item">
            <span class="legend-line legend-dashed" style="background:#27AE60"></span>
            使能
          </span>
          <span class="legend-item">
            <span class="legend-line" style="background:#7F8C8D"></span>
            包含
          </span>
        </div>
      </div>

      <div ref="graphChart" class="graph-canvas"></div>

      <div class="graph-toolbar">
        <button class="btn-icon" @click="resetGraph" title="重置视角">
          <i class="el-icon-refresh"></i>
        </button>
        <button class="btn-icon" @click="downloadGraph" title="导出图谱">
          <i class="el-icon-download"></i>
        </button>
        <button class="btn-icon" @click="toggleLayout" title="切换布局">
          <i class="el-icon-data-analysis"></i>
        </button>

        <div class="filter-group">
          <span class="filter-label">显示关系：</span>
          <el-checkbox v-model="showFollows" @change="filterGraph">
            <span style="color:#3498DB">顺承</span>
          </el-checkbox>
          <el-checkbox v-model="showCauses" @change="filterGraph">
            <span style="color:#E74C3C">因果</span>
          </el-checkbox>
          <el-checkbox v-model="showEnables" @change="filterGraph">
            <span style="color:#27AE60">使能</span>
          </el-checkbox>
          <el-checkbox v-model="showContains" @change="filterGraph">
            <span style="color:#7F8C8D">包含</span>
          </el-checkbox>
        </div>
      </div>
    </div>

    <!-- 右侧操作面板 -->
    <div class="kg-panel">
      <div class="panel-section">
        <div class="section-title">⚡ Cypher 查询</div>
        <el-input
          v-model="cypherQuery"
          type="textarea"
          :rows="3"
          placeholder="MATCH (n:MajorEvent)-[r]->(m) RETURN n,r,m LIMIT 20"
          class="cypher-input"
        />
        <button class="btn-primary btn-block" @click="runCypher">
          执行查询
        </button>
      </div>

      <div class="divider-gold"></div>

      <div class="panel-section">
        <div class="section-title">🔴 节点操作</div>
        <div class="btn-group-2col">
          <button class="btn-op add" @click="notImplemented('添加节点')">添加节点</button>
          <button class="btn-op edit" @click="notImplemented('修改节点')">修改节点</button>
          <button class="btn-op delete" @click="notImplemented('删除节点')">删除节点</button>
          <button class="btn-op query" @click="notImplemented('查询节点')">查询节点</button>
        </div>
      </div>

      <div class="divider-gold"></div>

      <div class="panel-section">
        <div class="section-title">🔗 关系操作</div>
        <div class="btn-group-2col">
          <button class="btn-op add" @click="notImplemented('添加关系')">添加关系</button>
          <button class="btn-op edit" @click="notImplemented('修改关系')">修改关系</button>
          <button class="btn-op delete" @click="notImplemented('删除关系')">删除关系</button>
          <button class="btn-op query" @click="notImplemented('查询关系')">查询关系</button>
        </div>
      </div>

      <div class="divider-gold"></div>

      <div class="panel-section" v-if="selectedNode">
        <div class="section-title">📋 事件详情</div>
        <div class="node-detail-card">
          <div class="detail-badge" :class="selectedNode.type === 'MajorEvent' ? 'badge-major' : 'badge-minor'">
            {{ selectedNode.type === 'MajorEvent' ? '大事件' : '小事件' }}
          </div>
          <h3 class="detail-name">{{ selectedNode.name }}</h3>
          <div class="detail-row" v-if="selectedNode.timeSpan || selectedNode.time">
            <span class="detail-label">⏱ 时间</span>
            <span class="detail-value">{{ selectedNode.timeSpan || selectedNode.time }}</span>
          </div>
          <div class="detail-row" v-if="selectedNode.location">
            <span class="detail-label">📍 地点</span>
            <span class="detail-value">{{ selectedNode.location }}</span>
          </div>
          <div class="detail-row" v-if="selectedNode.commander">
            <span class="detail-label">👤 指挥官</span>
            <span class="detail-value">{{ selectedNode.commander }}</span>
          </div>
          <div class="detail-row" v-if="selectedNode.eventType">
            <span class="detail-label">🏷 类型</span>
            <span class="detail-value">{{ selectedNode.eventType }}</span>
          </div>
          <div class="detail-content" v-if="selectedNode.content">
            <div class="detail-label" style="margin-bottom:6px">📜 原始记载</div>
            <div class="detail-text">{{ selectedNode.content }}</div>
          </div>
        </div>
      </div>

      <div class="panel-section" v-if="selectedRelation">
        <div class="section-title">🔗 关系详情</div>
        <div class="rel-detail-card">
          <div class="rel-path">
            <span class="rel-node">{{ selectedRelation.source }}</span>
            <span class="rel-arrow" :style="{color: getRelColor(selectedRelation.type)}">
              ──{{ selectedRelation.typeLabel }}──▶
            </span>
            <span class="rel-node">{{ selectedRelation.target }}</span>
          </div>
          <div class="rel-badge" :class="`badge-${String(selectedRelation.type || '').toLowerCase()}`">
            {{ selectedRelation.typeLabel }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'
import axios from 'axios'
import dataServerIp from '../assets/js/dataserverip'

const api = axios.create({
  baseURL: dataServerIp.dataServerIp,
  timeout: 10000
})

export default {
  name: 'KnowledgeGraph',
  data() {
    return {
      chart: null,
      cypherQuery: '',
      selectedNode: null,
      selectedRelation: null,
      showFollows: true,
      showCauses: true,
      showEnables: true,
      showContains: true,
      allNodes: [],
      allLinks: [],
      layoutMode: 'force',
      nodeIndexMap: {},
      containerHeight: '560px'
    }
  },
  mounted() {
    this.syncViewportHeight()
    this.initChart()
    this.loadGraphData()
    window.addEventListener('resize', this.onResize, { passive: true })
    window.addEventListener('resize', this.syncViewportHeight, { passive: true })
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.onResize)
    window.removeEventListener('resize', this.syncViewportHeight)
    if (this.chart) this.chart.dispose()
    this.chart = null
  },
  watch: {
    '$route.query.highlight': {
      immediate: true,
      handler(id) {
        if (!id) return
        this.$nextTick(() => this.highlightNode(String(id)))
      }
    }
  },
  methods: {
    syncViewportHeight() {
      this.$nextTick(() => {
        if (!this.$el || !this.$el.getBoundingClientRect) return
        const top = this.$el.getBoundingClientRect().top
        const h = Math.max(560, Math.floor(window.innerHeight - top - 8))
        this.containerHeight = `${h}px`
      })
    },
    onResize() {
      if (this.chart && !this.chart.isDisposed()) this.chart.resize()
    },
    async loadGraphData() {
      const res = await api.get('/api/graph/full')
      this.allNodes = (res.data && res.data.nodes) ? res.data.nodes : []
      this.allLinks = (res.data && res.data.links) ? res.data.links : []
      this.renderGraph(this.allNodes, this.allLinks)
    },
    initChart() {
      this.chart = echarts.init(this.$refs.graphChart, null, { renderer: 'canvas' })
      this.chart.on('click', (params) => {
        if (params.dataType === 'node') {
          this.selectedNode = params.data.detail
          this.selectedRelation = null
        } else if (params.dataType === 'edge') {
          this.selectedRelation = params.data
          this.selectedNode = null
        }
      })
    },
    renderGraph(nodes, links) {
      const REL_STYLE = {
        FOLLOWS:  { color: '#3498DB', width: 1.5, type: 'solid',  label: '顺承' },
        CAUSES:   { color: '#E74C3C', width: 2.5, type: 'solid',  label: '因果' },
        ENABLES:  { color: '#27AE60', width: 1.5, type: 'dashed', label: '使能' },
        CONTAINS: { color: '#7F8C8D', width: 1.0, type: 'solid',  label: '包含' },
        INVOLVED_IN: { color: '#9B59B6', width: 1.0, type: 'dotted', label: '参与' }
      }

      const indexMap = {}
      const echartsNodes = (nodes || []).map((n, idx) => {
        const id = String(n.eventId)
        indexMap[id] = idx
        return {
        id,
        name: n.name,
        detail: {
          ...n,
          type: n.label
        },
        symbolSize: n.label === 'MajorEvent' ? 42 : 18,
        itemStyle: {
          color: n.label === 'MajorEvent'
            ? { type: 'radial', x: 0.4, y: 0.4, r: 0.8, colorStops: [
                { offset: 0, color: '#E74C3C' },
                { offset: 1, color: '#922B21' }
              ]}
            : { type: 'radial', x: 0.4, y: 0.4, r: 0.8, colorStops: [
                { offset: 0, color: '#F1C40F' },
                { offset: 1, color: '#D4AC0D' }
              ]},
          borderColor: n.label === 'MajorEvent' ? '#F1C40F' : '#C0392B',
          borderWidth: n.label === 'MajorEvent' ? 2 : 1,
          shadowColor: n.label === 'MajorEvent' ? 'rgba(192,57,43,0.6)' : 'rgba(212,172,13,0.4)',
          shadowBlur: n.label === 'MajorEvent' ? 12 : 6
        },
        label: {
          show: n.label === 'MajorEvent',
          color: '#F5E6D3',
          fontSize: n.label === 'MajorEvent' ? 13 : 11,
          fontWeight: n.label === 'MajorEvent' ? 600 : 400,
          fontFamily: 'Source Han Serif CN, STSong, serif'
        },
        emphasis: {
          itemStyle: { shadowBlur: 20, shadowColor: 'rgba(255,215,0,0.8)' },
          label: { show: true }
        }
      }})
      this.nodeIndexMap = indexMap

      const echartsLinks = (links || [])
        .filter(l => {
          if (l.type === 'FOLLOWS' && !this.showFollows) return false
          if (l.type === 'CAUSES' && !this.showCauses) return false
          if (l.type === 'ENABLES' && !this.showEnables) return false
          if (l.type === 'CONTAINS' && !this.showContains) return false
          return true
        })
        .map(l => {
          const style = REL_STYLE[l.type] || REL_STYLE.CONTAINS
          return {
            source: String(l.source),
            target: String(l.target),
            type: l.type,
            typeLabel: style.label,
            lineStyle: {
              color: style.color,
              width: style.width,
              type: style.type,
              opacity: 0.85,
              curveness: 0.2
            },
            label: {
              show: l.type !== 'CONTAINS',
              formatter: style.label,
              color: style.color,
              fontSize: 10,
              opacity: 0.8
            },
            emphasis: {
              lineStyle: { width: style.width + 2, opacity: 1 }
            }
          }
        })

      this.chart.setOption({
        backgroundColor: 'transparent',
        series: [{
          type: 'graph',
          layout: this.layoutMode,
          data: echartsNodes,
          links: echartsLinks,
          roam: true,
          draggable: true,
          force: {
            repulsion: 180,
            edgeLength: [80, 200],
            gravity: 0.05,
            layoutAnimation: true
          },
          emphasis: { focus: 'adjacency' }
        }]
      }, true)

      this.$nextTick(() => this.onResize())
    },
    filterGraph() {
      this.renderGraph(this.allNodes, this.allLinks)
    },
    getRelColor(type) {
      const m = { FOLLOWS:'#3498DB', CAUSES:'#E74C3C', ENABLES:'#27AE60', CONTAINS:'#7F8C8D', INVOLVED_IN:'#9B59B6' }
      return m[type] || '#7F8C8D'
    },
    resetGraph() {
      if (!this.chart) return
      this.chart.dispatchAction({ type: 'restore' })
      this.selectedNode = null
      this.selectedRelation = null
    },
    downloadGraph() {
      if (!this.chart) return
      const url = this.chart.getDataURL({ type: 'png', pixelRatio: 2, backgroundColor: '#1A0A08' })
      const a = document.createElement('a')
      a.href = url
      a.download = 'red-culture-graph.png'
      a.click()
    },
    toggleLayout() {
      this.layoutMode = this.layoutMode === 'force' ? 'circular' : 'force'
      this.renderGraph(this.allNodes, this.allLinks)
    },
    highlightNode(id) {
      if (!this.chart || !id) return
      const idx = this.nodeIndexMap[String(id)]
      if (idx == null) return
      this.chart.dispatchAction({ type: 'downplay', seriesIndex: 0 })
      this.chart.dispatchAction({ type: 'highlight', seriesIndex: 0, dataIndex: idx })
      this.chart.dispatchAction({ type: 'focusNodeAdjacency', seriesIndex: 0, dataIndex: idx })
    },
    async runCypher() {
      const cypher = String(this.cypherQuery || '').trim()
      if (!cypher) return
      const res = await api.get('/manage/kg/runCypher', { params: { cypher } })
      if (res && res.data && res.data.data) {
        this.$message?.success('查询已执行（结果请在后端日志或后续结果面板查看）')
      } else {
        this.$message?.warning('查询已执行')
      }
    },
    notImplemented(name) {
      this.$message?.info(`${name}：已完成UI改造，功能接口待接入（下一步可对接 /manage/kg/*）`)
    }
  }
}
</script>

<style scoped>
.kg-container {
  display: flex;
  min-height: 560px;
  background: var(--bg-primary);
}

.kg-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  position: relative;
  min-width: 0;
}

.kg-header {
  padding: 14px 20px 8px;
  display: flex;
  align-items: center;
  gap: 20px;
  border-bottom: 0.5px solid var(--border-primary);
  background: linear-gradient(90deg, rgba(26,10,8,1) 0%, rgba(44,24,16,1) 60%, rgba(26,10,8,1) 100%);
}

.kg-title {
  color: var(--gold-light);
  font-family: 'Source Han Serif CN', STSong, serif;
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 0.06em;
  margin: 0;
  white-space: nowrap;
}

.kg-legend {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--text-secondary);
}

.legend-dot {
  display: inline-block;
  border-radius: 50%;
}
.legend-major { width: 16px; height: 16px; background: #C0392B; }
.legend-minor { width: 10px; height: 10px; background: #E8A838; }

.legend-line { width: 20px; height: 2px; display: inline-block; vertical-align: middle; }
.legend-dashed { border-top: 2px dashed #27AE60; height: 0; background: transparent !important; }

.graph-canvas {
  flex: 1;
  width: 100%;
  min-height: 0;
}

.graph-toolbar {
  position: absolute;
  bottom: 16px;
  left: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--bg-panel);
  border: 0.5px solid var(--border-primary);
  border-radius: 8px;
  padding: 8px 14px;
  z-index: 10;
}

.btn-icon {
  background: transparent;
  border: 0.5px solid var(--border-secondary);
  color: var(--text-secondary);
  width: 32px;
  height: 32px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.15s;
}
.btn-icon:hover { border-color: var(--gold); color: var(--gold-light); }

.filter-label { font-size: 12px; color: var(--text-muted); margin-right: 4px; }

.kg-panel {
  width: 320px;
  background: var(--bg-secondary);
  border-left: 0.5px solid var(--border-primary);
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.panel-section { margin-bottom: 4px; }

.section-title {
  border-left: 3px solid var(--gold);
  padding-left: 10px;
  color: var(--gold-light);
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 10px;
}

.cypher-input >>> textarea {
  background: var(--bg-primary) !important;
  border-color: var(--border-secondary) !important;
  color: #6EE7B7 !important;
  font-family: 'JetBrains Mono', 'Consolas', monospace !important;
  font-size: 12px !important;
  resize: none;
}

.btn-primary {
  background: linear-gradient(135deg, var(--primary), var(--primary-dark));
  border: none;
  color: var(--text-primary);
  border-radius: 4px;
  padding: 8px 20px;
  font-weight: 500;
  transition: all 0.2s;
  cursor: pointer;
}
.btn-primary:hover {
  box-shadow: 0 0 12px var(--primary-glow);
  transform: translateY(-1px);
}
.btn-block { width: 100%; margin-top: 8px; }

.btn-group-2col {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}

.btn-op {
  padding: 7px 0;
  border-radius: 4px;
  border: 0.5px solid;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.15s;
}
.btn-op.add    { background:rgba(39,174,96,0.1);  border-color:#27AE60; color:#2ECC71; }
.btn-op.edit   { background:rgba(52,152,219,0.1); border-color:#3498DB; color:#5DADE2; }
.btn-op.delete { background:rgba(231,76,60,0.1);  border-color:#E74C3C; color:#EC7063; }
.btn-op.query  { background:rgba(212,172,13,0.1); border-color:#D4AC0D; color:#F1C40F; }
.btn-op:hover  { transform: translateY(-1px); filter: brightness(1.1); }

.node-detail-card {
  background: var(--bg-card);
  border: 0.5px solid var(--border-primary);
  border-radius: 8px;
  padding: 14px;
}

.detail-badge {
  display: inline-block;
  font-size: 11px;
  padding: 2px 10px;
  border-radius: 12px;
  margin-bottom: 8px;
}
.badge-major { background:rgba(192,57,43,0.2); color:#E74C3C; border:0.5px solid #C0392B; }
.badge-minor { background:rgba(212,172,13,0.2); color:#F1C40F; border:0.5px solid #D4AC0D; }

.detail-name {
  color: var(--text-primary);
  font-size: 15px;
  font-weight: 600;
  margin: 0 0 10px;
  font-family: 'Source Han Serif CN', serif;
}

.detail-row {
  display: flex;
  gap: 8px;
  margin-bottom: 6px;
}
.detail-label { font-size: 12px; color: var(--text-muted); white-space: nowrap; }
.detail-value { font-size: 12px; color: var(--text-secondary); }

.detail-content { margin-top: 10px; }
.detail-text {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.7;
  background: var(--bg-primary);
  border-radius: 4px;
  padding: 8px 10px;
  border-left: 2px solid var(--border-primary);
}

.rel-detail-card {
  background: var(--bg-card);
  border: 0.5px solid var(--border-primary);
  border-radius: 8px;
  padding: 14px;
  text-align: center;
}
.rel-path { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; justify-content: center; }
.rel-node { font-size: 12px; color: var(--text-primary); background: var(--bg-primary); padding: 3px 8px; border-radius: 4px; }
.rel-arrow { font-size: 11px; font-weight: 500; }

.divider-gold { border: none; border-top: 0.5px solid var(--border-primary); margin: 10px 0; }
</style>
