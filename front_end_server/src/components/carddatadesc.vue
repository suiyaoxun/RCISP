<template>
  <div align="center" style="margin:0 auto;">
    <div style="width:100%;height:940px;overflow:hidden;border:0px">
      <div style="margin:-270px 0px 0px 10px;position:relative">
        <template v-if="useLocalKg">
          <kgecharts :options="kgOptions" :width="kgWidth" :height="kgHeight" @clickNode="onClickNode" />
        </template>
        <template v-else>
          <iframe :src="url" id="mobsf" scrolling="no" frameborder="0"
            style="position:absolute; width: 100%; height: 100vh; display:block; left: 0; right:0;">
          </iframe>
        </template>
      </div>
    </div>
  </div>
</template>

<script>
import kgecharts from './kgecharts.vue'
import axios from '$ui/utils/axios'
import dataServerIp from '../assets/js/dataserverip'
axios.defaults.baseURL = dataServerIp.dataServerIp

export default {
  components: { kgecharts },
  props: {
    url: {
      type: String,
      default: null
    }
  },
  data() {
    return {
      useLocalKg: false,
      kgOptions: { series: [{ type: 'graph', layout: 'force', data: [], links: [], categories: [], label: { show: true } }] },
      kgWidth: '100%',
      kgHeight: '100vh',
      nodeSet: new Set(),
      linkSet: new Set()
    }
  },
  mounted() {
    if (this.url && (this.url.includes('knowledge.html') || this.url.includes('kg.ownthink'))) {
      this.useLocalKg = true
      this.loadKnowledgeGraph()
    } else {
      this.adjustIframeSize()
      window.addEventListener('resize', this.adjustIframeSize)
    }
  },
  beforeDestroy() {
    window.removeEventListener('resize', this.adjustIframeSize)
  },
  methods: {
    adjustIframeSize() {
      const mobsf = document.getElementById('mobsf')
      if (!mobsf) return
      const deviceWidth = document.body.clientWidth
      const deviceHeight = document.body.clientHeight
      mobsf.style.width = Number(deviceWidth) - 700 + 'px'
      mobsf.style.height = Number(deviceHeight) + 800 + 'px'
    },
    async loadKnowledgeGraph() {
      try {
        const res = await axios.get('/datarecommendation/knowledgeGraph')
        const nodes = res.data.data || []
        const links = res.data.links || []
        this.kgOptions.series[0].data = nodes
        this.kgOptions.series[0].links = links
        nodes.forEach(n => this.nodeSet.add(n.id))
        links.forEach(l => this.linkSet.add(l.id))
      } catch (e) {
        console.error('loadKnowledgeGraph error', e)
      }
    },
    async onClickNode(params) {
      const data = params.data || {}
      const id = data.id || null
      if (!id) return
      try {
        const res = await axios.get('/datarecommendation/productKgClick', { params: { id } })
        const nodes = res.data.data || []
        const links = res.data.links || []
        for (const n of nodes) {
          if (!this.nodeSet.has(n.id)) {
            this.kgOptions.series[0].data.push(n)
            this.nodeSet.add(n.id)
          }
        }
        for (const l of links) {
          if (!this.linkSet.has(l.id)) {
            this.kgOptions.series[0].links.push(l)
            this.linkSet.add(l.id)
          }
        }
      } catch (e) {
        console.error('productKgClick error', e)
      }
    }
  }
}
</script>

<style lang="scss" scoped>
</style>
