<template>
  <div class="elv-page">
    <!-- 页面标题栏 -->
    <div class="elv-topbar">
      <div class="elv-title-group">
        <button class="btn-outline" style="margin-right:12px" @click="$router.back()">返回</button>
        <span class="elv-star">★</span>
        <span class="elv-title">长征事理图谱</span>
        <span class="elv-sep">|</span>
        <span class="elv-sub">脉络展开视图</span>
      </div>

      <!-- 统计徽章 -->
      <div class="elv-badges">
        <span class="badge red">● 主要事件 {{ majorCount }}</span>
        <span class="badge orange">● 关联事件 {{ minorCount }}</span>
        <span class="badge blue">● 关系链 {{ relCount }}</span>
      </div>

      <!-- 操作按钮 -->
      <div class="elv-actions">
        <button class="btn-reset" @click="resetView">重置视图</button>
        <button class="btn-sort" :class="{active: sortMode==='time'}" @click="sortMode='time'">
          时序排布
        </button>
        <button class="btn-sort" :class="{active: sortMode==='rel'}" @click="sortMode='rel'">
          关系排布
        </button>
      </div>
    </div>

    <!-- 主体区域：左侧时间轴 + 右侧详情 -->
    <div class="elv-body">

      <!-- 左侧：时间轴脉络 -->
      <div class="elv-timeline-panel" ref="timelinePanel">
        <!-- 加载提示 -->
        <div class="elv-loading" v-if="loading">
          <div class="loading-ring"></div>
          <span>正在加载事理图谱数据…</span>
        </div>

        <!-- 空状态 -->
        <div class="elv-empty" v-else-if="!loading && majorEvents.length === 0">
          <div class="empty-icon">🗺️</div>
          <div class="empty-text">暂无数据，请检查Neo4j连接</div>
          <button class="btn-retry" @click="loadData">重新加载</button>
        </div>

        <!-- 时间轴主体 -->
        <div class="timeline-wrap" v-else>
          <!-- 主轴线 -->
          <div class="tl-main-line"></div>

          <!-- 大事件节点列表 -->
          <div
            v-for="(event, idx) in majorEvents"
            :key="event.eventId"
            class="tl-major-item"
            :class="{ active: activeId === event.eventId, expanded: event.expanded }"
            :data-id="event.eventId"
          >
            <!-- 节点圆点 -->
            <div class="tl-dot-wrap">
              <div class="tl-dot major-dot" @click="selectMajor(event)">
                <span class="dot-index">{{ idx + 1 }}</span>
              </div>
              <!-- 关系标签（指向下一个大事件） -->
              <div
                class="tl-rel-tag"
                v-if="idx < majorEvents.length - 1 && event.relToNext"
                :style="{ color: getRelColor(event.relToNext), borderColor: getRelColor(event.relToNext) }"
              >
                {{ event.relToNext }}
              </div>
            </div>

            <!-- 大事件内容卡片 -->
            <div class="tl-major-card" @click="selectMajor(event)">
              <div class="mc-header">
                <span class="mc-date">{{ event.timeSpan }}</span>
                <span class="mc-expand-btn" @click.stop="toggleExpand(event)">
                  {{ event.expanded ? '▲ 收起' : '▼ 展开小事件' }}
                  <span class="mc-count">({{ event.minorCount || 0 }})</span>
                </span>
              </div>
              <div class="mc-name">{{ event.name }}</div>

              <!-- 展开后的小事件列表 -->
              <transition name="expand-list">
                <div class="minor-list" v-if="event.expanded">
                  <div
                    v-for="minor in event.minorEvents"
                    :key="minor.eventId"
                    class="minor-item"
                    @click.stop="selectMinor(minor)"
                    :class="{ active: activeMinorId === minor.eventId }"
                  >
                    <span class="mi-dot"></span>
                    <div class="mi-content">
                      <div class="mi-name">{{ minor.name }}</div>
                      <div class="mi-time" v-if="minor.time">{{ minor.time }}</div>
                    </div>
                  </div>
                </div>
              </transition>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：详情面板 -->
      <div class="elv-detail-panel">
        <!-- 未选中状态 -->
        <div class="detail-placeholder" v-if="!selectedEvent && !selectedMinor">
          <div class="ph-icon">⭐</div>
          <div class="ph-text">点击左侧事件节点</div>
          <div class="ph-sub">查看事件详情与事理关系</div>
          <!-- 快速引导 -->
          <div class="ph-hints">
            <div class="hint-item" v-for="hint in guideHints" :key="hint.id"
                 @click="quickSelect(hint.id)">
              <span class="hint-dot" :style="{background: hint.color}"></span>
              <span>{{ hint.name }}</span>
            </div>
          </div>
        </div>

        <!-- 大事件详情 -->
        <div class="detail-content" v-if="selectedEvent && !selectedMinor">
          <div class="dc-badge major-badge">大事件</div>
          <h2 class="dc-name">{{ selectedEvent.name }}</h2>
          <div class="dc-meta-row">
            <span class="dc-meta" v-if="selectedEvent.timeSpan">
              ⏱ {{ selectedEvent.timeSpan }}
            </span>
          </div>

          <!-- 事理关系区块 -->
          <div class="dc-section-title">
            <span class="dcs-icon">🔗</span> 事理关系链
          </div>
          <div class="dc-rel-list">
            <!-- 前因（哪些事件CAUSES/ENABLES了它） -->
            <div class="rel-group" v-if="selectedEvent.inRels && selectedEvent.inRels.length">
              <div class="rg-label inbound">← 前因事件</div>
              <div class="rg-item" v-for="r in selectedEvent.inRels" :key="r.id">
                <span class="rg-rel-type"
                      :style="{color: getRelColor(r.type), borderColor: getRelColor(r.type)}">
                  {{ r.type }}
                </span>
                <span class="rg-name" @click="quickJump(r.id)">{{ r.name }}</span>
              </div>
            </div>

            <!-- 后果（它CAUSES/FOLLOWS/ENABLES哪些事件） -->
            <div class="rel-group" v-if="selectedEvent.outRels && selectedEvent.outRels.length">
              <div class="rg-label outbound">→ 后续影响</div>
              <div class="rg-item" v-for="r in selectedEvent.outRels" :key="r.id">
                <span class="rg-name" @click="quickJump(r.id)">{{ r.name }}</span>
                <span class="rg-rel-type"
                      :style="{color: getRelColor(r.type), borderColor: getRelColor(r.type)}">
                  {{ r.type }}
                </span>
              </div>
            </div>
          </div>

          <!-- 包含的小事件 -->
          <div class="dc-section-title">
            <span class="dcs-icon">📌</span>
            包含小事件（{{ selectedEvent.minorCount || 0 }}个）
          </div>
          <div class="dc-minor-grid">
            <div
              class="dmg-item"
              v-for="m in selectedEvent.minorEvents"
              :key="m.eventId"
              @click="selectMinor(m)"
            >
              <div class="dmi-name">{{ m.name }}</div>
              <div class="dmi-time" v-if="m.time">{{ m.time }}</div>
            </div>
          </div>

          <!-- 跳转到知识管理图谱 -->
          <button class="btn-goto-graph" @click="gotoGraph(selectedEvent.eventId)">
            在知识图谱中查看 →
          </button>
        </div>

        <!-- 小事件详情 -->
        <div class="detail-content" v-if="selectedMinor">
          <button class="btn-back" @click="selectedMinor = null">← 返回大事件</button>
          <div class="dc-badge minor-badge">小事件</div>
          <h2 class="dc-name">{{ selectedMinor.name }}</h2>
          <div class="dc-meta-row">
            <span class="dc-meta" v-if="selectedMinor.time">⏱ {{ selectedMinor.time }}</span>
            <span class="dc-meta" v-if="selectedMinor.location">📍 {{ selectedMinor.location }}</span>
          </div>
          <div class="dc-meta-row" v-if="selectedMinor.commander">
            <span class="dc-meta">👤 {{ selectedMinor.commander }}</span>
          </div>
          <div class="dc-meta-row" v-if="selectedMinor.eventType">
            <span class="dc-meta">🏷 {{ selectedMinor.eventType }}</span>
          </div>
          <div class="dc-content-box" v-if="selectedMinor.content">
            <div class="dc-section-title">📜 原始记载</div>
            <div class="dc-content-text">{{ selectedMinor.content }}</div>
          </div>
          <!-- 小事件的事理关系 -->
          <div class="dc-section-title" v-if="selectedMinor.rels && selectedMinor.rels.length">
            🔗 相关事理关系
          </div>
          <div class="dc-rel-list" v-if="selectedMinor.rels && selectedMinor.rels.length">
            <div class="rg-item" v-for="r in selectedMinor.rels" :key="r.id">
              <span class="rg-rel-type" :style="{color: getRelColor(r.type), borderColor: getRelColor(r.type)}">{{ r.type }}</span>
              <span class="rg-name">{{ r.name }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import dataServerIp from '../../assets/js/dataserverip'

const REL_COLOR = {
  'FOLLOWS': '#1A6EB5', '顺承': '#1A6EB5',
  'CAUSES':  '#C0281A', '因果': '#C0281A',
  'ENABLES': '#1A8050', '使能': '#1A8050',
  'CONTAINS':'#8A8A7A', '包含': '#8A8A7A',
}

const api = axios.create({
  baseURL: dataServerIp.dataServerIp,
  timeout: 15000
})

export default {
  name: 'EventLogicView',
  data() {
    return {
      loading: false,
      majorEvents: [],
      activeId: null,
      activeMinorId: null,
      selectedEvent: null,
      selectedMinor: null,
      sortMode: 'time',
      guideHints: [
        { id:'CZ-01', name:'序幕与准备阶段', color:'#C0281A' },
        { id:'CZ-05', name:'遵义会议',       color:'#E0A020' },
        { id:'CZ-03', name:'湘江战役',        color:'#C0281A' },
        { id:'CZ-06', name:'四渡赤水',        color:'#1A6EB5' },
      ],
    }
  },
  computed: {
    majorCount() { return this.majorEvents.length },
    minorCount() { return this.majorEvents.reduce((s, e) => s + (e.minorCount || 0), 0) },
    relCount()   { return this.majorEvents.reduce((s, e) => s + (e.outRels?.length || 0), 0) },
  },
  mounted() {
    this.loadData()
  },
  methods: {
    normalizeRelId(id) {
      return String(id || '').replace(/^[SM]_/, '')
    },
    async loadMinorDetail(minorId, fallback = {}) {
      try {
        const { data } = await api.get('/events/minorDetail', { params: { mid: minorId } })
        const node = data?.node || {}
        const related = data?.related || []
        return {
          ...fallback,
          ...node,
          eventId: node.eventId || fallback.eventId || minorId,
          name: node.name || fallback.name || minorId,
          time: node.date || node.time || fallback.time || '',
          location: node.location || fallback.location || '',
          commander: node.commander || fallback.commander || '',
          eventType: node.type || node.eventType || fallback.eventType || '',
          content: node.content || node.description || fallback.content || '',
          rels: related.map(r => ({
            id: r.entityId || `${minorId}-${r.rel}-${r.name}`,
            name: r.name || r.entityId,
            type: r.rel || '关联',
            label: r.label || ''
          }))
        }
      } catch (e) {
        return {
          ...fallback,
          eventId: fallback.eventId || minorId,
          rels: fallback.rels || []
        }
      }
    },
    async loadData() {
      this.loading = true
      try {
        const { data: majors } = await api.get('/api/events/major')
        const { data: majorRelRes } = await api.get('/events/majorRelations')
        const majorRels = (majorRelRes?.data || []).map(r => ({
          source: this.normalizeRelId(r.source),
          target: this.normalizeRelId(r.target),
          type: r.value || r.type || r.name || 'CONTAINS'
        }))

        const minorMap = {}
        await Promise.all(
          majors.map(async (m) => {
            const { data: minorsRes } = await api.get('/events/minorsByMajor', { params: { sid: m.eventId } })
            const minorBaseList = (minorsRes?.data || []).map(minor => ({
              eventId: minor.id,
              name: minor.name,
              seq: minor.seq
            }))
            minorMap[m.eventId] = await Promise.all(
              minorBaseList.map(minor => this.loadMinorDetail(minor.eventId, minor))
            )
          })
        )

        this.majorEvents = majors.map((m, idx) => {
          const outRels = majorRels
            .filter(r => r.source === m.eventId)
            .map(r => {
              const target = majors.find(e => e.eventId === r.target)
              return { id: r.target, name: target?.name || r.target, type: r.type }
            })
          const inRels = majorRels
            .filter(r => r.target === m.eventId)
            .map(r => {
              const src = majors.find(e => e.eventId === r.source)
              return { id: r.source, name: src?.name || r.source, type: r.type }
            })

          const nextRel = majorRels.find(r => r.source === m.eventId)

          return {
            ...m,
            expanded: false,
            minorEvents: minorMap[m.eventId] || [],
            minorCount: (minorMap[m.eventId] || []).length,
            outRels,
            inRels,
            relToNext: nextRel?.type || null,
          }
        })

        // 默认展开并选中第一个
        if (this.majorEvents.length > 0) {
          this.selectMajor(this.majorEvents[0])
        }
      } catch (e) {
        console.error('[EventLogicView] 数据加载失败:', e)
        // 降级：使用静态演示数据
        this.loadStaticData()
      } finally {
        this.loading = false
      }
    },

    loadStaticData() {
      // 静态演示数据，确保页面不空白
      this.majorEvents = [
        { eventId:'CZ-01', name:'序幕与准备阶段', timeSpan:'1934.07-10', expanded:false,
          minorCount:2, relToNext:'顺承',
          outRels:[{id:'CZ-02',name:'长征开始与突破封锁线',type:'顺承'}],
          inRels:[],
          minorEvents:[
            { eventId:'CZ-001', name:'红7军团北上抗日先遣队从瑞金出发', time:'1934.07' },
            { eventId:'CZ-002', name:'中央苏区进行扩红与物资筹集', time:'1934.09' },
          ]
        },
        { eventId:'CZ-02', name:'长征开始与突破封锁线', timeSpan:'1934.10-11', expanded:false,
          minorCount:3, relToNext:'顺承',
          outRels:[{id:'CZ-03',name:'湘江战役',type:'顺承'}],
          inRels:[{id:'CZ-01',name:'序幕与准备阶段',type:'顺承'}],
          minorEvents:[
            { eventId:'CZ-003', name:'中央红军从瑞金出发开始长征', time:'1934.10.10' },
            { eventId:'CZ-004', name:'突破第一道封锁线', time:'1934.10' },
            { eventId:'CZ-005', name:'突破第二第三道封锁线', time:'1934.11' },
          ]
        },
        { eventId:'CZ-03', name:'湘江战役', timeSpan:'1934.11.25-12.01', expanded:false,
          minorCount:2, relToNext:'因果',
          outRels:[{id:'CZ-04',name:'通道转兵与黎平会议',type:'因果'}],
          inRels:[{id:'CZ-02',name:'长征开始与突破封锁线',type:'顺承'}],
          minorEvents:[
            { eventId:'CZ-006', name:'下达突破第四道封锁线命令', time:'1934.11.25' },
            { eventId:'CZ-007', name:'湘江东西两岸激战，主力渡湘江', time:'1934.11.27-12.01' },
          ]
        },
        { eventId:'CZ-04', name:'通道转兵与黎平会议', timeSpan:'1934.12', expanded:false,
          minorCount:3, relToNext:'顺承',
          outRels:[{id:'CZ-05',name:'遵义会议',type:'顺承'}],
          inRels:[{id:'CZ-03',name:'湘江战役',type:'因果'}],
          minorEvents:[
            { eventId:'CZ-008', name:'占领通道城实施转兵', time:'1934.12.11' },
            { eventId:'CZ-009', name:'召开黎平会议决定向黔北发展', time:'1934.12.18' },
            { eventId:'CZ-010', name:'猴场会议确定渡江后行动方针', time:'1934.12.31' },
          ]
        },
        { eventId:'CZ-05', name:'遵义会议', timeSpan:'1935.01.07-01.18', expanded:false,
          minorCount:2, relToNext:'使能',
          outRels:[{id:'CZ-06',name:'四渡赤水',type:'使能'}],
          inRels:[{id:'CZ-04',name:'通道转兵',type:'顺承'}],
          minorEvents:[
            { eventId:'CZ-011', name:'召开遵义会议纠正左倾错误', time:'1935.01.15-17' },
            { eventId:'CZ-012', name:'离开遵义北上', time:'1935.01.18' },
          ]
        },
        { eventId:'CZ-06', name:'四渡赤水', timeSpan:'1935.01-05', expanded:false,
          minorCount:4, relToNext:'顺承',
          outRels:[{id:'CZ-07',name:'巧渡金沙江',type:'顺承'}],
          inRels:[{id:'CZ-05',name:'遵义会议',type:'使能'}],
          minorEvents:[
            { eventId:'CZ-013', name:'一渡赤水，进入川南', time:'1935.01.29' },
            { eventId:'CZ-014', name:'二渡赤水，再占遵义', time:'1935.02.28' },
            { eventId:'CZ-015', name:'三渡赤水，向川南佯动', time:'1935.03.16' },
            { eventId:'CZ-016', name:'四渡赤水，南渡乌江', time:'1935.03.21' },
          ]
        },
      ]
      if (this.majorEvents.length > 0) {
        this.selectMajor(this.majorEvents[0])
      }
    },

    selectMajor(event) {
      this.activeId = event.eventId
      this.selectedEvent = event
      this.selectedMinor = null
      this.activeMinorId = null
    },

    async selectMinor(minor) {
      this.selectedMinor = await this.loadMinorDetail(minor.eventId, minor)
      this.activeMinorId = minor.eventId
    },

    toggleExpand(event) {
      event.expanded = !event.expanded
    },

    quickSelect(id) {
      const ev = this.majorEvents.find(e => e.eventId === id)
      if (ev) this.selectMajor(ev)
    },

    quickJump(id) {
      const ev = this.majorEvents.find(e => e.eventId === id)
      if (ev) {
        this.selectMajor(ev)
        // 滚动到该节点
        this.$nextTick(() => {
          const el = document.querySelector(`[data-id="${id}"]`)
          if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' })
        })
      }
    },

    gotoGraph(eventId) {
      this.$router.push({ path:'/longmarch', query:{ focus: eventId } })
    },

    resetView() {
      this.majorEvents.forEach(e => e.expanded = false)
      this.selectedEvent = null
      this.selectedMinor = null
      this.activeId = null
    },

    getRelColor(type) {
      return REL_COLOR[type] || '#8A8A7A'
    },
  }
}
</script>

<style scoped>
/* ── 页面容器 ── */
.elv-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 56px);
  background: linear-gradient(180deg, #FDF4E7 0%, #F5E8D0 100%);
  overflow: hidden;
}

/* ── 顶部栏 ── */
.elv-topbar {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 10px 24px;
  background: rgba(255,248,235,0.95);
  border-bottom: 1px solid rgba(200,134,10,0.25);
  backdrop-filter: blur(8px);
  flex-shrink: 0;
  flex-wrap: wrap;
  box-shadow: 0 2px 8px rgba(192,40,26,0.08);
}
.elv-title-group { display: flex; align-items: center; gap: 10px; }
.elv-star  { color: #D4940A; font-size: 20px; }
.elv-title { font-size: 18px; font-weight: 700; color: #C0281A; font-family: "Microsoft YaHei", sans-serif; }
.elv-sep   { color: #C0A070; font-size: 16px; }
.elv-sub   { font-size: 13px; color: #8A6A50; }

.elv-badges { display: flex; gap: 10px; margin-left: auto; }
.badge {
  font-size: 12px; padding: 4px 12px; border-radius: 14px;
  font-weight: 500; border: 0.5px solid;
}
.badge.red    { color: #C0281A; border-color: #C0281A; background: rgba(192,40,26,0.08); }
.badge.orange { color: #D4940A; border-color: #D4940A; background: rgba(212,148,10,0.08); }
.badge.blue   { color: #1A6EB5; border-color: #1A6EB5; background: rgba(26,110,181,0.08); }

.elv-actions { display: flex; gap: 8px; }
.btn-reset {
  padding: 6px 14px; border-radius: 6px;
  border: 0.5px solid rgba(200,134,10,0.3);
  background: transparent; color: #8A6A50;
  font-size: 12px; cursor: pointer; transition: all 0.15s;
}
.btn-reset:hover { border-color: #C0281A; color: #C0281A; }
.btn-sort {
  padding: 6px 14px; border-radius: 6px;
  border: 0.5px solid rgba(200,134,10,0.3);
  background: transparent; color: #8A6A50;
  font-size: 12px; cursor: pointer; transition: all 0.15s;
}
.btn-sort.active { background: #C0281A; border-color: #C0281A; color: #fff; }

/* ── 主体布局 ── */
.elv-body {
  flex: 1;
  min-height: 0;
  display: flex;
  overflow: hidden;
}

/* ── 左侧时间轴 ── */
.elv-timeline-panel {
  width: 420px;
  flex-shrink: 0;
  overflow-y: auto;
  padding: 24px 20px 40px 28px;
  border-right: 1px solid rgba(200,134,10,0.2);
  position: relative;
}
.elv-timeline-panel::-webkit-scrollbar { width: 4px; }
.elv-timeline-panel::-webkit-scrollbar-thumb {
  background: rgba(200,134,10,0.2); border-radius: 2px;
}

/* 加载/空状态 */
.elv-loading, .elv-empty {
  position: absolute; inset: 0;
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  gap: 12px; color: #A86040;
}
.loading-ring {
  width: 36px; height: 36px;
  border: 2.5px solid rgba(200,134,10,0.2);
  border-top-color: #C0281A;
  border-radius: 50%;
  animation: spin 0.85s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }
.empty-icon { font-size: 48px; opacity: 0.5; }
.empty-text { font-size: 15px; color: #A86040; font-weight: 500; }
.btn-retry {
  padding: 7px 20px; background: #C0281A; border: none;
  color: #fff; border-radius: 6px; font-size: 13px; cursor: pointer;
}

/* 时间轴主体 */
.timeline-wrap { position: relative; }
/* 主轴线 */
.tl-main-line {
  position: absolute;
  left: 20px; top: 12px;
  width: 2px;
  bottom: 0;
  background: linear-gradient(180deg, #C0281A, #D4940A, #C0281A);
  border-radius: 1px;
}

/* 大事件容器 */
.tl-major-item {
  position: relative;
  display: flex;
  gap: 16px;
  margin-bottom: 4px;
  padding-bottom: 8px;
}

/* 节点圆点列 */
.tl-dot-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex-shrink: 0;
  width: 42px;
}
.tl-dot {
  width: 42px; height: 42px;
  border-radius: 50%;
  background: #C0281A;
  border: 2.5px solid #D4940A;
  display: flex; align-items: center; justify-content: center;
  cursor: pointer;
  box-shadow: 0 0 12px rgba(192,40,26,0.4);
  transition: all 0.2s;
  z-index: 1;
  flex-shrink: 0;
}
.tl-dot:hover { transform: scale(1.1); box-shadow: 0 0 20px rgba(192,40,26,0.6); }
.tl-major-item.active .tl-dot {
  background: #D4940A;
  box-shadow: 0 0 20px rgba(212,148,10,0.7);
  border-color: #C0281A;
}
.dot-index { color: #FFD700; font-size: 14px; font-weight: 800; font-family: Arial Black; }

/* 关系标签（轴线上两节点之间） */
.tl-rel-tag {
  font-size: 11px; font-weight: 600;
  padding: 2px 7px; border-radius: 8px; border: 0.5px solid;
  background: rgba(255,248,235,0.9);
  margin-top: 6px;
  white-space: nowrap;
}

/* 大事件卡片 */
.tl-major-card {
  flex: 1;
  background: rgba(255,255,255,0.85);
  border: 0.5px solid rgba(200,134,10,0.2);
  border-radius: 10px;
  padding: 12px 14px;
  cursor: pointer;
  transition: all 0.2s;
  backdrop-filter: blur(4px);
  margin-top: 4px;
  margin-bottom: 20px;  /* 为关系标签留空间 */
}
.tl-major-card:hover {
  border-color: rgba(192,40,26,0.4);
  box-shadow: 0 4px 16px rgba(192,40,26,0.1);
  transform: translateX(2px);
}
.tl-major-item.active .tl-major-card {
  border-color: #C0281A;
  background: rgba(255,245,230,0.95);
  box-shadow: 0 4px 20px rgba(192,40,26,0.15);
}

.mc-header {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 4px;
}
.mc-date { font-size: 11px; color: #A86040; }
.mc-expand-btn {
  font-size: 11px; color: #C0281A; cursor: pointer;
  transition: color 0.15s;
  white-space: nowrap;
}
.mc-expand-btn:hover { color: #D4940A; }
.mc-count { color: #A86040; }
.mc-name {
  font-size: 14px; font-weight: 700; color: #3A1508;
  font-family: "Microsoft YaHei", sans-serif;
  line-height: 1.4;
}

/* 小事件列表 */
.minor-list { margin-top: 10px; display: flex; flex-direction: column; gap: 2px; }
.minor-item {
  display: flex; align-items: flex-start; gap: 8px;
  padding: 6px 8px; border-radius: 6px;
  cursor: pointer; transition: all 0.15s;
}
.minor-item:hover { background: rgba(192,40,26,0.06); }
.minor-item.active { background: rgba(192,40,26,0.1); }
.mi-dot {
  width: 7px; height: 7px; border-radius: 50%;
  background: #D4940A; flex-shrink: 0; margin-top: 5px;
}
.mi-name { font-size: 12px; color: #3A1508; line-height: 1.4; font-weight: 500; }
.mi-time { font-size: 10px; color: #A86040; margin-top: 1px; }

/* 展开动画 */
.expand-list-enter-active { transition: all 0.28s ease; }
.expand-list-enter { opacity: 0; transform: translateY(-8px); }

/* ── 右侧详情 ── */
.elv-detail-panel {
  flex: 1;
  overflow-y: auto;
  padding: 28px 32px;
}
.elv-detail-panel::-webkit-scrollbar { width: 4px; }
.elv-detail-panel::-webkit-scrollbar-thumb {
  background: rgba(200,134,10,0.2); border-radius: 2px;
}

/* 占位状态 */
.detail-placeholder {
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  height: 100%; gap: 12px; color: #A86040;
}
.ph-icon { font-size: 56px; opacity: 0.5; }
.ph-text { font-size: 17px; color: #8A6A50; font-weight: 500; }
.ph-sub  { font-size: 13px; color: #C0A070; }
.ph-hints {
  display: flex; flex-wrap: wrap; gap: 8px; justify-content: center;
  margin-top: 16px;
}
.hint-item {
  display: flex; align-items: center; gap: 6px;
  padding: 7px 14px;
  background: rgba(255,255,255,0.8);
  border: 0.5px solid rgba(200,134,10,0.25);
  border-radius: 8px; cursor: pointer;
  font-size: 13px; color: #5A3A20;
  transition: all 0.15s;
}
.hint-item:hover { border-color: #C0281A; color: #C0281A; background: #fff; }
.hint-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }

/* 详情内容 */
.detail-content { }
.dc-badge {
  display: inline-block; font-size: 11px; padding: 2px 10px;
  border-radius: 12px; font-weight: 500; margin-bottom: 10px;
}
.major-badge { background: rgba(192,40,26,0.1); color: #C0281A; border: 0.5px solid #C0281A; }
.minor-badge { background: rgba(212,148,10,0.1); color: #D4940A; border: 0.5px solid #D4940A; }

.dc-name {
  font-size: 24px; font-weight: 700; color: #3A1508;
  font-family: "Microsoft YaHei", sans-serif;
  margin-bottom: 10px; line-height: 1.3;
}
.dc-meta-row { display: flex; gap: 16px; flex-wrap: wrap; margin-bottom: 5px; }
.dc-meta { font-size: 13px; color: #A86040; }

.dc-section-title {
  display: flex; align-items: center; gap: 7px;
  font-size: 14px; font-weight: 600; color: #C0281A;
  border-left: 3px solid #D4940A; padding-left: 9px;
  margin: 20px 0 10px;
}
.dcs-icon { font-size: 14px; }

/* 关系列表 */
.dc-rel-list { display: flex; flex-direction: column; gap: 6px; }
.rel-group { background: rgba(255,255,255,0.7); border-radius: 8px; padding: 12px; border: 0.5px solid rgba(200,134,10,0.15); margin-bottom: 8px; }
.rg-label  { font-size: 11px; font-weight: 600; margin-bottom: 8px; padding: 2px 8px; border-radius: 8px; display: inline-block; }
.rg-label.inbound  { color: #1A6EB5; background: rgba(26,110,181,0.08); }
.rg-label.outbound { color: #C0281A; background: rgba(192,40,26,0.08); }
.rg-item {
  display: flex; align-items: center; gap: 10px;
  padding: 7px 0; border-bottom: 0.5px solid rgba(200,134,10,0.1);
}
.rg-item:last-child { border-bottom: none; }
.rg-rel-type {
  font-size: 11px; font-weight: 600; padding: 2px 9px;
  border-radius: 10px; border: 0.5px solid;
  white-space: nowrap; flex-shrink: 0;
}
.rg-name {
  font-size: 13px; color: #3A1508; cursor: pointer;
  transition: color 0.15s; font-weight: 500;
}
.rg-name:hover { color: #C0281A; }

/* 小事件网格 */
.dc-minor-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 10px;
}
.dmg-item {
  background: rgba(255,255,255,0.85);
  border: 0.5px solid rgba(200,134,10,0.2);
  border-radius: 8px; padding: 10px 12px;
  cursor: pointer; transition: all 0.15s;
}
.dmg-item:hover {
  border-color: #C0281A;
  background: #fff;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(192,40,26,0.1);
}
.dmi-name { font-size: 13px; font-weight: 600; color: #3A1508; margin-bottom: 3px; line-height: 1.4; }
.dmi-time { font-size: 11px; color: #A86040; }

/* 跳转按钮 */
.btn-goto-graph {
  margin-top: 20px;
  padding: 10px 24px;
  background: linear-gradient(135deg, #C0281A, #96201A);
  border: none; color: #fff; border-radius: 8px;
  font-size: 13px; font-weight: 600; cursor: pointer;
  transition: all 0.15s;
}
.btn-goto-graph:hover {
  box-shadow: 0 4px 16px rgba(192,40,26,0.3);
  transform: translateY(-1px);
}

.btn-back {
  background: transparent; border: 0.5px solid rgba(200,134,10,0.3);
  color: #A86040; padding: 5px 14px; border-radius: 6px;
  font-size: 12px; cursor: pointer; margin-bottom: 14px;
  transition: all 0.15s; display: block;
}
.btn-back:hover { border-color: #C0281A; color: #C0281A; }

.dc-content-box { margin-top: 10px; }
.dc-content-text {
  font-size: 13px; color: #5A3A20; line-height: 1.8;
  background: rgba(255,255,255,0.7);
  border-radius: 6px; padding: 12px 14px;
  border-left: 3px solid rgba(192,40,26,0.3);
}
</style>
