<template>
  <div class="rec-container">
    <div class="rec-search-bar">
      <el-input
        v-model="searchText"
        placeholder="🔍 搜索长征事件，如：遵义会议、湘江战役、四渡赤水…"
        class="rec-search-input"
        @input="searchEvents"
        clearable
      />
    </div>

    <div class="rec-main">
      <div class="rec-content">
        <div v-if="searchText && searchResults.length > 0">
          <div class="rec-section-title">🔍 搜索结果（{{ searchResults.length }}）</div>
          <div class="event-card-grid">
            <div v-for="e in searchResults" :key="e.eventId" class="event-card" @click="selectEvent(e)">
              <div class="event-card-type" :class="e.label==='MajorEvent'?'type-major':'type-minor'">
                {{ e.label==='MajorEvent' ? '大事件' : '小事件' }}
              </div>
              <div class="event-card-name">{{ e.name }}</div>
              <div class="event-card-time" v-if="e.time||e.timeSpan">{{ e.time||e.timeSpan }}</div>
            </div>
          </div>
        </div>
        <div v-else-if="searchText && searchResults.length === 0" class="empty-state">
          <div class="empty-title">未找到匹配结果</div>
          <div class="empty-desc">请尝试更换关键词或从历史标签中选择其它事件。</div>
        </div>

        <div v-if="selectedEvent">
          <div class="selected-event-banner">
            <div class="sel-label">当前事件</div>
            <div class="sel-name">{{ selectedEvent.name }}</div>
            <div class="sel-meta" v-if="selectedEvent.time||selectedEvent.timeSpan">
              ⏱ {{ selectedEvent.time||selectedEvent.timeSpan }}
            </div>
          </div>

          <div v-for="relGroup in recommendations" :key="relGroup.type">
            <div class="rec-section-title" :style="{borderLeftColor: relGroup.color}">
              <span class="rel-dot" :style="{background:relGroup.color}"></span>
              {{ relGroup.label }}推荐
              <span class="rel-desc">{{ relGroup.desc }}</span>
            </div>
            <div class="event-card-grid" v-if="relGroup.events.length">
              <div
                v-for="e in relGroup.events"
                :key="e.eventId"
                class="event-card rec-card"
                :style="{'--rel-color': relGroup.color}"
                @click="selectEvent(e)"
              >
                <div class="event-card-rel-badge" :style="{background:`${relGroup.color}22`,color:relGroup.color,border:`0.5px solid ${relGroup.color}`}">
                  {{ relGroup.relLabel }}
                </div>
                <div class="event-card-name">{{ e.name }}</div>
                <div class="event-card-time" v-if="e.time||e.timeSpan">{{ e.time||e.timeSpan }}</div>
                <div class="event-card-location" v-if="e.location">📍 {{ e.location }}</div>
                <div class="event-card-action">点击了解 →</div>
              </div>
            </div>
            <div v-else class="no-rec">暂无{{ relGroup.label }}关系的相关事件</div>
          </div>
        </div>

        <div v-if="!selectedEvent && !searchText">
          <div class="rec-intro">
            <div class="intro-section">
              <div class="intro-title">🧭 如何使用学习推荐</div>
              <div class="intro-steps">
                <div class="intro-step">
                  <span class="step-num">1</span>
                  <span class="step-text">在上方搜索框输入长征事件名称，或点击下方热门事件</span>
                </div>
                <div class="intro-step">
                  <span class="step-num">2</span>
                  <span class="step-text">系统基于事理图谱，自动推荐顺承、因果、使能三类关联事件</span>
                </div>
                <div class="intro-step">
                  <span class="step-num">3</span>
                  <span class="step-text">点击推荐卡片可切换当前事件，沿事理链路持续深入探索</span>
                </div>
              </div>
            </div>

            <div class="rel-visual-intro">
              <div class="rvi-item follows">
                <div class="rvi-arrow">→</div>
                <div class="rvi-label">顺承推荐</div>
                <div class="rvi-desc">时序上紧接着发生的下一个历史事件</div>
              </div>
              <div class="rvi-item causes">
                <div class="rvi-arrow">⚡</div>
                <div class="rvi-label">因果推荐</div>
                <div class="rvi-desc">由当前事件直接导致发生的历史后果</div>
              </div>
              <div class="rvi-item enables">
                <div class="rvi-arrow">✨</div>
                <div class="rvi-label">使能推荐</div>
                <div class="rvi-desc">被当前事件创造了条件的后续重大事件</div>
              </div>
            </div>

            <div class="rec-section-title">🔥 长征关键事件</div>
          </div>
          <div class="event-card-grid">
            <div v-for="e in hotEvents" :key="e.eventId" class="event-card hot-card" @click="selectEvent(e)">
              <div class="event-card-type type-major">大事件</div>
              <div class="event-card-name">{{ e.name }}</div>
              <div class="event-card-time">{{ e.timeSpan }}</div>
              <div class="event-card-desc" v-if="e.desc">{{ e.desc }}</div>
              <div class="hot-tag">⭐ 热门</div>
            </div>
          </div>
        </div>
      </div>

      <div class="rec-right">
        <div class="right-section">
          <div class="section-title">🧭 推荐逻辑</div>
          <div class="logic-card">
            <div class="logic-item" v-for="rel in relTypes" :key="rel.type">
              <div class="logic-dot" :style="{background:rel.color}"></div>
              <div>
                <div class="logic-name" :style="{color:rel.color}">{{ rel.label }}</div>
                <div class="logic-desc">{{ rel.desc }}</div>
              </div>
            </div>
          </div>
        </div>

        <div class="right-section">
          <div class="section-title">📚 事件类型</div>
          <div class="type-legend">
            <div class="type-item">
              <span class="type-dot-major"></span>
              <div>
                <div class="type-name">大事件（MajorEvent）</div>
                <div class="type-desc">长征的主要历史阶段，如湘江战役、遵义会议</div>
              </div>
            </div>
            <div class="type-item">
              <span class="type-dot-minor"></span>
              <div>
                <div class="type-name">小事件（MinorEvent）</div>
                <div class="type-desc">具体的历史行动与决策，是大事件的组成部分</div>
              </div>
            </div>
          </div>
        </div>

        <div class="right-section">
          <div class="section-title">🏷 历史标签</div>
          <div class="tag-cloud">
            <span
              v-for="tag in historyTags"
              :key="tag.name"
              class="history-tag"
              :style="{fontSize: `${tag.size}px`}"
              @click="searchText=tag.name; searchEvents()"
            >
              {{ tag.name }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import dataServerIp from '../../assets/js/dataserverip'

const api = axios.create({
  baseURL: dataServerIp.dataServerIp,
  timeout: 10000
})

export default {
  name: 'RecommendPage',
  data() {
    return {
      searchText: '',
      searchResults: [],
      selectedEvent: null,
      recommendations: [],
      hotEvents: [],
      relTypes: [
        { type:'FOLLOWS',  color:'#1A6EB5', label:'顺承', relLabel:'→ 顺承', desc:'推荐时序上紧接着发生的事件' },
        { type:'CAUSES',   color:'#C0281A', label:'因果', relLabel:'→ 因果', desc:'推荐此事件导致的历史后果' },
        { type:'ENABLES',  color:'#1A8050', label:'使能', relLabel:'→ 使能', desc:'推荐被此事件创造条件的事件' }
      ],
      historyTags: [
        {name:'长征',size:18}, {name:'遵义会议',size:16}, {name:'湘江战役',size:15},
        {name:'四渡赤水',size:16}, {name:'飞夺泸定桥',size:14}, {name:'过草地',size:14},
        {name:'翻雪山',size:13}, {name:'会宁会师',size:15}, {name:'毛泽东',size:14},
        {name:'朱德',size:13}, {name:'周恩来',size:13}, {name:'红军',size:16}
      ]
    }
  },
  async mounted() {
    try {
      const res = await api.get('/api/events/major')
      this.hotEvents = (res.data || []).slice(0, 6)
    } catch (e) {
      console.error('加载热门事件失败:', e)
      this.hotEvents = []
    }
  },
  methods: {
    async searchEvents() {
      if (!this.searchText) { this.searchResults = []; return }
      try {
        const res = await api.get('/api/events/search', { params: { q: this.searchText } })
        this.searchResults = res.data || []
      } catch (e) {
        console.error('搜索事件失败:', e)
        this.searchResults = []
      }
    },
    async selectEvent(event) {
      this.selectedEvent = event
      this.searchText = ''
      this.searchResults = []
      try {
        const res = await api.get(`/api/recommend/${event.eventId}`)
        this.recommendations = res.data || []
      } catch (e) {
        console.error('加载推荐失败:', e)
        this.recommendations = []
      }
    }
  }
}
</script>

<style lang="scss" scoped>
/* ── 容器：暖色亮色背景 ── */
.rec-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--bg-main);
}

/* ── 搜索栏 ── */
.rec-search-bar {
  padding: 16px 24px;
  flex-shrink: 0;
  background: var(--glass-bg);
  border-bottom: 1px solid var(--border-gold);
  backdrop-filter: blur(8px);
  box-shadow: 0 2px 8px var(--primary-glow);
}

.rec-search-input >>> .el-input__inner {
  background: var(--bg-card) !important;
  border: 0.5px solid var(--border-light) !important;
  border-radius: 10px !important;
  color: var(--text-primary) !important;
  height: 46px !important;
  font-size: 14px !important;
  padding-left: 42px !important;
  transition: border-color 0.2s !important;
  box-shadow: inset 0 1px 3px rgba(200,134,10,0.06) !important;
}

.rec-search-input >>> .el-input__inner:focus {
  border-color: var(--border-gold) !important;
  box-shadow: 0 0 0 2px rgba(200,134,10,0.12) !important;
}

/* ── 主体区 ── */
.rec-main {
  display: flex;
  flex: 1;
  overflow: hidden;
}

.rec-content {
  flex: 1;
  padding: 20px 24px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 20px;
  min-width: 0;
  background: linear-gradient(180deg, #F9EDD8 0%, #FDF4E7 100%);
}

.rec-content::-webkit-scrollbar { width: 4px; }
.rec-content::-webkit-scrollbar-thumb { background: var(--border-light); border-radius: 2px; }

/* ── 节标题 ── */
.rec-section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: var(--primary);
  border-left: 3px solid var(--gold-mid);
  padding-left: 10px;
  margin-bottom: 12px;
}

.rel-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.rel-desc {
  font-size: 11px;
  color: var(--text-muted);
  font-weight: 400;
}

/* ── 事件卡片网格 ── */
.event-card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 12px;
}

.event-card {
  background: var(--bg-card);
  border: 0.5px solid var(--border-card);
  border-radius: 10px;
  padding: 14px 15px;
  cursor: pointer;
  transition: all 0.18s;
  position: relative;
  overflow: hidden;
  box-shadow: 0 1px 4px rgba(200,134,10,0.08);
}

.event-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 3px;
  height: 100%;
  background: var(--primary);
  opacity: 0;
  transition: opacity 0.18s;
}

.event-card:hover::before {
  opacity: 1;
}

.event-card:hover {
  border-color: var(--border-gold);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(192,40,26,0.12);
  background: var(--bg-card-warm);
}

.rec-card::before {
  background: var(--rc, var(--primary));
}

/* ── 事件类型标记 ── */
.event-card-type {
  font-size: 10px;
  padding: 2px 9px;
  border-radius: 10px;
  display: inline-block;
  margin-bottom: 8px;
  font-weight: 500;
}

.type-major {
  background: var(--primary-bg);
  color: var(--primary);
  border: 0.5px solid var(--border-red);
}

.type-minor {
  background: var(--gold-bg);
  color: var(--gold);
  border: 0.5px solid var(--border-gold);
}

.event-card-rel-badge {
  font-size: 10px;
  padding: 2px 9px;
  border-radius: 10px;
  display: inline-block;
  margin-bottom: 8px;
  font-weight: 500;
}

/* ── 卡片文本 ── */
.event-card-name {
  font-size: 13px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 4px;
  line-height: 1.4;
  font-family: "Source Han Serif CN", serif;
}

.event-card-time {
  font-size: 11px;
  color: var(--text-muted);
}
.event-card-desc {
  font-size: 11px;
  color: var(--text-secondary);
  margin-top: 8px;
  line-height: 1.55;
}

.event-card-location {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 2px;
}

.event-card-action {
  font-size: 11px;
  color: var(--primary);
  margin-top: 8px;
  opacity: 0;
  transition: opacity 0.15s;
}

.event-card:hover .event-card-action {
  opacity: 1;
}

.hot-card {
  border-color: var(--border-gold);
}

.hot-tag {
  position: absolute;
  top: 8px;
  right: 8px;
  font-size: 10px;
  color: var(--gold-mid);
}

/* ── 当前事件Banner ── */
.selected-event-banner {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
  background: linear-gradient(135deg, rgba(192,40,26,0.08), rgba(249,237,216,0.9));
  border: 0.5px solid var(--border-red);
  border-left: 4px solid var(--primary);
  border-radius: 10px;
  padding: 14px 18px;
  backdrop-filter: blur(4px);
  box-shadow: 0 2px 12px var(--primary-glow);
}

.sel-label {
  font-size: 11px;
  color: var(--text-muted);
  white-space: nowrap;
}

.sel-name {
  font-size: 18px;
  font-weight: 700;
  color: var(--primary);
  font-family: "Source Han Serif CN", serif;
}

.sel-meta {
  font-size: 12px;
  color: var(--text-tertiary);
  margin-top: 4px;
}

.no-rec {
  font-size: 12px;
  color: var(--text-muted);
  padding: 8px 0;
}

/* ── 右侧面板 ── */
.rec-right {
  width: 280px;
  flex-shrink: 0;
  background: var(--glass-bg);
  backdrop-filter: blur(8px);
  border-left: 1px solid var(--border-gold);
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  box-shadow: -2px 0 12px rgba(200,134,10,0.06);
}

.rec-right::-webkit-scrollbar { width: 4px; }
.rec-right::-webkit-scrollbar-thumb { background: var(--border-light); border-radius: 2px; }

.section-title {
  border-left: 3px solid var(--gold-mid);
  padding-left: 10px;
  color: var(--primary);
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 10px;
}

/* ── 推荐逻辑卡片 ── */
.logic-card {
  background: var(--bg-card-warm);
  border-radius: 8px;
  padding: 12px;
  border: 0.5px solid var(--border-light);
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.logic-item {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.logic-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
  margin-top: 4px;
}

.logic-name {
  font-size: 12px;
  font-weight: 600;
}

.logic-desc {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 2px;
  line-height: 1.5;
}

/* ── 事件类型图例 ── */
.type-legend {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 30px 16px;
  background: rgba(255,255,255,0.88);
  border: 0.5px dashed rgba(200,134,10,0.25);
  border-radius: 14px;
  color: var(--text-tertiary);
  margin-bottom: 16px;
}
.empty-title {
  font-size: 15px;
  color: var(--primary);
  font-weight: 700;
  margin-bottom: 8px;
}
.empty-desc {
  font-size: 12px;
  line-height: 1.7;
  text-align: center;
  max-width: 320px;
}

.rec-intro {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-bottom: 20px;
}
.intro-section {
  background: rgba(255,255,255,0.8);
  border-radius: 12px;
  padding: 18px 20px;
  border: 0.5px solid rgba(200,134,10,0.15);
}
.intro-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--primary);
  margin-bottom: 14px;
}
.intro-steps {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.intro-step {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}
.step-num {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: var(--primary);
  color: #fff;
  font-size: 12px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.step-text {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
}
.rel-visual-intro {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}
.rvi-item {
  background: rgba(255,255,255,0.86);
  border-radius: 10px;
  padding: 16px 12px;
  text-align: center;
  border-left: 4px solid;
}
.rvi-item.follows { border-color: #1A6EB5; }
.rvi-item.causes  { border-color: #C0281A; }
.rvi-item.enables { border-color: #1A8050; }
.rvi-arrow { font-size: 24px; margin-bottom: 6px; }
.rvi-label { font-size: 13px; font-weight: 600; color: var(--text-primary); margin-bottom: 4px; }
.rvi-desc  { font-size: 11px; color: var(--text-muted); line-height: 1.5; }

.type-item {
  display: flex;
  gap: 8px;
  align-items: flex-start;
}

.type-dot-major {
  width: 11px;
  height: 11px;
  border-radius: 50%;
  background: var(--primary);
  flex-shrink: 0;
  margin-top: 3px;
  border: 2px solid var(--gold-mid);
}

.type-dot-minor {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--gold-mid);
  flex-shrink: 0;
  margin-top: 5px;
  border: 1.5px solid var(--primary);
}

.type-name {
  font-size: 12px;
  color: var(--primary);
  font-weight: 600;
}

.type-desc {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 2px;
  line-height: 1.5;
}

/* ── 标签云 ── */
.tag-cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  line-height: 1.7;
}

.history-tag {
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.15s;
  font-family: "Source Han Serif CN", serif;
  user-select: none;
}

.history-tag:hover {
  color: var(--primary);
}

/* ── 响应式 ── */
@media (max-width: 1200px) {
  .rec-main {
    flex-direction: column;
  }
  .rec-right {
    width: 100%;
    border-left: none;
    border-top: 0.5px solid var(--border-gold);
  }
}
</style>
