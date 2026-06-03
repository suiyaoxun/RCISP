<template>
  <div class="pkg-page">
    <div class="pkg-header">
      <div class="pkg-title-group">
        <span class="pkg-star">★</span>
        <span class="pkg-title">长征英雄人物图谱</span>
      </div>
      <div class="pkg-search">
        <el-input v-model="searchKw" placeholder="搜索人物姓名…" @input="filterPersons" prefix-icon="el-icon-search" clearable />
      </div>
    </div>

    <div class="pkg-body">
      <div class="pkg-left">
        <div class="person-grid">
          <div v-for="person in filteredPersons" :key="person.name" class="person-card" :class="{ active: selectedPerson && selectedPerson.name === person.name }" @click="selectPerson(person)">
            <div class="pc-avatar">
              <img :src="person.photo" :alt="person.name" @error="onImgError" />
            </div>
            <div class="pc-name">{{ person.name }}</div>
            <div class="pc-role">{{ person.role }}</div>
          </div>
        </div>
      </div>

      <div class="pkg-right" v-if="selectedPerson">
        <div class="pd-header">
          <div class="pd-avatar-large">
            <img :src="selectedPerson.photo" :alt="selectedPerson.name" @error="onImgError" />
          </div>
          <div class="pd-info">
            <h2 class="pd-name">{{ selectedPerson.name }}</h2>
            <div class="pd-role-tag">{{ selectedPerson.role }}</div>
            <div class="pd-years" v-if="selectedPerson.years">{{ selectedPerson.years }}</div>
          </div>
        </div>

        <div class="pd-section-title">📜 人物简介</div>
        <div class="pd-bio">{{ selectedPerson.bio }}</div>

        <div class="pd-section-title">⭐ 参与的长征事件</div>
        <div class="pd-events">
          <div class="pde-item" v-for="ev in personEvents" :key="ev.eventId" @click="goToEvent(ev)">
            <span class="pde-dot"></span>
            <div>
              <div class="pde-name">{{ ev.name }}</div>
              <div class="pde-time">{{ ev.time || ev.timeSpan }}</div>
            </div>
          </div>
          <div class="pde-empty" v-if="!personEvents.length">暂未找到该人物参与的事件记录</div>
        </div>

        <button class="btn-view-in-graph" @click="viewPersonInGraph">在事理图谱中查看相关事件 →</button>
      </div>

      <div class="pkg-placeholder" v-else>
        <div class="pp-icon">👤</div>
        <div class="pp-text">点击左侧人物卡片</div>
        <div class="pp-sub">查看人物详情与参与事件</div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import dataServerIp from '@/assets/js/dataserverip'

const assetBase = dataServerIp.dataServerIp

const PERSONS_STATIC = [
  {
    name: '毛泽东', role: '中共中央领导人', years: '1893-1976',
    photo: `${assetBase}/api/assets/mzd.png`,
    bio: '遵义会议后确立在党和军队中的核心领导地位，指挥四渡赤水、强渡大渡河等关键战役，展现卓越军事才能，推动长征取得最终胜利。'
  },
  {
    name: '朱德', role: '中国工农红军总司令', years: '1886-1976',
    photo: `${assetBase}/api/assets/zd.png`,
    bio: '长征期间作为红军总司令，与毛泽东共同指挥红军突破重围，在紧张形势下维护党的统一，是长征成功的重要领导核心之一。'
  },
  {
    name: '周恩来', role: '中央军委副主席', years: '1898-1976',
    photo: `${assetBase}/api/assets/zel.png`,
    bio: '遵义会议中坚定支持毛泽东，主持具体军事部署，协调各方面关系，在长征最艰难时期发挥了不可替代的组织协调作用。'
  },
  {
    name: '贺龙', role: '红二方面军总指挥', years: '1896-1969',
    photo: `${assetBase}/api/assets/hby.png`,
    bio: '红二方面军总指挥，率部参加长征，转战湘西、贵州、云南等地，最终在甘肃与主力红军会师，完成长征壮举。'
  },
  {
    name: '徐向前', role: '红四方面军总指挥', years: '1901-1990',
    photo: `${assetBase}/api/assets/hxc.png`,
    bio: '红四方面军总指挥，率部西进川康，翻越雪山草地，历经艰辛，最终参与三军会师，为长征胜利作出重大贡献。'
  },
  {
    name: '彭德怀', role: '红一方面军军团长', years: '1898-1974',
    photo: `${assetBase}/api/assets/pdh.png`,
    bio: '担任红三军团军团长，在湘江战役等关键战斗中率部英勇作战，是长征中的重要军事指挥员。'
  }
]

export default {
  name: 'PersonKG',
  data() {
    return {
      persons: PERSONS_STATIC,
      filteredPersons: PERSONS_STATIC,
      searchKw: '',
      selectedPerson: null,
      personEvents: []
    }
  },
  methods: {
    filterPersons() {
      const kw = this.searchKw.trim()
      this.filteredPersons = kw ? this.persons.filter(p => p.name.includes(kw) || p.role.includes(kw)) : this.persons
    },
    async selectPerson(person) {
      this.selectedPerson = person
      this.personEvents = []
      try {
        const res = await axios.get(`${dataServerIp.dataServerIp}/api/persons/${encodeURIComponent(person.name)}/events`)
        this.personEvents = res.data || []
      } catch (e) {
        this.personEvents = []
      }
    },
    onImgError(e) {
      e.target.src = `${assetBase}/api/assets/my.png`
    },
    goToEvent(ev) {
      this.$router.push({ path: '/knowledge-graph', query: { highlight: ev.eventId } })
    },
    viewPersonInGraph() {
      this.$router.push({ path: '/knowledge-management', query: { person: this.selectedPerson.name } })
    }
  }
}
</script>

<style scoped>
.pkg-page { display: flex; flex-direction: column; height: calc(100vh - 56px); background: #FDF4E7; }
.pkg-header { display: flex; align-items: center; gap: 20px; padding: 12px 24px; background: rgba(255,248,235,0.95); border-bottom: 1px solid rgba(200,134,10,0.25); }
.pkg-title-group { display: flex; align-items: center; gap: 10px; }
.pkg-star { color: #D4940A; font-size: 20px; }
.pkg-title { font-size: 18px; font-weight: 700; color: #C0281A; }
.pkg-search { margin-left: auto; width: 280px; }
.pkg-search >>> .el-input__inner { border-color: rgba(200,134,10,0.3); background: #fff; }
.pkg-body { flex: 1; min-height: 0; display: flex; overflow: hidden; }
.pkg-left { width: 360px; flex-shrink: 0; overflow-y: auto; padding: 16px; border-right: 1px solid rgba(200,134,10,0.2); }
.pkg-left::-webkit-scrollbar { width: 4px; }
.pkg-left::-webkit-scrollbar-thumb { background: rgba(200,134,10,0.2); border-radius: 2px; }
.person-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.person-card { background: #fff; border-radius: 10px; padding: 14px 8px; text-align: center; cursor: pointer; transition: all 0.2s; border: 0.5px solid rgba(200,134,10,0.15); }
.person-card:hover { border-color: #C0281A; transform: translateY(-2px); box-shadow: 0 6px 16px rgba(192,40,26,0.12); }
.person-card.active { border-color: #C0281A; background: #FFF5EA; box-shadow: 0 4px 16px rgba(192,40,26,0.15); }
.pc-avatar { width: 72px; height: 72px; border-radius: 50%; margin: 0 auto 10px; overflow: hidden; border: 2.5px solid #D4940A; box-shadow: 0 2px 8px rgba(212,148,10,0.3); }
.pc-avatar img { width: 100%; height: 100%; object-fit: cover; }
.pc-name { font-size: 14px; font-weight: 700; color: #3A1508; margin-bottom: 3px; }
.pc-role { font-size: 10px; color: #A86040; line-height: 1.4; }
.pkg-right { flex: 1; overflow-y: auto; padding: 28px 32px; }
.pkg-placeholder { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; color: #A86040; }
.pp-icon { font-size: 56px; opacity: 0.4; }
.pp-text { font-size: 17px; color: #8A6A50; font-weight: 500; }
.pp-sub { font-size: 13px; color: #C0A070; }
.pd-header { display: flex; gap: 24px; align-items: flex-start; margin-bottom: 24px; }
.pd-avatar-large { width: 120px; height: 120px; border-radius: 12px; overflow: hidden; flex-shrink: 0; border: 3px solid #D4940A; box-shadow: 0 4px 20px rgba(212,148,10,0.3); }
.pd-avatar-large img { width: 100%; height: 100%; object-fit: cover; filter: sepia(10%); }
.pd-name { font-size: 28px; font-weight: 700; color: #3A1508; margin-bottom: 8px; }
.pd-role-tag { display: inline-block; font-size: 12px; padding: 3px 12px; border-radius: 12px; background: rgba(192,40,26,0.1); color: #C0281A; border: 0.5px solid #C0281A; margin-bottom: 6px; font-weight: 500; }
.pd-years { font-size: 13px; color: #A86040; }
.pd-section-title { font-size: 14px; font-weight: 600; color: #C0281A; border-left: 3px solid #D4940A; padding-left: 9px; margin: 20px 0 10px; }
.pd-bio { font-size: 14px; color: #5A3A20; line-height: 1.8; background: rgba(255,255,255,0.7); border-radius: 8px; padding: 14px; border: 0.5px solid rgba(200,134,10,0.15); }
.pd-events { display: flex; flex-direction: column; gap: 4px; }
.pde-item { display: flex; gap: 10px; align-items: flex-start; padding: 8px 10px; border-radius: 7px; cursor: pointer; transition: all 0.15s; border: 0.5px solid transparent; }
.pde-item:hover { background: #FFF5EA; border-color: rgba(192,40,26,0.2); }
.pde-dot { width: 8px; height: 8px; border-radius: 50%; background: #C0281A; flex-shrink: 0; margin-top: 5px; }
.pde-name { font-size: 13px; font-weight: 600; color: #3A1508; }
.pde-time { font-size: 11px; color: #A86040; margin-top: 1px; }
.pde-empty { color: #A86040; font-size: 13px; padding: 12px 0; }
.btn-view-in-graph { margin-top: 20px; padding: 10px 24px; background: linear-gradient(135deg,#C0281A,#96201A); border: none; color: #fff; border-radius: 8px; font-size: 13px; font-weight: 600; cursor: pointer; transition: all 0.15s; }
.btn-view-in-graph:hover { box-shadow: 0 4px 16px rgba(192,40,26,0.3); transform: translateY(-1px); }
</style>