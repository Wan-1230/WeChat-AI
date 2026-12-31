<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { BookOpen, Bot, ChevronLeft, ChevronRight, Cpu, Edit3, LayoutDashboard, Maximize2, Minimize2, Moon, Search, ShieldCheck, Sun, X } from 'lucide-vue-next'
import { useAppStore } from '../stores/app'
import { invokeWindowAction } from '../bridge'
import appIcon from '../assets/wechat-ai-mark.png'
import DashboardPage from '../pages/DashboardPage.vue'
import EnginePage from '../pages/EnginePage.vue'
import PersonasPage from '../pages/PersonasPage.vue'
import GuardPage from '../pages/GuardPage.vue'
import KnowledgePage from '../pages/KnowledgePage.vue'
import SandboxPage from '../pages/SandboxPage.vue'

const app = useAppStore()
const compact = ref(false)
const dark = ref(false)
const now = ref(new Date())
let clock: number | undefined

const nav = [
  { id: 'dashboard', label: '控制台', caption: '运行概览', icon: LayoutDashboard },
  { id: 'engine', label: 'AI 引擎', caption: '连接与行为', icon: Cpu },
  { id: 'personas', label: '人设词', caption: '角色与语气', icon: Edit3 },
  { id: 'guard', label: '防火墙', caption: '名单与策略', icon: ShieldCheck },
  { id: 'knowledge', label: '知识库', caption: '本地资料', icon: BookOpen },
  { id: 'sandbox', label: '测试沙盒', caption: '回复预览', icon: Bot },
]

const current = computed(() => nav.find((item) => item.id === app.activeRoute) ?? nav[0])
const page = computed(() => ({ dashboard: DashboardPage, engine: EnginePage, personas: PersonasPage, guard: GuardPage, knowledge: KnowledgePage, sandbox: SandboxPage }[app.activeRoute] ?? DashboardPage))
const wxLabel = computed(() => app.state.wx.connected ? `微信 ${app.state.wx.version}` : '等待微信连接')

function beginWindowDrag(event: PointerEvent) {
  if (event.button === 0 && !(event.target as HTMLElement).closest('button')) {
    invokeWindowAction('startWindowDrag')
  }
}

function toggleMaximize() {
  invokeWindowAction('toggleMaximizeWindow')
}

function toggleTheme() {
  dark.value = !dark.value
  document.documentElement.dataset.theme = dark.value ? 'dark' : 'light'
}

onMounted(() => {
  document.documentElement.dataset.theme = 'light'
  clock = window.setInterval(() => { now.value = new Date() }, 1000)
})

onUnmounted(() => {
  if (clock) window.clearInterval(clock)
})
</script>

<template>
  <div class="app-frame" :class="{ 'is-compact': compact }">
    <aside class="sidebar">
      <div class="brand-row">
        <div class="brand-mark"><img class="brand-mark-image" :src="appIcon" alt="" /></div>
        <div v-if="!compact" class="brand-copy">
          <b>微信 AI 自动回复</b>
          <small>本地运营工作台</small>
        </div>
        <button class="icon-button sidebar-toggle" :aria-label="compact ? '展开侧栏' : '收起侧栏'" @click="compact = !compact">
          <ChevronRight v-if="compact" :size="16" />
          <ChevronLeft v-else :size="16" />
        </button>
      </div>

      <div v-if="!compact" class="sidebar-section-label">工作区</div>
      <nav class="nav-list" aria-label="工作区导航">
        <button v-for="item in nav" :key="item.id" class="nav-item" :class="{ active: app.activeRoute === item.id }" @click="app.setRoute(item.id)">
          <component :is="item.icon" :size="17" :stroke-width="1.9" />
          <span v-if="!compact" class="nav-text"><b>{{ item.label }}</b><small>{{ item.caption }}</small></span>
          <span v-if="!compact && app.activeRoute === item.id" class="nav-pip" />
        </button>
      </nav>

      <div class="sidebar-bottom">
        <div v-if="!compact" class="sidebar-note">
          <span class="status-dot" :class="{ offline: !app.state.wx.connected }" />
          <div><b>{{ app.state.wx.connected ? '微信已连接' : '等待连接' }}</b><small>{{ app.state.wx.hwnd ? `窗口 ${app.state.wx.hwnd}` : '请先打开微信' }}</small></div>
        </div>
        <button class="nav-item subtle" @click="toggleTheme">
          <Sun v-if="dark" :size="17" />
          <Moon v-else :size="17" />
          <span v-if="!compact" class="nav-text"><b>外观</b><small>{{ dark ? '深色界面' : '浅色界面' }}</small></span>
        </button>
        <div class="profile-row">
          <div class="avatar">W</div>
          <div v-if="!compact" class="profile-copy"><b>本地账号</b><small>配置保存在本机</small></div>
        </div>
      </div>
    </aside>

    <main class="main-area">
      <header class="topbar" @pointerdown="beginWindowDrag" @dblclick="toggleMaximize">
        <div class="window-context">
          <span class="window-title">{{ current.label }}</span>
          <span class="context-divider" />
          <span class="current-page">{{ current.caption }}</span>
        </div>
        <div class="top-actions">
          <div class="wx-state"><span class="status-dot" :class="{ offline: !app.state.wx.connected }" />{{ wxLabel }}</div>
          <span class="top-time">{{ now.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) }}</span>
          <button class="icon-button" aria-label="搜索" @click="app.searchOpen = true"><Search :size="17" /></button>
          <button class="icon-button" :aria-label="dark ? '切换浅色界面' : '切换深色界面'" @click="toggleTheme"><Sun v-if="dark" :size="17" /><Moon v-else :size="17" /></button>
          <span class="window-control-divider" />
          <button class="window-control" aria-label="最小化" @click="invokeWindowAction('minimizeWindow')"><Minimize2 :size="15" /></button>
          <button class="window-control" aria-label="最大化" @click="toggleMaximize"><Maximize2 :size="14" /></button>
          <button class="window-control window-control-close" aria-label="关闭" @click="invokeWindowAction('closeWindow')"><X :size="15" /></button>
        </div>
      </header>

      <section class="content-area">
        <div class="page-heading">
          <div><h1>{{ current.label }}</h1><p>{{ current.caption }}，让每一条自动回复都可观察、可调整、可回溯。</p></div>
          <div class="heading-meta"><span class="meta-label">当前状态</span><strong>{{ app.statusLabel }}</strong></div>
        </div>
        <div :key="app.activeRoute" v-motion :initial="{ opacity: 0, y: 10 }" :enter="{ opacity: 1, y: 0, transition: { duration: 0.24, ease: 'easeOut' } }" class="page-stage">
          <component :is="page" />
        </div>
      </section>
    </main>

    <TransitionGroup name="toast"><div v-for="toast in app.toasts" :key="toast.id" class="toast-stack"><div class="toast-card"><span class="status-dot" /><span>{{ toast.text }}</span></div></div></TransitionGroup>

    <Transition name="fade"><div v-if="app.searchOpen" class="search-overlay" @click.self="app.searchOpen = false"><div v-motion :initial="{ opacity: 0, y: -12, scale: 0.98 }" :enter="{ opacity: 1, y: 0, scale: 1 }" class="search-modal"><div class="search-input"><Search :size="17" /><input autofocus placeholder="搜索设置、页面或动作" /><kbd>ESC</kbd><button class="icon-button" @click="app.searchOpen = false">×</button></div><div class="search-hint">输入关键词后可以快速跳转到工作台功能</div></div></div></Transition>
  </div>
</template>
