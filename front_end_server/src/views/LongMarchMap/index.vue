<template>
  <div class="map-page">
    <div class="map-header">
      <div class="header-left">
        <button class="btn-back" @click="$router.go(-1)">← 返回</button>
        <span class="header-star">★</span>
        <span class="header-title">长征路线地图</span>
        <span class="header-sep">|</span>
        <span class="header-sub">地理信息与事件分布</span>
      </div>
      <div class="header-legend">
        <span class="leg-item major">
          <span class="leg-dot major-dot"></span> 大事件
        </span>
        <span class="leg-item minor">
          <span class="leg-dot minor-dot"></span> 小事件
        </span>
        <span class="leg-item">
          <span class="leg-line"></span> 长征路线
        </span>
      </div>
    </div>

    <div class="map-body">
      <div class="map-canvas-area">
        <div ref="mapChart" class="map-canvas"></div>

        <div class="map-loading" v-if="loading">
          <div class="loading-spinner"></div>
          <span>正在加载地图数据…</span>
        </div>

        <div class="time-filter-bar" v-if="!loading">
          <span class="tf-label">时间筛选：</span>
          <button
            v-for="phase in phases"
            :key="phase.key"
            :class="['tf-btn', activePhase === phase.key ? 'active' : '']"
            :style="activePhase === phase.key ? {background: phase.color} : {}"
            @click="filterPhase(phase.key)"
          >
            {{ phase.label }}
          </button>
          <button
            class="tf-btn"
            :class="{ active: activePhase === 'all' }"
            @click="filterPhase('all')"
          >
            全程
          </button>
        </div>
      </div>

      <div class="map-detail">
        <div class="detail-placeholder" v-if="!selectedEvent">
          <div class="ph-slogan">
            <div class="ph-cn">不忘初心</div>
            <div class="ph-cn">牢记使命</div>
            <div class="ph-en">1934.10 — 1936.10</div>
          </div>
          <div class="ph-tip">点击地图上的标注点<br/>查看历史事件详情</div>
          <div class="ph-stats">
            <div class="stat-item" v-for="stat in marchStats" :key="stat.label">
              <div class="si-num">{{ stat.num }}</div>
              <div class="si-label">{{ stat.label }}</div>
            </div>
          </div>
        </div>

        <transition name="slide-up">
          <div class="detail-content" v-if="selectedEvent">
            <div class="dc-badge" :class="selectedEvent.type">
              {{ selectedEvent.type === 'major' ? '大事件' : '小事件' }}
            </div>
            <h2 class="dc-title">{{ selectedEvent.name }}</h2>
            <div class="dc-meta">
              <div class="meta-row" v-if="selectedEvent.location || selectedEvent.coord">
                <span class="meta-icon">📍</span>
                <span class="meta-val">
                  {{ selectedEvent.location || getLocationName(selectedEvent.coord) }}
                </span>
              </div>
              <div class="meta-row" v-if="selectedEvent.date">
                <span class="meta-icon">🕐</span>
                <span class="meta-val">{{ selectedEvent.date }}</span>
              </div>
            </div>
            <div class="dc-desc">{{ selectedEvent.desc }}</div>
            <div class="dc-rels" v-if="selectedEvent.rels && selectedEvent.rels.length">
              <div class="rels-title">相关事理关系</div>
              <div class="rel-item" v-for="rel in selectedEvent.rels" :key="rel.id">
                <span class="rel-type" :style="{color: getRelColor(rel.type)}">{{ rel.type }}</span>
                <span class="rel-arrow">→</span>
                <span class="rel-name">{{ rel.name }}</span>
              </div>
            </div>
            <button class="btn-goto-graph" @click="gotoGraph(selectedEvent.id)">
              在事理图谱中查看 →
            </button>
            <button class="btn-close" @click="selectedEvent = null">×</button>
          </div>
        </transition>
      </div>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts'
import axios from 'axios'
import chinaGeo from '$ui/charts/geo/china.json'

const MARCH_EVENTS = [
  { coord:[115.9795,25.8850], name:'瑞金出发', date:'1934.10', id:'CZ-01', type:'major', location:'江西瑞金', desc:'中央红军8.6万余人从江西瑞金出发，开始举世闻名的二万五千里长征。' },
  { coord:[111.6143,25.2689], name:'血战湘江', date:'1934.11', id:'CZ-03', type:'major', location:'广西兴安', desc:'中央红军与国民党军在湘江两岸激战，付出惨重伤亡强渡湘江，突破第四道封锁线。' },
  { coord:[109.7378,26.1369], name:'通道转兵', date:'1934.12', id:'CZ-04', type:'major', location:'湖南通道', desc:'通道会议确定西进，随后黎平会议否定中央苏区路线，为遵义会议奠定基础。' },
  { coord:[107.0245,28.1458], name:'遵义会议', date:'1935.01', id:'CZ-05', type:'major', location:'贵州遵义', desc:'政治局扩大会议纠正左倾错误，确立毛泽东在党和军队中的领导地位，是长征的历史转折点。' },
  { coord:[106.1167,28.8500], name:'四渡赤水', date:'1935.01-05', id:'CZ-06', type:'major', location:'赤水河流域', desc:'红军四渡赤水河，机动灵活，跳出重围，彰显高超的军事指挥艺术。' },
  { coord:[103.3197,26.8967], name:'巧渡金沙江', date:'1935.05', id:'CZ-07', type:'major', location:'云南禄劝', desc:'红军巧渡金沙江，彻底摆脱国民党数十万军队的围追堵截，取得战略主动权。' },
  { coord:[102.0000,29.5833], name:'强渡大渡河', date:'1935.05', id:'CZ-08', type:'major', location:'四川石棉', desc:'十七勇士飞夺泸定桥，红军强渡大渡河，粉碎国民党企图使红军成为第二个石达开的阴谋。' },
  { coord:[102.9638,30.0442], name:'翻越夹金山', date:'1935.06', id:'CZ-09', type:'major', location:'四川宝兴', desc:'红军翻越海拔4000余米的夹金山等雪山，穿越茫茫草地，条件极为艰苦。' },
  { coord:[103.6667,32.9167], name:'过草地', date:'1935.08', id:'CZ-10', type:'major', location:'若尔盖草原', desc:'红军穿越人迹罕至的川西北草地，克服饥寒交迫，以无比坚强的意志完成了这段艰险征程。' },
  { coord:[105.6861,34.8667], name:'哈达铺整编', date:'1935.09', id:'CZ-11', type:'major', location:'甘肃哈达铺', desc:'在哈达铺，红军从国民党报纸上获知陕北还有刘志丹领导的红军，确定北上方向。' },
  { coord:[106.6572,35.5858], name:'直罗镇战役', date:'1935.11', id:'CZ-12', type:'minor', location:'陕西富县', desc:'直罗镇大捷，歼灭国民党军一个师，为中央红军落脚陕北奠定军事基础。' },
  { coord:[104.6482,36.7007], name:'会宁会师', date:'1936.10', id:'CZ-18', type:'major', location:'甘肃会宁', desc:'中国工农红军一、二、四方面军在甘肃会宁胜利会师，长征宣告胜利结束。' },
  { coord:[109.4898,36.5995], name:'延安', date:'1936.10', id:'CZ-18', type:'major', location:'陕西延安', desc:'长征胜利结束，中共中央落脚延安，开创了中国革命的新天地。' }
]

const MARCH_ROUTE_COORDS = [
  [115.9795,25.8850],[111.6143,25.2689],[109.7378,26.1369],[107.0245,28.1458],[106.1167,28.8500],[103.3197,26.8967],[102.0000,29.5833],[102.9638,30.0442],[103.6667,32.9167],[105.6861,34.8667],[106.6572,35.5858],[104.6482,36.7007],[109.4898,36.5995]
]

const REL_COLORS = {
  '因果':'#C0281A','CAUSES':'#C0281A',
  '顺承':'#1A6EB5','FOLLOWS':'#1A6EB5',
  '使能':'#1A8050','ENABLES':'#1A8050'
}

export default {
  name: 'LongMarchMap',
  data() {
    return {
      chart: null,
      loading: true,
      selectedEvent: null,
      activePhase: 'all',
      chinaGeoJson: null,
      marchStats: [
        { num: '18', label: '主要历史阶段' },
        { num: '55', label: '关键历史事件' },
        { num: '89+', label: '事理关系链' },
        { num: '~25000里', label: '长征路程' }
      ],
      phases: [
        { key:'1934', label:'1934年', color:'#C0281A' },
        { key:'1935', label:'1935年', color:'#E0A020' },
        { key:'1936', label:'1936年', color:'#1A6EB5' }
      ]
    }
  },

  mounted() {
    this.$nextTick(() => {
      this.initMap()
    })
    window.addEventListener('resize', this.handleResize)
  },

  beforeDestroy() {
    window.removeEventListener('resize', this.handleResize)
    if (this.chart) { this.chart.dispose(); this.chart = null }
  },

  methods: {
    async initMap() {
      this.loading = true
      const dom = this.$refs.mapChart
      if (!dom) return

      this.chart = echarts.init(dom)

      try {
        let geoJson
        try {
          geoJson = chinaGeo
        } catch {
          const res = await axios.get('https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json')
          geoJson = res.data
        }
        echarts.registerMap('china', geoJson)
        this.chinaGeoJson = geoJson
      } catch (e) {
        console.error('地图JSON加载失败:', e)
      }

      this.renderMap()
      this.loading = false

      this.chart.on('click', (params) => {
        if (params.componentType === 'series' &&
            (params.seriesName === 'events-major' || params.seriesName === 'events-minor')) {
          const event = MARCH_EVENTS.find(e => e.name === params.data.name)
          if (event) this.selectEvent(event)
        }
      })
    },

    renderMap(filterYear = 'all') {
      if (!this.chart) return

      const filteredEvents = filterYear === 'all'
        ? MARCH_EVENTS
        : MARCH_EVENTS.filter(e => e.date && e.date.startsWith(filterYear))

      const majorEvents = filteredEvents.filter(e => e.type === 'major')
      const minorEvents = filteredEvents.filter(e => e.type === 'minor')

      const routeCoords = filterYear === 'all'
        ? MARCH_ROUTE_COORDS
        : MARCH_ROUTE_COORDS.filter((coord) => {
            const nearEvent = MARCH_EVENTS.find(e =>
              Math.abs(e.coord[0]-coord[0]) < 0.5 && Math.abs(e.coord[1]-coord[1]) < 0.5
            )
            return !nearEvent || !nearEvent.date || nearEvent.date.startsWith(filterYear)
          })

      const option = {
        backgroundColor: '#FDF4E7',
        geo: {
          map: 'china',
          roam: true,
          zoom: 1.2,
          center: [106, 30],
          itemStyle: {
            areaColor: '#FFF5E6',
            borderColor: '#E0C090',
            borderWidth: 0.5
          },
          emphasis: {
            itemStyle: {
              areaColor: '#FFE0B0',
              borderColor: '#C0281A',
              borderWidth: 1
            }
          },
          label: {
            show: false,
            emphasis: { show: false }
          }
        },
        series: [
          {
            name: 'route',
            type: 'lines',
            coordinateSystem: 'geo',
            polyline: true,
            data: [{
              coords: MARCH_ROUTE_COORDS,
              lineStyle: {
                color: '#E0A020',
                width: 3,
                opacity: 0.9,
                type: 'solid',
                cap: 'round',
                join: 'round'
              }
            }],
            effect: {
              show: true,
              period: 8,
              trailLength: 0.3,
              color: '#FFD700',
              symbolSize: 6
            },
            zlevel: 2
          },
          {
            name: 'events-major',
            type: 'effectScatter',
            coordinateSystem: 'geo',
            data: majorEvents.map(e => ({
              name: e.name,
              value: [...e.coord, 1],
              itemStyle: { color: '#C0281A' }
            })),
            symbolSize: 14,
            showEffectOn: 'render',
            rippleEffect: {
              brushType: 'stroke',
              color: 'rgba(192,40,26,0.4)',
              scale: 3,
              period: 4
            },
            label: {
              show: true,
              formatter: '{b}',
              fontSize: 12,
              fontWeight: 'bold',
              color: '#C0281A',
              fontFamily: '"Microsoft YaHei", sans-serif',
              position: 'top',
              offset: [0, -4],
              backgroundColor: 'rgba(255,248,230,0.85)',
              borderRadius: 4,
              padding: [2, 6],
              borderColor: 'rgba(192,40,26,0.3)',
              borderWidth: 0.5
            },
            emphasis: {
              scale: true,
              itemStyle: { color: '#E03A2A', shadowBlur: 20, shadowColor: 'rgba(192,40,26,0.6)' }
            },
            zlevel: 4
          },
          {
            name: 'events-minor',
            type: 'scatter',
            coordinateSystem: 'geo',
            data: minorEvents.map(e => ({
              name: e.name,
              value: [...e.coord, 1],
              itemStyle: { color: '#D4940A' }
            })),
            symbolSize: 9,
            label: {
              show: true,
              formatter: '{b}',
              fontSize: 11,
              color: '#8B5E00',
              position: 'top',
              offset: [0, -3],
              backgroundColor: 'rgba(255,248,230,0.8)',
              borderRadius: 3,
              padding: [1, 5]
            },
            emphasis: {
              itemStyle: { color: '#F0A820', shadowBlur: 12, shadowColor: 'rgba(212,148,10,0.5)' }
            },
            zlevel: 3
          }
        ],
        tooltip: {
          trigger: 'item',
          backgroundColor: 'rgba(255,248,230,0.96)',
          borderColor: 'rgba(200,134,10,0.4)',
          borderWidth: 1,
          textStyle: { color: '#3A1508', fontSize: 13 },
          extraCssText: 'box-shadow: 0 4px 16px rgba(192,40,26,0.15); border-radius:8px;',
          formatter: (params) => {
            if (params.seriesName === 'route') return ''
            const ev = MARCH_EVENTS.find(e => e.name === params.data.name)
            if (!ev) return params.data?.name || ''
            return `
              <div style="font-weight:700;font-size:14px;color:#C0281A;margin-bottom:4px">${ev.name}</div>
              <div style="color:#A86040;font-size:12px;margin-bottom:3px">📍 ${ev.location || ''}</div>
              <div style="color:#A86040;font-size:12px;">🕐 ${ev.date || ''}</div>
            `
          }
        }
      }

      this.chart.setOption(option, true)
    },

    async selectEvent(event) {
      this.selectedEvent = { ...event, rels: [] }
      try {
        const { data } = await axios.get(`/api/events/relations/${event.id}`)
        this.selectedEvent = { ...event, rels: data || [] }
      } catch {
      }
    },

    filterPhase(year) {
      this.activePhase = year
      this.renderMap(year)
    },

    gotoGraph(eventId) {
      this.$router.push({ path:'/knowledge-graph', query:{ highlight: eventId } })
    },

    getLocationName(coord) {
      if (!coord) return ''
      return `经度 ${coord[0].toFixed(2)}°，纬度 ${coord[1].toFixed(2)}°`
    },

    getRelColor(type) {
      return REL_COLORS[type] || '#8A8A7A'
    },

    handleResize() {
      if (this.chart) this.chart.resize()
    }
  }
}
</script>

<style scoped>
.map-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 56px);
  background: #FDF4E7;
  overflow: hidden;
}
.map-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 24px;
  background: rgba(255,248,235,0.96);
  border-bottom: 1px solid rgba(200,134,10,0.25);
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(192,40,26,0.08);
  flex-wrap: wrap;
  gap: 10px;
}
.header-left { display: flex; align-items: center; gap: 10px; }
.btn-back {
  padding: 5px 14px;
  background: transparent;
  border: 0.5px solid rgba(192,40,26,0.3);
  color: #C0281A;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.15s;
  font-family: "Microsoft YaHei", sans-serif;
}
.btn-back:hover { background: rgba(192,40,26,0.06); }
.header-star  { color: #D4940A; font-size: 20px; }
.header-title { font-size: 17px; font-weight: 700; color: #C0281A; font-family: "Microsoft YaHei", sans-serif; }
.header-sep   { color: rgba(200,134,10,0.5); }
.header-sub   { font-size: 13px; color: #8A6A50; }
.header-legend { display: flex; align-items: center; gap: 16px; }
.leg-item { display: flex; align-items: center; gap: 6px; font-size: 12px; color: #8A6A50; }
.leg-dot  { width: 10px; height: 10px; border-radius: 50%; }
.major-dot { background: #C0281A; box-shadow: 0 0 6px rgba(192,40,26,0.5); }
.minor-dot { background: #D4940A; }
.leg-line  { width: 24px; height: 3px; background: #E0A020; border-radius: 2px; }
.map-body {
  flex: 1;
  min-height: 0;
  display: flex;
  overflow: hidden;
}
.map-canvas-area {
  flex: 1;
  min-width: 0;
  position: relative;
  background: linear-gradient(135deg, #FDF4E7 0%, #F5E8D0 100%);
}
.map-canvas {
  width: 100% !important;
  height: 100% !important;
  display: block;
}
.map-loading {
  position: absolute; inset: 0;
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  gap: 14px; font-size: 14px; color: #A86040;
  background: rgba(253,244,231,0.8);
}
.loading-spinner {
  width: 36px; height: 36px;
  border: 3px solid rgba(200,134,10,0.2);
  border-top-color: #C0281A;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }
.time-filter-bar {
  position: absolute;
  bottom: 16px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(255,248,230,0.92);
  border: 0.5px solid rgba(200,134,10,0.3);
  border-radius: 10px;
  padding: 8px 16px;
  backdrop-filter: blur(8px);
  box-shadow: 0 4px 16px rgba(0,0,0,0.1);
}
.tf-label { font-size: 12px; color: #A86040; margin-right: 4px; }
.tf-btn {
  padding: 5px 14px;
  border-radius: 16px;
  border: 0.5px solid rgba(200,134,10,0.3);
  background: transparent;
  color: #7A5030;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.15s;
  font-family: "Microsoft YaHei", sans-serif;
}
.tf-btn.active { color: #fff; background: #C0281A; border-color: #C0281A; box-shadow: 0 2px 8px rgba(0,0,0,0.15); }
.tf-btn:hover:not(.active) { border-color: #C0281A; color: #C0281A; }
.map-detail {
  width: 320px;
  flex-shrink: 0;
  background: rgba(255,248,235,0.95);
  border-left: 1px solid rgba(200,134,10,0.2);
  overflow-y: auto;
  position: relative;
  backdrop-filter: blur(8px);
}
.map-detail::-webkit-scrollbar { width: 4px; }
.map-detail::-webkit-scrollbar-thumb { background: rgba(200,134,10,0.2); border-radius: 2px; }
.detail-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  padding: 24px;
  gap: 24px;
}
.ph-slogan { text-align: center; }
.ph-cn {
  font-size: 26px;
  font-weight: 700;
  color: #C0281A;
  font-family: "Microsoft YaHei", sans-serif;
  letter-spacing: 0.08em;
  line-height: 1.5;
}
.ph-en { font-size: 13px; color: #A86040; margin-top: 8px; }
.ph-tip { font-size: 13px; color: #A86040; text-align: center; line-height: 1.8; }
.ph-stats { display: flex; gap: 16px; }
.stat-item { text-align: center; background: #fff; border-radius: 10px; padding: 14px 16px; border: 0.5px solid rgba(200,134,10,0.2); }
.si-num   { font-size: 20px; font-weight: 700; color: #C0281A; margin-bottom: 4px; }
.si-label { font-size: 11px; color: #A86040; }
.detail-content { padding: 24px 20px; position: relative; }
.dc-badge { display: inline-block; font-size: 11px; padding: 2px 10px; border-radius: 12px; font-weight: 500; margin-bottom: 10px; font-family: "Microsoft YaHei", sans-serif; }
.dc-badge.major { background: rgba(192,40,26,0.1); color: #C0281A; border: 0.5px solid #C0281A; }
.dc-badge.minor { background: rgba(212,148,10,0.1); color: #D4940A; border: 0.5px solid #D4940A; }
.dc-title { font-size: 22px; font-weight: 700; color: #3A1508; font-family: "Microsoft YaHei", sans-serif; margin-bottom: 12px; line-height: 1.3; }
.dc-meta { display: flex; flex-direction: column; gap: 6px; margin-bottom: 14px; }
.meta-row { display: flex; align-items: center; gap: 8px; }
.meta-icon { font-size: 14px; }
.meta-val  { font-size: 13px; color: #7A5030; }
.dc-desc { font-size: 14px; color: #5A3A20; line-height: 1.8; background: rgba(255,255,255,0.7); border-radius: 8px; padding: 12px 14px; border: 0.5px solid rgba(200,134,10,0.15); margin-bottom: 16px; font-family: "宋体", serif; }
.dc-rels { margin-bottom: 16px; }
.rels-title { font-size: 13px; font-weight: 600; color: #C0281A; border-left: 3px solid #D4940A; padding-left: 9px; margin-bottom: 10px; }
.rel-item  { display: flex; align-items: center; gap: 8px; padding: 6px 0; border-bottom: 0.5px solid rgba(200,134,10,0.1); font-size: 13px; }
.rel-type  { font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 10px; border: 0.5px solid currentColor; background: rgba(0,0,0,0.04); }
.rel-arrow { color: #C0A070; }
.rel-name  { color: #3A1508; }
.btn-goto-graph { width: 100%; padding: 11px 0; background: linear-gradient(135deg, #C0281A, #96201A); border: none; color: #fff; border-radius: 8px; font-size: 14px; font-weight: 600; cursor: pointer; transition: all 0.15s; font-family: "Microsoft YaHei", sans-serif; }
.btn-goto-graph:hover { box-shadow: 0 4px 16px rgba(192,40,26,0.35); }
.btn-close { position: absolute; top: 16px; right: 16px; background: transparent; border: none; color: #A86040; font-size: 20px; cursor: pointer; width: 28px; height: 28px; display: flex; align-items: center; justify-content: center; border-radius: 50%; transition: all 0.15s; }
.btn-close:hover { background: rgba(192,40,26,0.08); color: #C0281A; }
.slide-up-enter-active { transition: all 0.3s ease; }
.slide-up-enter { opacity: 0; transform: translateY(16px); }
</style>
