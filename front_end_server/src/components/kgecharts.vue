<template>
  <div :style="containerStyle">
    <div ref="chart" :style="chartStyle"></div>
  </div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  name: 'kgecharts',
  props: {
    options: { type: Object, default: () => ({ series: [{ data: [], links: [] }] }) },
    width: { type: [String, Number], default: '100%' },
    height: { type: [String, Number], default: '100%' }
  },
  data() {
    return { chart: null }
  },
  computed: {
    containerStyle() { return { position: 'relative', width: this.width, height: this.height, overflow: 'hidden', background: '#0D1520' } },
    chartStyle() { return { width: '100%', height: '100%' } }
  },
  mounted() {
    this.chart = echarts.init(this.$refs.chart)

    // render initial options
    this.setOption(this.options)
    this.$nextTick(() => this.handleResize())
    window.addEventListener('resize', this.handleResize)

    // emit click/dblclick events upward
    this.chart.on('click', params => this.$emit('clickNode', params))
    this.chart.on('dblclick', params => this.$emit('dblclickNode', params))
  },
  watch: {
    options: {
      deep: true,
      handler(newOpt) { this.setOption(newOpt) }
    },
    width() {
      this.$nextTick(() => this.handleResize())
    },
    height() {
      this.$nextTick(() => this.handleResize())
    }
  },
  methods: {
    handleResize() {
      if (this.chart) this.chart.resize()
    },
    setOption(opt) {
      try {
        // ensure series exists
        if (!opt || !opt.series) opt = { series: [{ data: [], links: [] }] }
        this.chart.clear()
        this.chart.setOption(opt, true)
        this.handleResize()
      } catch (e) {
        console.error('kgecharts setOption error', e)
      }
    }
  },
  beforeDestroy() {
    if (this.chart) { this.chart.dispose(); this.chart = null }
    window.removeEventListener('resize', this.handleResize)
  }
}
</script>
