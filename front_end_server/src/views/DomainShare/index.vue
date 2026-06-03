<template>
  <div class="domain-placeholder">
    <div class="dp-inner">
      <div class="dp-icon">🚧</div>
      <h2 class="dp-title">领域共享模块</h2>
      <p class="dp-desc">该模块正在建设中，敬请期待</p>
      <p class="dp-sub">后续将支持红色文化知识图谱的跨机构联邦共享</p>
      <button class="dp-btn" @click="$router.push('/knowledge-graph')">
        返回事理图谱
      </button>
    </div>
  </div>
</template>
<style scoped>
.domain-placeholder {
  height: calc(100vh - 56px);
  display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, #FDF4E7, #F9EDD8);
}
.dp-inner { text-align: center; }
.dp-icon  { font-size: 64px; margin-bottom: 20px; }
.dp-title { font-size: 28px; font-weight: 700; color: #C0281A; font-family: "Source Han Serif CN", serif; margin-bottom: 12px; }
.dp-desc  { font-size: 15px; color: #7A3520; margin-bottom: 8px; }
.dp-sub   { font-size: 13px; color: #A86040; margin-bottom: 28px; }
.dp-btn   { padding: 10px 28px; background: #C0281A; border: none; color: #fff; border-radius: 8px; font-size: 14px; font-weight: 600; cursor: pointer; }
.dp-btn:hover { background: #9B1F13; }
</style>
