<template>
  <div class="wrapper">
    <my-pro :fixed="setting.fixed"
            :logo="logo"
            :title="title"
            :mode="setting.layout"
            :menus="menus"
            :menu-props="{router: true, uniqueOpened: true}"
            v-bind="colorTheme"
            :collapsible="setting.collapsible"
            :rainbow="setting.rainbow"
            version="1.0"
            :breadcrumb="createBreadcrumb"
            :tab="setting.tab ? createTab : null"
            :document-title="createDocumentTitle"
            sidebarTheme="light"
            navbarTheme="light"
            href="/welcome">

      <!-- 头部工具按钮 -->
      <template v-slot:actions>
        <UserAction :dropdown-items="dropdown"
                    :username="userInfo.name"
                    :extra="userInfo.role"
                    @command="handleUserCommand"
                    :avatar="{theme: 'primary'}" />
        <FullScreenAction tooltip />
        <IconAction icon="icon-exit" svg tooltip="退出" @click="handleInfo" />
      </template>

      <!-- 页面切换过渡 -->
      <transition name="fade" mode="out-in">
        <keep-alive>
          <router-view v-if="$route.meta.keepAlive" />
        </keep-alive>
        <router-view v-if="!$route.meta.keepAlive" />
      </transition>

    </my-pro>
  </div>
</template>

<script>
import logo from '../assets/logo03.png'
import { MyPro, MyNavbar } from '$ui'

import '$ui/icons/exit'
import '$ui/icons/network-layout'

const { IconAction, UserAction } = MyPro
const { FullScreenAction } = MyNavbar

export default {
  components: {
    MyPro,
    IconAction,
    UserAction,
    FullScreenAction
  },

  data() {
    return {
      userInfo: {
        name: 'Admin',
        role: '普通用户'
      },

      setting: {
        skin: 'default',
        layout: 'navbar',
        color: 'pro',
        fixed: true,
        collapsible: true,
        tab: false,
        breadcrumb: true,
        rainbow: true,
        invert: false
      },

      logo,
      title: '红色文化智能知识服务系统',

      /** ⭐ 直接写死菜单，彻底摆脱 mock **/
      menus: [
        { text: '知识管理', index: '/knowledge-management', icon: 'el-icon-menu' },
        { text: '事理图谱', index: '/knowledge-graph', icon: 'el-icon-magic-stick' },
        { text: '人物图谱', index: '/persons', icon: 'el-icon-user-solid' },
        { text: '长征地图', index: '/map', icon: 'el-icon-location' },
        { text: '智能问答', index: '/qa', icon: 'el-icon-microphone' },
        { text: '学习推荐', index: '/recommend', icon: 'el-icon-s-opportunity' }
      ],

      dropdown: [
        { text: '注销登录', command: 'logout' }
      ]
    }
  },

  computed: {
    colorTheme() {
      const { color, layout, skin } = this.setting
      const map = { simple: 'light', tech: 'dark', pro: 'black' }

      if (layout === 'sidebar') {
        return {
          sidebarTheme: map[color],
          navbarTheme: skin === 'dark' ? 'dark' : 'light'
        }
      }

      if (layout === 'navbar') {
        return {
          sidebarTheme: 'light',
          navbarTheme: map[color]
        }
      }

      if (layout === 'both') {
        return {
          navbarTheme: map[color],
          sidebarTheme: skin === 'dark' ? 'dark' : 'light'
        }
      }

      return { navbarTheme: 'light', sidebarTheme: 'light' }
    }
  },

  methods: {
    createDocumentTitle(matched) {
      return matched.meta.title
        ? `${matched.meta.title} - 红色文化智能知识服务系统`
        : '红色文化智能知识服务系统'
    },

    handleUserCommand(cmd) {
      if (cmd === 'logout') {
        this.handleInfo()
      }
    },

    createBreadcrumb() {
      if (!this.setting.breadcrumb) return null
      return this.$route.matched
        .filter(n => n.meta.title)
        .map(n => ({
          label: n.meta.title,
          to: n.path || '/'
        }))
    },

    createTab(fullPath, matched) {
      if (!this.setting.tab) return null
      if (fullPath && matched) {
        const { icon, title, tab } = matched.meta
        if (title || tab) {
          return {
            label: tab || title,
            value: fullPath,
            path: matched.path,
            icon,
            closable: fullPath !== '/dashboard/analysis'
          }
        }
        return null
      }

      return {
        label: '分析页',
        value: '/dashboard/analysis',
        closable: false
      }
    },

    handleInfo() {
      window.sessionStorage.clear()
      this.$router.push('/login')
    }
  },

  /** ⭐ 已彻底移除 getMenus 调用 **/
  created() {
    // 不再请求 mock 菜单，避免报错
  },

  activated() {
    this.userInfo.name = window.localStorage.getItem('username') || 'Admin'
  }
}
</script>
