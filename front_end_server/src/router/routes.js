import _login from '../views/_login.vue'
import _layout from '../views/_layout.vue'
import cardlist from '../views/list/card.vue'
import tongyongkg from '../components/tongyongkg.vue'
import qarobot from '../components/qarobot'
import longmarch from '../views/list/longmarch.vue'
import KnowledgeGraph from '../views/KnowledgeGraph/index.vue'
import PersonKG from '../views/PersonKG/index.vue'
import LongMarchMap from '../views/LongMarchMap/index.vue'
import Home from '../views/Home/index.vue'
import EventLogicView from '../views/EventLogicView/index.vue'
export default function ({get}) {
  return [
    {
      path: '/',
      redirect: '/login',
      meta: {keepAlive: false }
    },
    {
      path: '/login',
      component: _login,
      meta: {keepAlive: false },
      props: true
    }, 
    {
      path: '/layout',
      component: _layout,
      redirect: '/welcome',
      meta: {
        title: '知识管理主页',
        keepAlive: true // 需要缓存
      },
      props: true,
      children: [
        { path: '/welcome', component: Home, meta: {keepAlive: true, title: '首页'} },
        { path: '/1', component: tongyongkg, meta: {keepAlive: true, title: '通用知识图谱'} },
        { path: '/2', component: EventLogicView, meta: {keepAlive: true, title: '事件逻辑视图'} },
        { path: '/3', component: qarobot, meta: {keepAlive: true, title: '智能问答'} },
        { path: '/4', component: cardlist, meta: {keepAlive: true, title: '学习推荐'} },
        { path: '/longmarch', component: longmarch, meta: {keepAlive: true, title: '长征图谱'} },
        { path: '/knowledge-management', component: KnowledgeGraph, meta: {keepAlive: true, title: '知识管理'} },
        { path: '/knowledge-graph', component: EventLogicView, meta: {keepAlive: true, title: '图谱分析'} },
        { path: '/persons', component: PersonKG, meta: {keepAlive: true, title: '人物图谱'} },
        { path: '/map', component: LongMarchMap, meta: {keepAlive: true, title: '长征地图'} },
        { path: '/qa', component: qarobot, meta: {keepAlive: true, title: '智能问答'} },
        { path: '/recommend', component: cardlist, meta: {keepAlive: true, title: '学习推荐'} }
      ]
    }
  ]
}
