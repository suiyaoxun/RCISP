<template>
  <div class="kg-page">
    <div class="kg-main">
      <div class="kg-header">
        <div class="kg-title-group">
          <span class="kg-star">★</span>
          <div>
            <div class="kg-title">知识管理图谱</div>
            <div class="kg-subtitle">历史事件节点与事理关系的可视化编辑</div>
          </div>
        </div>
        <div class="kg-actions">
          <button class="btn-outline" @click="$router.back()">返回</button>
          <button class="btn-outline" @click="resetGraph">重置视角</button>
          <button class="btn-outline" @click="toggleLayout">切换布局</button>
          <button class="btn-outline" @click="loadGraphData">刷新图谱</button>
        </div>
      </div>

      <div ref="graphChart" class="graph-canvas"></div>
    </div>

    <div class="kg-panel">
      <div class="panel-section">
        <div class="section-title">节点操作</div>
        <div class="op-grid">
          <button class="op-btn add" @click="showAddNode = true">添加节点</button>
          <button class="op-btn edit" @click="showEditNode = true">修改节点</button>
          <button class="op-btn delete" @click="showDeleteNode = true">删除节点</button>
          <button class="op-btn query" @click="showQueryNode = true">查询节点</button>
        </div>
      </div>

      <div class="panel-section">
        <div class="section-title">关系操作</div>
        <div class="op-grid">
          <button class="op-btn add" @click="showAddRel = true">添加关系</button>
          <button class="op-btn edit" @click="notImplemented('修改关系')">修改关系</button>
          <button class="op-btn delete" @click="showDeleteRel = true">删除关系</button>
          <button class="op-btn query" @click="notImplemented('查询关系')">查询关系</button>
        </div>
      </div>

      <div class="panel-section" v-if="selectedNode">
        <div class="section-title">事件详情</div>
        <div class="detail-card">
          <div class="detail-badge" :class="selectedNode.label === 'MajorEvent' ? 'badge-major' : 'badge-minor'">
            {{ selectedNode.label === 'MajorEvent' ? '大事件' : '小事件' }}
          </div>
          <div class="detail-name">{{ selectedNode.name }}</div>
          <div class="detail-row" v-if="selectedNode.timeSpan || selectedNode.time">
            <span>⏱</span>
            <span>{{ selectedNode.timeSpan || selectedNode.time }}</span>
          </div>
          <div class="detail-row" v-if="selectedNode.location">
            <span>📍</span>
            <span>{{ selectedNode.location }}</span>
          </div>
          <div class="detail-row" v-if="selectedNode.commander">
            <span>👤</span>
            <span>{{ selectedNode.commander }}</span>
          </div>
          <div class="detail-row" v-if="selectedNode.eventType">
            <span>🏷</span>
            <span>{{ selectedNode.eventType }}</span>
          </div>
          <div class="detail-content" v-if="selectedNode.content">
            <div class="detail-label">历史记载</div>
            <div>{{ selectedNode.content }}</div>
          </div>
        </div>
      </div>

      <div class="panel-section" v-if="selectedRelation">
        <div class="section-title">关系详情</div>
        <div class="detail-card">
          <div class="rel-preview">
            <span class="rel-node">{{ selectedRelation.source }}</span>
            <span class="rel-arrow" :style="{ color: getRelColor(selectedRelation.type) }">
              ──{{ getRelLabel(selectedRelation.type) }}──▶
            </span>
            <span class="rel-node">{{ selectedRelation.target }}</span>
          </div>
          <div class="rel-badge" :class="`badge-${(selectedRelation.type || '').toLowerCase()}`">
            {{ getRelLabel(selectedRelation.type) }}
          </div>
        </div>
      </div>
    </div>

    <!-- 添加节点 -->
    <el-dialog title="添加历史事件节点" :visible.sync="showAddNode" width="560px" custom-class="red-dialog">
      <el-form :model="nodeForm" :rules="nodeRules" ref="nodeFormRef" label-width="90px">
        <el-form-item label="节点类型" prop="label">
          <el-radio-group v-model="nodeForm.label">
            <el-radio label="MajorEvent"><span class="radio-label major">大事件</span></el-radio>
            <el-radio label="MinorEvent"><span class="radio-label minor">小事件</span></el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="事件ID" prop="eventId">
          <el-input v-model="nodeForm.eventId" :placeholder="nodeForm.label==='MajorEvent' ? '如：CZ-19' : '如：CZ-056'" />
        </el-form-item>
        <el-form-item label="事件名称" prop="name">
          <el-input v-model="nodeForm.name" placeholder="如：三大主力红军会师" />
        </el-form-item>
        <el-form-item label="时间区间" prop="timeSpan">
          <el-input v-model="nodeForm.timeSpan" :placeholder="nodeForm.label==='MajorEvent' ? '如：1936.10' : '如：1936.10.22'" />
        </el-form-item>
        <template v-if="nodeForm.label==='MinorEvent'">
          <el-form-item label="地理位置">
            <el-input v-model="nodeForm.location" placeholder="如：甘肃会宁" />
          </el-form-item>
          <el-form-item label="指挥官">
            <el-input v-model="nodeForm.commander" placeholder="多人用顿号分隔，如：毛泽东、朱德" />
          </el-form-item>
          <el-form-item label="事件类型">
            <el-select v-model="nodeForm.eventType" placeholder="选择类型" style="width:100%">
              <el-option label="战略决策类" value="战略决策类" />
              <el-option label="战役战斗类" value="战役战斗类" />
              <el-option label="会议决议类" value="会议决议类" />
              <el-option label="战略转移类" value="战略转移类" />
              <el-option label="政治工作类" value="政治工作类" />
            </el-select>
          </el-form-item>
          <el-form-item label="原始记载">
            <el-input v-model="nodeForm.content" type="textarea" :rows="4" placeholder="填写历史史料原文或摘录" />
          </el-form-item>
        </template>
        <template v-else>
          <el-form-item label="所属序号">
            <el-input v-model.number="nodeForm.seq" type="number" placeholder="大事件排序序号，如：19" />
          </el-form-item>
        </template>
      </el-form>
      <div slot="footer">
        <el-button @click="showAddNode = false">取消</el-button>
        <el-button type="primary" style="background:#C0281A;border-color:#C0281A" :loading="submitting" @click="submitAddNode">
          确认添加
        </el-button>
      </div>
    </el-dialog>

    <!-- 修改节点 -->
    <el-dialog title="修改事件节点" :visible.sync="showEditNode" width="560px" custom-class="red-dialog">
      <div v-if="!editTargetNode">
        <div class="search-tip">请输入事件名称或ID搜索要修改的节点：</div>
        <el-input v-model="editSearchKw" placeholder="输入事件名称或ID，如：遵义会议 或 CZ-05" @input="searchForEdit" clearable />
        <div class="edit-search-results" v-if="editSearchResults.length">
          <div class="esr-item" v-for="node in editSearchResults" :key="node.eventId" @click="selectEditTarget(node)">
            <span class="esr-badge" :class="node.label==='MajorEvent'?'major':'minor'">{{ node.label==='MajorEvent'?'大事件':'小事件' }}</span>
            <span class="esr-name">{{ node.name }}</span>
            <span class="esr-id">{{ node.eventId }}</span>
          </div>
        </div>
      </div>
      <div v-else>
        <div class="edit-target-header">
          <span class="esr-badge" :class="editTargetNode.label==='MajorEvent'?'major':'minor'">{{ editTargetNode.label==='MajorEvent'?'大事件':'小事件' }}</span>
          <span class="edit-target-name">{{ editTargetNode.name }}</span>
          <el-button type="text" style="color:#A86040;float:right" @click="editTargetNode = null">重新选择</el-button>
        </div>
        <el-form :model="editForm" label-width="90px" style="margin-top:14px">
          <el-form-item label="事件名称">
            <el-input v-model="editForm.name" />
          </el-form-item>
          <el-form-item label="时间区间">
            <el-input v-model="editForm.timeSpan" />
          </el-form-item>
          <template v-if="editTargetNode.label==='MinorEvent'">
            <el-form-item label="地理位置">
              <el-input v-model="editForm.location" />
            </el-form-item>
            <el-form-item label="指挥官">
              <el-input v-model="editForm.commander" />
            </el-form-item>
            <el-form-item label="事件类型">
              <el-select v-model="editForm.eventType" style="width:100%">
                <el-option label="战略决策类" value="战略决策类" />
                <el-option label="战役战斗类" value="战役战斗类" />
                <el-option label="会议决议类" value="会议决议类" />
                <el-option label="战略转移类" value="战略转移类" />
                <el-option label="政治工作类" value="政治工作类" />
              </el-select>
            </el-form-item>
            <el-form-item label="原始记载">
              <el-input v-model="editForm.content" type="textarea" :rows="4" />
            </el-form-item>
          </template>
        </el-form>
      </div>
      <div slot="footer" v-if="editTargetNode">
        <el-button @click="showEditNode = false; editTargetNode = null">取消</el-button>
        <el-button type="primary" style="background:#C0281A;border-color:#C0281A" :loading="submitting" @click="submitEditNode">保存修改</el-button>
      </div>
    </el-dialog>

    <!-- 删除节点 -->
    <el-dialog title="删除事件节点" :visible.sync="showDeleteNode" width="480px" custom-class="red-dialog">
      <div v-if="!deleteTargetNode">
        <div class="search-tip">搜索要删除的节点：</div>
        <el-input v-model="deleteSearchKw" placeholder="输入事件名称或ID" @input="searchForDelete" clearable />
        <div class="edit-search-results" v-if="deleteSearchResults.length">
          <div class="esr-item" v-for="node in deleteSearchResults" :key="node.eventId" @click="deleteTargetNode = node">
            <span class="esr-badge" :class="node.label==='MajorEvent'?'major':'minor'">{{ node.label==='MajorEvent'?'大事件':'小事件' }}</span>
            <span class="esr-name">{{ node.name }}</span>
            <span class="esr-id">{{ node.eventId }}</span>
          </div>
        </div>
      </div>
      <div v-else>
        <div class="delete-confirm">
          <div class="delete-icon">⚠️</div>
          <div class="delete-title">确认删除以下节点？</div>
          <div class="delete-card">
            <span class="esr-badge" :class="deleteTargetNode.label==='MajorEvent'?'major':'minor'">{{ deleteTargetNode.label==='MajorEvent'?'大事件':'小事件' }}</span>
            {{ deleteTargetNode.name }}（{{ deleteTargetNode.eventId }}）
          </div>
          <div class="delete-tips">⚡ 删除节点将同时删除该节点的所有关联关系，此操作不可恢复！</div>
        </div>
      </div>
      <div slot="footer" v-if="deleteTargetNode">
        <el-button @click="showDeleteNode = false; deleteTargetNode = null">取消</el-button>
        <el-button type="danger" :loading="submitting" @click="submitDeleteNode">确认删除</el-button>
      </div>
    </el-dialog>

    <!-- 查询节点 -->
    <el-dialog title="查询事件节点" :visible.sync="showQueryNode" width="680px" custom-class="red-dialog">
      <el-input v-model="queryKw" placeholder="输入事件名称、ID、地点、指挥官进行搜索…" @input="doQueryNode" clearable prefix-icon="el-icon-search" style="margin-bottom:14px" />
      <div class="query-result-list" v-if="queryResults.length || queryKw">
        <div v-if="queryResults.length" class="qrl-item" v-for="node in queryResults" :key="node.eventId" @click="locateNodeInGraph(node)">
          <div class="qrl-left">
            <span class="esr-badge" :class="node.label==='MajorEvent'?'major':'minor'">{{ node.label==='MajorEvent'?'大事件':'小事件' }}</span>
            <div class="qrl-name">{{ node.name }}</div>
            <div class="qrl-meta">{{ node.timeSpan || node.time }}{{ node.location ? ' · '+node.location : '' }}</div>
          </div>
          <div class="qrl-right">
            <el-button size="mini" type="text" style="color:#C0281A">在图谱中定位 →</el-button>
          </div>
        </div>
        <div class="qrl-empty" v-if="!queryResults.length && queryKw">未找到匹配的节点</div>
      </div>
    </el-dialog>

    <!-- 添加关系 -->
    <el-dialog title="添加事理关系" :visible.sync="showAddRel" width="520px" custom-class="red-dialog">
      <el-form :model="relForm" :rules="relRules" ref="relFormRef" label-width="90px">
        <el-form-item label="源事件" prop="source">
          <el-autocomplete
            v-model="relForm.sourceName"
            :fetch-suggestions="searchNodeSuggestions"
            placeholder="输入源事件名称"
            @select="selectSource"
            style="width:100%"
          />
          <span v-if="relForm.source" class="hint-text">ID: {{ relForm.source }}</span>
        </el-form-item>
        <el-form-item label="关系类型" prop="relType">
          <el-select v-model="relForm.relType" style="width:100%">
            <el-option value="FOLLOWS" label="顺承（FOLLOWS）—— 事件A时序上先于事件B" />
            <el-option value="CAUSES" label="因果（CAUSES）—— 事件A导致事件B发生" />
            <el-option value="ENABLES" label="使能（ENABLES）—— 事件A创造了事件B的条件" />
            <el-option value="CONTAINS" label="包含（CONTAINS）—— 大事件包含小事件" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标事件" prop="target">
          <el-autocomplete
            v-model="relForm.targetName"
            :fetch-suggestions="searchNodeSuggestions"
            placeholder="输入目标事件名称"
            @select="selectTarget"
            style="width:100%"
          />
          <span v-if="relForm.target" class="hint-text">ID: {{ relForm.target }}</span>
        </el-form-item>
        <el-form-item label="关系预览" v-if="relForm.source && relForm.target && relForm.relType">
          <div class="rel-preview">
            <span class="rp-node">{{ relForm.sourceName }}</span>
            <span class="rp-arrow" :style="{ color: getRelColor(relForm.relType) }">──{{ getRelLabel(relForm.relType) }}──▶</span>
            <span class="rp-node">{{ relForm.targetName }}</span>
          </div>
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showAddRel = false">取消</el-button>
        <el-button type="primary" style="background:#C0281A;border-color:#C0281A" :loading="submitting" @click="submitAddRel">确认添加关系</el-button>
      </div>
    </el-dialog>

    <!-- 删除关系 -->
    <el-dialog title="删除事理关系" :visible.sync="showDeleteRel" width="560px" custom-class="red-dialog">
      <el-form label-width="90px">
        <el-form-item label="源事件">
          <el-autocomplete v-model="delRelForm.sourceName" :fetch-suggestions="searchNodeSuggestions" placeholder="输入源事件名称" @select="selectDelSource" style="width:100%" />
        </el-form-item>
        <el-form-item label="选择关系" v-if="relOptions.length">
          <el-select v-model="delRelForm.selectedRel" style="width:100%" placeholder="选择要删除的关系">
            <el-option v-for="r in relOptions" :key="r.key" :value="r.key" :label="`${r.typeCn} → ${r.targetName}`" />
          </el-select>
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showDeleteRel = false">取消</el-button>
        <el-button type="danger" :disabled="!delRelForm.selectedRel" :loading="submitting" @click="submitDeleteRel">确认删除关系</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import * as echarts from 'echarts'
import axios from 'axios'
import dataServerIp from '../../assets/js/dataserverip'

const api = axios.create({ baseURL: dataServerIp.dataServerIp, timeout: 15000 })

export default {
  name: 'KnowledgeGraphEditor',
  data() {
    return {
      chart: null,
      selectedNode: null,
      selectedRelation: null,
      allNodes: [],
      allLinks: [],
      nodeIndexMap: {},
      layoutMode: 'force',

      showAddNode: false,
      showEditNode: false,
      showDeleteNode: false,
      showQueryNode: false,
      showAddRel: false,
      showDeleteRel: false,
      submitting: false,

      nodeForm: {
        label: 'MinorEvent',
        eventId: '',
        name: '',
        timeSpan: '',
        location: '',
        commander: '',
        eventType: '',
        content: '',
        seq: null
      },
      nodeRules: {
        eventId: [{ required: true, message: '请输入事件ID', trigger: 'blur' }],
        name: [{ required: true, message: '请输入事件名称', trigger: 'blur' }],
        label: [{ required: true }]
      },

      editSearchKw: '',
      editSearchResults: [],
      editTargetNode: null,
      editForm: { name: '', timeSpan: '', location: '', commander: '', eventType: '', content: '' },

      deleteSearchKw: '',
      deleteSearchResults: [],
      deleteTargetNode: null,

      queryKw: '',
      queryResults: [],

      relForm: { source: '', sourceName: '', relType: 'FOLLOWS', target: '', targetName: '' },
      relRules: {
        source: [{ required: true, message: '请选择源事件' }],
        relType: [{ required: true, message: '请选择关系类型' }],
        target: [{ required: true, message: '请选择目标事件' }]
      },

      relOptions: [],
      delRelForm: { source: '', sourceName: '', selectedRel: null }
    }
  },
  mounted() {
    this.initChart()
    this.loadGraphData()
    window.addEventListener('resize', this.onResize)
    // 自动高亮跳转指定节点
    const focusId = this.$route?.query?.focus
    if (focusId) {
      // 等待图谱渲染后高亮
      setTimeout(() => {
        this.highlightNode(focusId)
        // 自动选中节点详情
        const node = (this.allNodes || []).find(n => String(n.eventId) === String(focusId))
        if (node) this.selectedNode = node
      }, 800)
    }
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.onResize)
    if (this.chart) {
      this.chart.dispose()
      this.chart = null
    }
  },
  methods: {
    async loadGraphData() {
      try {
        const res = await api.get('/api/graph/full')
        this.allNodes = res.data.nodes || []
        this.allLinks = res.data.links || []
        this.renderGraph(this.allNodes, this.allLinks)
      } catch (e) {
        console.error('图谱加载失败', e)
      }
    },

    initChart() {
      this.chart = echarts.init(this.$refs.graphChart, null, { renderer: 'canvas' })
      this.chart.on('click', params => {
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
        FOLLOWS: { color: '#3498DB', width: 1.5, type: 'solid', label: '顺承' },
        CAUSES: { color: '#E74C3C', width: 2.5, type: 'solid', label: '因果' },
        ENABLES: { color: '#27AE60', width: 1.5, type: 'dashed', label: '使能' },
        CONTAINS: { color: '#7F8C8D', width: 1.0, type: 'solid', label: '包含' }
      }

      const indexMap = {}
      const echartsNodes = (nodes || []).map((n, idx) => {
        const id = String(n.eventId)
        indexMap[id] = idx
        return {
          id,
          name: n.name,
          detail: { ...n, type: n.label },
          symbolSize: n.label === 'MajorEvent' ? 42 : 24,
          itemStyle: {
            color: n.label === 'MajorEvent' ? '#C0281A' : '#D4940A',
            borderColor: '#F9E6D3',
            borderWidth: 2,
            shadowColor: 'rgba(192,40,26,0.35)',
            shadowBlur: 12
          },
          label: {
            show: n.label === 'MajorEvent',
            color: '#fff',
            fontSize: n.label === 'MajorEvent' ? 14 : 11,
            fontWeight: 600
          }
        }
      })
      this.nodeIndexMap = indexMap

      const echartsLinks = (links || []).map(l => {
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
            opacity: 0.85
          },
          emphasis: {
            lineStyle: { width: style.width + 1, opacity: 1 }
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
            edgeLength: [80, 160],
            gravity: 0.05,
            layoutAnimation: true
          },
          emphasis: { focus: 'adjacency' }
        }]
      }, true)
      this.onResize()
    },

    onResize() {
      if (this.chart) {
        this.chart.resize()
      }
    },

    filterGraph() {
      this.renderGraph(this.allNodes, this.allLinks)
    },

    resetGraph() {
      if (!this.chart) return
      this.chart.dispatchAction({ type: 'restore' })
      this.selectedNode = null
      this.selectedRelation = null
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

    async submitAddNode() {
      this.$refs.nodeFormRef.validate(async valid => {
        if (!valid) return
        this.submitting = true
        try {
          await api.post('/api/nodes', this.nodeForm)
          this.$message({ message: '节点添加成功！', type: 'success' })
          this.showAddNode = false
          this.nodeForm = { label: 'MinorEvent', eventId: '', name: '', timeSpan: '', location: '', commander: '', eventType: '', content: '', seq: null }
          await this.loadGraphData()
        } catch (e) {
          this.$message.error('添加失败：' + ((e.response && e.response.data && e.response.data.error) || e.message || e))
        } finally {
          this.submitting = false
        }
      })
    },

    async searchForEdit() {
      if (!this.editSearchKw) {
        this.editSearchResults = []
        return
      }
      const res = await api.get('/api/events/search', { params: { q: this.editSearchKw, limit: 8 } })
      this.editSearchResults = res.data || []
    },
    async searchForDelete() {
      if (!this.deleteSearchKw) {
        this.deleteSearchResults = []
        return
      }
      const res = await api.get('/api/events/search', { params: { q: this.deleteSearchKw, limit: 8 } })
      this.deleteSearchResults = res.data || []
    },
    async doQueryNode() {
      if (!this.queryKw) {
        this.queryResults = []
        return
      }
      const res = await api.get('/api/events/search', { params: { q: this.queryKw, limit: 20 } })
      this.queryResults = res.data || []
    },

    selectEditTarget(node) {
      this.editTargetNode = node
      this.editForm = {
        name: node.name,
        timeSpan: node.timeSpan || node.time || '',
        location: node.location || '',
        commander: node.commander || '',
        eventType: node.eventType || '',
        content: node.content || ''
      }
    },

    async submitEditNode() {
      if (!this.editTargetNode) return
      this.submitting = true
      try {
        await api.put(`/api/nodes/${encodeURIComponent(this.editTargetNode.eventId)}`, this.editForm)
        this.$message({ message: '节点修改成功！', type: 'success' })
        this.showEditNode = false
        this.editTargetNode = null
        await this.loadGraphData()
      } catch (e) {
        this.$message.error('修改失败：' + ((e.response && e.response.data && e.response.data.error) || e.message || e))
      } finally {
        this.submitting = false
      }
    },

    async submitDeleteNode() {
      if (!this.deleteTargetNode) return
      this.submitting = true
      try {
        await api.delete(`/api/nodes/${encodeURIComponent(this.deleteTargetNode.eventId)}`)
        this.$message({ message: '节点已删除', type: 'success' })
        this.showDeleteNode = false
        this.deleteTargetNode = null
        await this.loadGraphData()
      } catch (e) {
        this.$message.error('删除失败：' + ((e.response && e.response.data && e.response.data.error) || e.message || e))
      } finally {
        this.submitting = false
      }
    },

    locateNodeInGraph(node) {
      this.highlightNode(node.eventId)
      this.showQueryNode = false
    },

    async searchNodeSuggestions(queryString, cb) {
      if (!queryString) {
        cb([])
        return
      }
      const res = await api.get('/api/events/search', { params: { q: queryString, limit: 8 } })
      cb((res.data || []).map(n => ({ value: n.name, ...n })))
    },
    selectSource(item) {
      this.relForm.source = item.eventId
      this.relForm.sourceName = item.name
    },
    selectTarget(item) {
      this.relForm.target = item.eventId
      this.relForm.targetName = item.name
    },
    selectDelSource(item) {
      this.delRelForm.source = item.eventId
      this.delRelForm.sourceName = item.name
      this.loadRelOptions()
    },

    async submitAddRel() {
      this.$refs.relFormRef.validate(async valid => {
        if (!valid) return
        if (this.relForm.source === this.relForm.target) {
          this.$message.error('源事件和目标事件不能相同')
          return
        }
        this.submitting = true
        try {
          await api.post('/api/relations', {
            source: this.relForm.source,
            target: this.relForm.target,
            relType: this.relForm.relType
          })
          this.$message({ message: '关系添加成功！', type: 'success' })
          this.showAddRel = false
          this.relForm = { source: '', sourceName: '', relType: 'FOLLOWS', target: '', targetName: '' }
          await this.loadGraphData()
        } catch (e) {
          this.$message.error('添加关系失败：' + ((e.response && e.response.data && e.response.data.error) || e.message || e))
        } finally {
          this.submitting = false
        }
      })
    },

    async loadRelOptions() {
      if (!this.delRelForm.source) {
        this.relOptions = []
        return
      }
      const res = await api.get(`/api/relations/outgoing/${encodeURIComponent(this.delRelForm.source)}`)
      this.relOptions = res.data || []
    },

    async submitDeleteRel() {
      const rel = this.relOptions.find(r => r.key === this.delRelForm.selectedRel)
      if (!rel) return
      this.submitting = true
      try {
        await api.delete('/api/relations', { data: { source: this.delRelForm.source, target: rel.target, relType: rel.type } })
        this.$message({ message: '关系已删除', type: 'success' })
        this.showDeleteRel = false
        this.delRelForm = { source: '', sourceName: '', selectedRel: null }
        this.relOptions = []
        await this.loadGraphData()
      } catch (e) {
        this.$message.error('删除关系失败：' + ((e.response && e.response.data && e.response.data.error) || e.message || e))
      } finally {
        this.submitting = false
      }
    },

    getRelColor(type) {
      const map = { FOLLOWS: '#3498DB', CAUSES: '#E74C3C', ENABLES: '#27AE60', CONTAINS: '#7F8C8D' }
      return map[type] || '#7F8C8D'
    },
    getRelLabel(type) {
      const map = { FOLLOWS: '顺承', CAUSES: '因果', ENABLES: '使能', CONTAINS: '包含' }
      return map[type] || type
    },

    notImplemented(name) {
      if (this.$message && typeof this.$message.info === 'function') {
        this.$message.info(`${name} 功能待后续增强`)
      }
    }
  }
}
</script>

<style scoped>
.kg-page { display: flex; height: calc(100vh - 56px); overflow: hidden; background: #FDF4E7; }
.kg-main { flex: 1; display: flex; flex-direction: column; min-width: 0; }
.kg-header { display: flex; align-items: center; justify-content: space-between; padding: 18px 22px; background: rgba(255,248,235,0.95); border-bottom: 1px solid rgba(200,134,10,0.25); }
.kg-title-group { display: flex; align-items: center; gap: 12px; }
.kg-star { color: #D4940A; font-size: 22px; }
.kg-title { font-size: 18px; font-weight: 700; color: #C0281A; }
.kg-subtitle { font-size: 12px; color: #8A6A50; margin-top: 2px; }
.kg-actions { display: flex; align-items: center; gap: 10px; }
.btn-outline { border: 1px solid rgba(192,40,26,0.18); background: #fff; color: #C0281A; padding: 8px 14px; border-radius: 8px; cursor: pointer; }
.btn-outline:hover { background: rgba(192,40,26,0.08); }
.graph-canvas { flex: 1; min-height: 0; }
.kg-panel { width: 340px; background: #fff8f2; border-left: 0.5px solid rgba(200,134,10,0.2); padding: 18px 16px; overflow-y: auto; }
.section-title { font-size: 13px; font-weight: 700; color: #C0281A; border-left: 3px solid #D4940A; padding-left: 10px; margin-bottom: 12px; }
.op-grid { display: grid; grid-template-columns: repeat(2,1fr); gap: 10px; }
.op-btn { border: none; border-radius: 10px; padding: 10px 0; font-size: 13px; font-weight: 600; cursor: pointer; transition: transform 0.15s ease; }
.op-btn:hover { transform: translateY(-1px); }
.op-btn.add { background: #FDE7E2; color: #C0281A; }
.op-btn.edit { background: #FFF4E4; color: #D4940A; }
.op-btn.delete { background: #FCE4E1; color: #B03B2F; }
.op-btn.query { background: #F8F2E8; color: #8A6A50; }
.detail-card { background: #fff; border: 1px solid rgba(200,134,10,0.15); border-radius: 14px; padding: 16px; box-shadow: 0 10px 25px rgba(192,40,26,0.05); }
.detail-badge { display: inline-block; padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: 700; margin-bottom: 12px; }
.badge-major { color: #C0281A; border: 0.5px solid rgba(192,40,26,0.15); background: rgba(192,40,26,0.08); }
.badge-minor { color: #D4940A; border: 0.5px solid rgba(212,148,10,0.18); background: rgba(212,148,10,0.08); }
.detail-name { font-size: 16px; font-weight: 700; color: #3A1508; margin-bottom: 14px; }
.detail-row { display: flex; align-items: center; gap: 10px; font-size: 13px; color: #5A3A20; margin-bottom: 10px; }
.detail-label { font-size: 12px; color: #A86040; margin-bottom: 6px; }
.detail-content { background: #FFF5EA; border: 0.5px solid #E8D8C0; border-radius: 10px; padding: 12px; color: #5A3A20; line-height: 1.75; }
.rel-preview { display: flex; align-items: center; gap: 8px; background: #FFF5EA; padding: 10px 12px; border-radius: 10px; border: 0.5px solid #E8D8C0; }
.rel-node { font-size: 13px; font-weight: 600; color: #3A1508; }
.rel-arrow { font-size: 12px; font-weight: 700; }
.search-tip { margin-bottom: 12px; color: #A86040; font-size: 13px; }
.edit-search-results { max-height: 220px; overflow-y: auto; margin-top: 10px; border: 0.5px solid #E8D8C0; border-radius: 6px; }
.esr-item { display: flex; align-items: center; gap: 10px; padding: 10px 14px; cursor: pointer; border-bottom: 0.5px solid #F0E0C0; transition: background 0.15s; }
.esr-item:hover { background: #FFF5EA; }
.esr-badge { font-size: 10px; padding: 2px 8px; border-radius: 10px; font-weight: 500; flex-shrink: 0; }
.esr-badge.major { background: rgba(192,40,26,0.1); color: #C0281A; border: 0.5px solid #C0281A; }
.esr-badge.minor { background: rgba(212,148,10,0.1); color: #D4940A; border: 0.5px solid #D4940A; }
.esr-name { flex: 1; font-size: 13px; color: #3A1508; font-weight: 500; }
.esr-id { font-size: 11px; color: #A86040; }
.delete-confirm { text-align: center; padding: 20px 0; }
.delete-icon { font-size: 48px; margin-bottom: 12px; }
.delete-title { font-size: 16px; font-weight: 700; color: #C0281A; margin-bottom: 10px; }
.delete-card { font-size: 14px; color: #3A1508; background: #FFF5EA; padding: 12px; border-radius: 10px; border: 0.5px solid #D4940A; margin: 0 auto; max-width: 420px; }
.delete-tips { font-size: 12px; color: #C0281A; margin-top: 10px; }
.query-result-list { max-height: 360px; overflow-y: auto; }
.qrl-item { display: flex; align-items: center; justify-content: space-between; padding: 12px 14px; border-bottom: 0.5px solid #F0E0C0; cursor: pointer; transition: background 0.15s; }
.qrl-item:hover { background: #FFF5EA; }
.qrl-left { min-width: 0; }
.qrl-name { font-size: 14px; font-weight: 600; color: #3A1508; margin: 4px 0 3px; }
.qrl-meta { font-size: 11px; color: #A86040; }
.qrl-empty { padding: 18px 14px; color: #A86040; font-size: 13px; }
.hint-text { font-size: 11px; color: #A86040; }
.rel-preview { display: flex; align-items: center; gap: 8px; }
.rp-node { padding: 4px 10px; background: #fff; border-radius: 8px; border: 0.5px solid #D4940A; font-size: 12px; font-weight: 600; color: #3A1508; }
</style>