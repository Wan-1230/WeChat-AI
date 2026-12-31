<script setup lang="ts">
import { computed } from 'vue'
import { Activity, Bot, CheckCircle2, Clock3, Eye, MessageSquareText, Pause, Play, RotateCcw, Send, ShieldCheck, Square, Terminal, Wifi } from 'lucide-vue-next'
import MetricCard from '../components/MetricCard.vue'
import Panel from '../components/Panel.vue'
import { useAppStore } from '../stores/app'

const app = useAppStore()
const isRunning = computed(() => app.state.bot.running)
const logLines = computed(() => app.state.logs.trimEnd().split('\n').slice(-8))

function action(action: 'startBot' | 'stopBot' | 'restartBot' | 'toggleOffscreen') {
  app.botAction(action)
}
</script>

<template>
  <div class="dashboard-grid">
    <div class="metric-grid">
      <MetricCard label="微信连接" :value="app.state.wx.connected ? '正常连接' : '等待连接'" :detail="app.state.wx.connected ? `微信 ${app.state.wx.version} · 窗口 ${app.state.wx.hwnd}` : '请先登录微信客户端'" tone="green" :icon="Wifi" />
      <MetricCard label="AI 守护进程" :value="app.statusLabel" :detail="app.state.bot.pid ? `进程 PID ${app.state.bot.pid}` : '尚未启动后台任务'" :tone="app.state.bot.running ? 'blue' : 'amber'" :icon="Bot" />
      <MetricCard label="防火墙状态" value="白名单模式" detail="仅处理明确放行的好友" tone="violet" :icon="ShieldCheck" />
      <MetricCard label="今日流水" value="128" detail="自动回复消息" trend="+18.4%" tone="blue" :icon="MessageSquareText" />
    </div>

    <div class="hero-panel glass-panel">
      <div class="hero-grid" />
      <div class="hero-copy">
        <div class="eyebrow"><Activity :size="13" /> 当前工作状态</div>
        <h2>让自动回复保持在<br /><span>你的掌控中</span></h2>
        <p>连接状态、模型行为和消息流水都在一个工作台内实时可见。启动后，后台守护会按当前配置处理消息。</p>
        <div class="hero-actions">
          <button class="primary-action" @click="action(isRunning ? 'stopBot' : 'startBot')">
            <Square v-if="isRunning" :size="15" fill="currentColor" />
            <Play v-else :size="15" fill="currentColor" />
            {{ isRunning ? '停止守护' : '启动自动回复' }}
          </button>
          <button class="secondary-action" @click="action('toggleOffscreen')">
            <Eye :size="15" /> {{ app.state.wx.offscreen ? '召唤微信回桌面' : '隐藏微信至离屏' }}
          </button>
        </div>
      </div>
      <div class="hero-footer">
        <span><span class="live-dot" /> {{ isRunning ? '后台循环正在运行' : '后台循环尚未启动' }}</span>
        <span><Clock3 :size="13" /> 巡检间隔 {{ app.state.config.check_interval_seconds ?? 0.8 }} 秒</span>
      </div>
    </div>

    <Panel title="运行轨迹" subtitle="最近的窗口状态、识别事件与回复动作">
      <template #tools><div class="panel-tools"><button class="text-button" @click="app.nativeAction('openLogFile')"><Terminal :size="14" /> 查看日志</button><button class="text-button" @click="app.nativeAction('clearLogs')">清空日志</button></div></template>
      <div class="timeline">
        <div v-for="(line, index) in logLines" :key="line + index" class="timeline-row">
          <span class="timeline-dot" :class="index === logLines.length - 1 ? 'active' : ''" />
          <code>{{ line }}</code>
          <small>{{ index === logLines.length - 1 ? '刚刚' : `${index + 1} 分钟前` }}</small>
        </div>
      </div>
    </Panel>

    <Panel title="快捷动作" subtitle="常用控制无需离开当前页面">
      <div class="quick-actions">
        <button @click="action('restartBot')"><RotateCcw :size="17" /><b>重启服务</b><small>刷新后台守护进程</small></button>
        <button @click="app.setRoute('sandbox')"><Send :size="17" /><b>测试回复</b><small>进入回复预览</small></button>
        <button @click="app.setRoute('guard')"><ShieldCheck :size="17" /><b>检查防火墙</b><small>查看名单策略</small></button>
        <button @click="app.nativeAction('createDesktopShortcut')"><Terminal :size="17" /><b>创建快捷方式</b><small>放到 Windows 桌面</small></button>
      </div>
    </Panel>

    <div class="status-strip glass-panel">
      <div><CheckCircle2 :size="16" /><span>本地配置已加载</span></div>
      <div><Pause :size="16" /><span>最小化时自动暂停</span></div>
      <div><Eye :size="16" /><span>离屏模式可用</span></div>
    </div>
  </div>
</template>
