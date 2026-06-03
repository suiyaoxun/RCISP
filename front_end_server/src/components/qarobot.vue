<template>
  <div class="qa-container">
    <div class="qa-left">
      <div class="qa-header">
        <div class="qa-avatar">
          <div class="avatar-dot">🔴</div>
        </div>
        <div>
          <div class="qa-title">红色文化智能问答</div>
          <div class="qa-subtitle">基于事理图谱的历史推理问答系统</div>
        </div>
        <div class="qa-mode-switch">
          <button :class="['mode-btn', qaMode==='fast'?'active':'']" @click="qaMode='fast'">快速查询</button>
          <button :class="['mode-btn', qaMode==='reason'?'active':'']" @click="qaMode='reason'">推理问答</button>
        </div>
      </div>

      <div class="qa-messages" ref="msgBox">
        <div class="msg-welcome" v-if="messages.length === 0">
          <div class="welcome-icon">⭐</div>
          <div class="welcome-text">您好！我是红色文化智能问答助手</div>
          <div class="welcome-sub">我能基于长征事理图谱回答历史推理问题</div>
          <div class="quick-questions">
            <div class="q-label">试试问我：</div>
            <button class="quick-q" v-for="q in quickQuestions" :key="q" @click="sendQuick(q)">{{ q }}</button>
          </div>
        </div>

        <div v-for="(msg, i) in messages" :key="i" :class="['msg-item', msg.role]">
          <template v-if="msg.role==='user'">
            <div class="msg-bubble user-bubble">{{ msg.content }}</div>
          </template>
          <template v-else>
            <div class="msg-assistant">
              <div class="assistant-icon">🔴</div>
              <div class="msg-content-wrapper">
                <div class="msg-bubble assistant-bubble">
                  <div v-if="msg.loading" class="typing-dots">
                    <span></span><span></span><span></span>
                  </div>
                  <div v-else class="answer-text" v-html="formatAnswer(msg.content)"></div>
                </div>

                <div class="reasoning-path" v-if="msg.path && msg.path.length > 0">
                  <div class="path-label">📍 推理路径</div>
                  <div class="reasoning-path-vertical">
                    <div v-for="(step, si) in msg.path" :key="si" class="rpv-step-group">
                      <div class="rpv-node" @click="highlightNode(step.id)">
                        <span class="rpv-node-dot" :style="{background: getRelColor(step.relType)}"></span>
                        <span class="rpv-node-name">{{ step.name }}</span>
                        <span class="rpv-node-time" v-if="step.time">{{ step.time }}</span>
                      </div>
                      <div class="rpv-rel" v-if="si < msg.path.length - 1 && step.relType">
                        <div class="rpv-rel-line"></div>
                        <div class="rpv-rel-badge" :style="{color: getRelColor(step.relType), borderColor: getRelColor(step.relType)}">
                          {{ step.relLabel || step.relType }}
                        </div>
                        <div class="rpv-rel-arrow">↓</div>
                      </div>
                    </div>
                  </div>
                </div>

                <div class="msg-meta" v-if="!msg.loading">
                  <span class="meta-badge" v-if="msg.source==='graphrag'">📊 基于事理图谱推理</span>
                  <span class="meta-badge" v-else>🔍 快速检索</span>
                  <span class="meta-time">{{ msg.time }}</span>
                </div>
              </div>
            </div>
          </template>
        </div>
      </div>

      <div class="qa-input-area">
        <div class="input-hints" v-if="suggestions.length">
          <span class="hint-label">相关事件：</span>
          <span v-for="s in suggestions" :key="s" class="hint-tag" @click="insertHint(s)">{{ s }}</span>
        </div>
        <div class="input-row">
          <el-input
            v-model="inputText"
            placeholder="请输入问题，如：遵义会议为什么能够召开？湘江战役的影响是什么？"
            class="qa-input"
            @keyup.enter.native="sendMessage"
            @input="getSuggestions"
          />
          <button class="btn-send" @click="sendMessage" :disabled="loading">
            <span v-if="!loading">发 送</span>
            <span v-else>思考中…</span>
          </button>
        </div>
      </div>
    </div>

    <!-- ═══════════════════════ 右侧栏 ═══════════════════════ -->
    <div class="qa-right">

      <!-- 推理路径（推理问答模式下有结果时显示） -->
      <div class="right-section" v-if="qaMode === 'reason' && (pathSteps.length || relatedNodes.length)">
        <div class="section-title">🧠 推理路径</div>

        <!-- 路径链路（纵向） -->
        <div class="path-chain-v" v-if="pathSteps.length">
          <div class="rpv-step-group" v-for="(step, si) in pathSteps" :key="'ps-'+si">
            <div class="rpv-node" @click="highlightNode(step.id)">
              <span class="rpv-node-dot" :style="{background: getRelColor(step.relType)}"></span>
              <span class="rpv-node-name">{{ step.name }}</span>
              <span class="rpv-node-time" v-if="step.time">{{ step.time }}</span>
            </div>
            <div class="rpv-rel" v-if="si < pathSteps.length - 1 && step.relType">
              <div class="rpv-rel-line"></div>
              <div class="rpv-rel-badge" :style="{color: getRelColor(step.relType), borderColor: getRelColor(step.relType)}">
                {{ step.relLabel || step.relType }}
              </div>
              <div class="rpv-rel-arrow">↓</div>
            </div>
          </div>
        </div>

        <!-- 涉及节点 -->
        <div class="sub-section" v-if="relatedNodes.length">
          <div class="sub-label">涉及节点</div>
          <div class="node-tags">
            <span
              v-for="n in relatedNodes.slice(0, 10)" :key="n.eventId"
              :class="['node-tag', n.label === 'MajorEvent' ? 'tag-major' : 'tag-minor']"
              @click="jumpToGraph(n)"
            >{{ n.name }}</span>
          </div>
        </div>

        <!-- 节点关系连线 -->
        <div class="sub-section" v-if="relatedLinks.length">
          <div class="sub-label">节点关系</div>
          <div class="link-list">
            <div class="link-row" v-for="(lk, li) in relatedLinks.slice(0, 6)" :key="'lk-'+li">
              <span class="lr-name">{{ findNodeName(lk.source) }}</span>
              <span class="lr-rel" :style="{color: getRelColor(lk.type), borderColor: getRelColor(lk.type)}">{{ lk.label }}</span>
              <span class="lr-name">{{ findNodeName(lk.target) }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 相关事件节点（快速查询模式下显示） -->
      <div class="right-section" v-if="qaMode === 'fast' && relatedNodes.length">
        <div class="section-title">🗂 相关事件节点</div>
        <div class="node-type-legend">
          <span class="legend-dot-major"></span> 大事件
          <span class="legend-dot-minor"></span> 小事件
        </div>
        <div class="related-nodes">
          <div
            v-for="node in relatedNodes"
            :key="node.eventId"
            :class="['related-node-item', node.label==='MajorEvent'?'major':'minor']"
            @click="jumpToGraph(node)"
          >
            <div class="node-dot" :class="node.label==='MajorEvent'?'dot-major':'dot-minor'"></div>
            <div class="node-info">
              <div class="node-name">{{ node.name }}</div>
              <div class="node-time" v-if="node.time||node.timeSpan">{{ node.time||node.timeSpan }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 功能说明 -->
      <div class="right-section">
        <div class="section-title">📖 功能说明</div>
        <div class="feature-card">
          <div class="feature-item">
            <span class="feature-icon">🔍</span>
            <div>
              <div class="feature-name">快速查询</div>
              <div class="feature-desc">直接检索事件信息，适合查找具体史实</div>
            </div>
          </div>
          <div class="feature-item">
            <span class="feature-icon">🧠</span>
            <div>
              <div class="feature-name">推理问答</div>
              <div class="feature-desc">沿事理图谱链路推理，回答"为什么""然后怎样"</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 事理关系类型 -->
      <div class="right-section">
        <div class="section-title">🔗 事理关系类型</div>
        <div class="rel-type-list">
          <div class="rel-type-item" v-for="rel in relTypes" :key="rel.type">
            <span class="rel-type-dot" :style="{background:rel.color}"></span>
            <span class="rel-type-name" :style="{color:rel.color}">{{ rel.label }}</span>
            <span class="rel-type-desc">{{ rel.desc }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from '$ui/utils/axios'
import dataServerIp from '../assets/js/dataserverip'
axios.defaults.baseURL = dataServerIp.dataServerIp

export default {
  name: 'QAPage',
  data() {
    return {
      inputText: '',
      messages: [],
      loading: false,
      qaMode: 'reason',
      suggestions: [],
      relatedNodes: [],
      relatedLinks: [],
      pathSteps: [],
      quickQuestions: [
        '遵义会议为什么能够召开？',
        '湘江战役对长征有什么影响？',
        '四渡赤水之后发生了什么？',
        '毛泽东参与了哪些关键事件？'
      ],
      relTypes: [
        { type:'FOLLOWS',  color:'#1A6EB5', label:'顺承', desc:'事件的时序演进' },
        { type:'CAUSES',   color:'#C0281A', label:'因果', desc:'事件A导致事件B' },
        { type:'ENABLES',  color:'#1A8050', label:'使能', desc:'事件A创造事件B的条件' },
        { type:'CONTAINS', color:'#8A8A7A', label:'包含', desc:'大事件包含小事件' }
      ]
    }
  },
  methods: {
    async sendMessage() {
      if (!this.inputText.trim() || this.loading) return
      const question = this.inputText.trim()
      this.inputText = ''
      this.suggestions = []

      this.messages.push({ role: 'user', content: question })
      const loadingMsg = { role: 'assistant', content: '', loading: true, path: [], time: '' }
      this.messages.push(loadingMsg)
      this.loading = true
      this.$nextTick(() => this.scrollToBottom())

      try {
        const res = await axios.post('/api/qa', { question, mode: this.qaMode })
        const idx = this.messages.length - 1
        const answer = res.data.answer && res.data.answer.trim()
          ? res.data.answer
          : '当前知识库中未检索到匹配答案，请尝试更换问法或切换快速查询模式。'
        this.messages[idx] = {
          role: 'assistant',
          content: answer,
          path: res.data.path || [],
          source: res.data.source || 'search',
          loading: false,
          time: new Date().toLocaleTimeString('zh-CN', { hour:'2-digit', minute:'2-digit' })
        }
        this.relatedNodes = res.data.relatedNodes || []
        this.relatedLinks = res.data.relatedLinks || []
        this.pathSteps = res.data.path || []
      } catch (e) {
        const idx = this.messages.length - 1
        this.messages[idx] = {
          role: 'assistant',
          content: '抱歉，查询出现异常，请稍后重试。',
          path: [],
          loading: false,
          time: new Date().toLocaleTimeString('zh-CN', { hour:'2-digit', minute:'2-digit' })
        }
      }

      this.loading = false
      this.$nextTick(() => this.scrollToBottom())
    },
    sendQuick(q) { this.inputText = q; this.sendMessage() },
    scrollToBottom() {
      const box = this.$refs.msgBox
      if (box) box.scrollTop = box.scrollHeight
    },
    formatAnswer(text) {
      if (!text) return ''
      return String(text)
        .replace(/\n/g, '<br>')
        .replace(/【(.+?)】/g, '<strong style="color:#F1C40F">【$1】</strong>')
    },
    getRelColor(type) {
      const m = { FOLLOWS:'#3498DB', CAUSES:'#E74C3C', ENABLES:'#27AE60', CONTAINS:'#7F8C8D' }
      return m[type] || '#7F8C8D'
    },
    async getSuggestions() {
      if (this.inputText.length < 2) { this.suggestions = []; return }
      try {
        const res = await axios.get('/api/events/search', { params: { q: this.inputText, limit: 5 } })
        this.suggestions = (res.data || []).map(n => n.name)
      } catch (e) {
        this.suggestions = []
      }
    },
    insertHint(s) { this.inputText += s },
    jumpToGraph(node) { this.$router.push({ path: '/2', query: { highlight: node.eventId } }) },
    highlightNode(id) { this.$router.push({ path: '/2', query: { highlight: id } }) },
    findNodeName(id) {
      const found = this.relatedNodes.find(n => n.eventId === id)
      return found ? found.name : (id || '').substring(0, 18)
    }
  }
}
</script>

<style scoped>
.qa-container {
  display: flex;
  height: 100%;
  background: var(--bg-main);
  overflow: hidden;
}

/* ── 左侧问答区 ── */
.qa-left {
  flex: 1;
  display: flex;
  flex-direction: column;
  border-right: 1px solid var(--border-gold);
  min-width: 0;
}

/* ── 标题栏 ── */
.qa-header {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 24px;
  background: var(--glass-bg);
  border-bottom: 1px solid var(--border-gold);
  backdrop-filter: blur(8px);
  box-shadow: 0 2px 8px var(--primary-glow);
}

.qa-avatar {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  background: var(--bg-card);
  border: 0.5px solid var(--border-light);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.avatar-dot { font-size: 20px; }

.qa-title {
  color: var(--primary);
  font-size: 16px;
  font-weight: 700;
  font-family: "Source Han Serif CN", serif;
  letter-spacing: 0.02em;
}

.qa-subtitle {
  color: var(--text-muted);
  font-size: 12px;
  margin-top: 2px;
}

/* ── 模式切换 ── */
.qa-mode-switch {
  margin-left: auto;
  display: flex;
  gap: 4px;
}

.mode-btn {
  padding: 5px 14px;
  border-radius: 16px;
  border: 0.5px solid var(--border-light);
  background: transparent;
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.15s;
}

.mode-btn.active {
  background: var(--primary);
  border-color: var(--primary);
  color: #fff;
  box-shadow: 0 2px 8px var(--primary-glow);
}

/* ── 消息区 ── */
.qa-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  background: linear-gradient(180deg, #F9EDD8 0%, #FDF4E7 100%);
}

.qa-messages::-webkit-scrollbar { width: 4px; }
.qa-messages::-webkit-scrollbar-thumb { background: var(--border-light); border-radius: 2px; }

/* ── 欢迎区 ── */
.msg-welcome {
  text-align: center;
  padding: 48px 20px;
}

.welcome-icon {
  font-size: 52px;
  margin-bottom: 14px;
}

.welcome-text {
  color: var(--primary);
  font-size: 20px;
  font-weight: 700;
  margin-bottom: 6px;
  font-family: "Source Han Serif CN", serif;
}

.welcome-sub {
  color: var(--text-tertiary);
  font-size: 13px;
  margin-bottom: 24px;
}

.quick-questions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
  align-items: center;
}

.q-label {
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 500;
}

.quick-q {
  background: var(--glass-bg);
  border: 0.5px solid var(--border-gold);
  color: var(--text-secondary);
  padding: 6px 14px;
  border-radius: 16px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.15s;
  backdrop-filter: blur(4px);
}

.quick-q:hover {
  border-color: var(--primary);
  color: var(--primary);
  background: var(--bg-hover);
}

/* ── 消息气泡 ── */
.msg-item {
  display: flex;
}

.msg-item.user {
  justify-content: flex-end;
}

.msg-bubble {
  padding: 10px 16px;
  border-radius: 12px;
  max-width: 75%;
  line-height: 1.65;
  font-size: 14px;
}

.user-bubble {
  background: linear-gradient(135deg, var(--primary), var(--primary-dark));
  color: #fff;
  border-bottom-right-radius: 4px;
  box-shadow: 0 2px 8px var(--primary-glow);
}

.assistant-bubble {
  background: var(--glass-bg);
  border: 0.5px solid var(--border-gold);
  color: var(--text-primary);
  border-bottom-left-radius: 4px;
  backdrop-filter: blur(4px);
  box-shadow: 0 2px 8px rgba(200,134,10,0.08);
}

.msg-assistant {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.assistant-icon {
  font-size: 20px;
  margin-top: 4px;
}

.msg-content-wrapper {
  flex: 1;
  min-width: 0;
}

/* ── 打字动画 ── */
.typing-dots {
  display: flex;
  gap: 4px;
  padding: 4px 0;
}

.typing-dots span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--text-muted);
  animation: qa-blink 1.2s infinite;
}

.typing-dots span:nth-child(2) { animation-delay: 0.2s; }
.typing-dots span:nth-child(3) { animation-delay: 0.4s; }

@keyframes qa-blink {
  0%, 80%, 100% { opacity: 0.2; }
  40% { opacity: 1; }
}

/* ── 推理路径 ── */
.reasoning-path {
  margin-top: 8px;
  background: #FFF3E0;
  border: 0.5px solid var(--border-gold);
  border-radius: 7px;
  padding: 9px 12px;
}

.path-label {
  font-size: 11px;
  color: var(--text-muted);
  margin-bottom: 6px;
  font-weight: 500;
}

.path-chain {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 2px;
}

.path-node {
  font-size: 12px;
  background: #fff;
  color: var(--primary);
  padding: 2px 9px;
  border-radius: 4px;
  cursor: pointer;
  border: 0.5px solid var(--border-red);
  transition: all 0.15s;
  font-weight: 500;
}

.path-node:hover {
  background: var(--primary);
  color: #fff;
}

.path-rel {
  font-size: 11px;
  font-weight: 600;
  color: var(--text-secondary);
}

/* ── 来源标注 ── */
.msg-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 6px;
}

.meta-badge {
  font-size: 11px;
  color: var(--text-tertiary);
  background: #FFF8EE;
  padding: 2px 9px;
  border-radius: 9px;
  border: 0.5px solid var(--border-light);
}

.meta-time {
  font-size: 11px;
  color: var(--text-muted);
}

/* ── 输入区 ── */
.qa-input-area {
  padding: 12px 24px 20px;
  border-top: 1px solid var(--border-gold);
  background: var(--glass-bg);
  backdrop-filter: blur(8px);
}

.input-hints {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
  flex-wrap: wrap;
}

.hint-label {
  font-size: 11px;
  color: var(--text-muted);
  font-weight: 500;
}

.hint-tag {
  font-size: 11px;
  background: var(--bg-hover);
  border: 0.5px solid var(--border-gold);
  color: var(--text-secondary);
  padding: 2px 9px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.15s;
}

.hint-tag:hover {
  border-color: var(--primary);
  color: var(--primary);
}

.input-row {
  display: flex;
  gap: 10px;
}

.qa-input {
  flex: 1;
}

.qa-input >>> .el-input__inner {
  background: var(--bg-card) !important;
  border-color: var(--border-light) !important;
  color: var(--text-primary) !important;
  height: 44px !important;
  border-radius: 8px !important;
  transition: border-color 0.15s !important;
}

.qa-input >>> .el-input__inner:focus {
  border-color: var(--border-gold) !important;
}

.btn-send {
  padding: 0 28px;
  background: linear-gradient(135deg, var(--primary), var(--primary-dark));
  border: none;
  color: #fff;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.15s;
  white-space: nowrap;
  box-shadow: 0 2px 8px var(--primary-glow);
  letter-spacing: 0.03em;
}

.btn-send:hover:not(:disabled) {
  box-shadow: 0 4px 16px var(--primary-glow);
}

.btn-send:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

/* ── 右侧面板 ── */
.qa-right {
  width: 290px;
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

.qa-right::-webkit-scrollbar { width: 4px; }
.qa-right::-webkit-scrollbar-thumb { background: var(--border-light); border-radius: 2px; }

.right-section {
  /* 右侧区块 */
}

.section-title {
  border-left: 3px solid var(--gold-mid);
  padding-left: 10px;
  color: var(--primary);
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 10px;
}

.feature-card {
  background: var(--bg-card-warm);
  border-radius: 8px;
  padding: 12px;
  border: 0.5px solid var(--border-light);
}

.feature-item {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  padding: 6px 0;
}

.feature-icon { font-size: 18px; }

.feature-name {
  font-size: 13px;
  color: var(--primary);
  font-weight: 600;
}

.feature-desc {
  font-size: 11px;
  color: var(--text-tertiary);
  margin-top: 2px;
  line-height: 1.5;
}

/* ── 节点图例 ── */
.node-type-legend {
  display: flex;
  gap: 12px;
  font-size: 11px;
  color: var(--text-muted);
  margin-bottom: 8px;
  align-items: center;
}

.legend-dot-major {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--primary);
  flex-shrink: 0;
}

.legend-dot-minor {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--gold-mid);
  flex-shrink: 0;
}

/* ── 相关节点 ── */
.related-nodes {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.related-node-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 7px 10px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.15s;
  border: 0.5px solid transparent;
}

.related-node-item.major {
  background: var(--primary-bg);
}

.related-node-item.minor {
  background: var(--gold-bg);
}

.related-node-item:hover {
  border-color: var(--border-gold);
  transform: translateX(2px);
}

.dot-major {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--primary);
  flex-shrink: 0;
}

.dot-minor {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--gold-mid);
  flex-shrink: 0;
}

.node-name {
  font-size: 12px;
  color: var(--text-primary);
  font-weight: 500;
}

.node-time {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 2px;
}

/* ── 事理关系类型 ── */
.rel-type-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.rel-type-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.rel-type-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.rel-type-name {
  font-size: 12px;
  font-weight: 600;
  min-width: 36px;
}

.rel-type-desc {
  font-size: 11px;
  color: var(--text-muted);
}

/* ── 右侧栏：推理路径 ── */
.path-chain-v {
  display: flex;
  flex-direction: column;
  gap: 0;
  margin-bottom: 10px;
  padding-left: 4px;
  border-left: 2px solid var(--border-gold);
}

.path-step-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 3px 0 3px 10px;
  position: relative;
}

.step-dot-diamond {
  width: 9px;
  height: 9px;
  border-radius: 2px;
  transform: rotate(45deg);
  flex-shrink: 0;
}

.step-node-name {
  font-size: 13px;
  color: var(--text-primary);
  font-weight: 500;
  cursor: pointer;
  transition: color 0.15s;
}

.step-node-name:hover {
  color: var(--primary);
}

/* ── 子区块 ── */
.sub-section {
  margin-top: 10px;
}

.sub-label {
  font-size: 11px;
  color: var(--text-muted);
  font-weight: 500;
  margin-bottom: 6px;
}

/* ── 节点标签 ── */
.node-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.node-tag {
  font-size: 11px;
  padding: 2px 9px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.15s;
  font-weight: 500;
}

.tag-major {
  background: var(--primary-bg);
  color: var(--primary);
  border: 0.5px solid var(--border-red);
}

.tag-minor {
  background: var(--gold-bg);
  color: var(--primary-dark);
  border: 0.5px solid var(--border-gold);
}

.node-tag:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 6px var(--primary-glow);
}

/* ── 关系连线列表 ── */
.link-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.link-row {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  padding: 3px 6px;
  background: var(--bg-card-warm);
  border-radius: 5px;
  border: 0.5px solid var(--border-light);
}

.lr-name {
  color: var(--text-secondary);
  font-weight: 500;
  max-width: 80px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.lr-rel {
  color: var(--primary);
  font-weight: 600;
  padding: 1px 6px;
  border: 0.5px solid currentColor;
  border-radius: 8px;
  font-size: 10px;
  flex-shrink: 0;
  white-space: nowrap;
}
</style>
