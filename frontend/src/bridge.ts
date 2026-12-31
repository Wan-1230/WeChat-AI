import type { WebChannelBridge } from './env'
import { BUILTIN_PERSONAS, PERSONA_QUICK_TEMPLATES } from './data/personas'

export type DemoState = {
  wx: { connected: boolean; version: string; hwnd: number | null; offscreen: boolean; minimized: boolean }
  bot: { running: boolean; pid: number | null; paused: boolean }
  config: Record<string, any>
  logs: string
  knowledge: { enabled: boolean; docs: Array<Record<string, any>>; chunks: number; characters: number }
  promptCatalog: Record<string, string>
  personaQuickTemplates: Record<string, string>
}

const demoState: DemoState = {
  wx: { connected: true, version: '4.x', hwnd: 1247572, offscreen: false, minimized: false },
  bot: { running: false, pid: null, paused: false },
  config: {
    openai_api: { api_key: '', api_base: 'https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1', model: 'deepseek-v4.1-flash-1214', temperature: 0.7 },
    system_prompt: '你就是微信账号主人本人，正在用手机随手回好友微信。请用第一人称自然口语回复。',
    prompt_preset: '🌟 真人日常 · 随和自然 (默认)',
    whitelist_mode: true,
    whitelist: [],
    blacklist: ['微信团队', '文件传输助手', '腾讯新闻', '微信支付', '服务通知', '订阅号消息'],
    friend_personas: {},
    include_prefix: false,
    reply_prefix: '[AI自动回复] ',
    reply_delay_seconds: 0,
    check_interval_seconds: 0.8,
    enable_image_vision: true,
    enable_voice_to_text: false,
    knowledge_base: { enabled: true, top_k: 3, max_context_chars: 1800 },
  },
  logs: '05:20:14  控制中心已启动\n05:20:14  已检测到微信 4.x 主窗口\n05:20:15  等待 AI 守护进程启动\n',
  knowledge: { enabled: true, docs: [], chunks: 0, characters: 0 },
  promptCatalog: {
    '🌟 真人日常 · 随和自然 (默认)': '你就是微信账号主人本人，正在用手机随手回好友微信。请用第一人称自然口语回复，像平时和熟人发微信一样轻松接地气。',
    '✏️ 自由定制': '你就是微信账号主人本人，正在用手机自然回复好友消息。请用第一人称日常口语简短回应。',
  },
  personaQuickTemplates: { ...PERSONA_QUICK_TEMPLATES },
}

let bridge: WebChannelBridge | null = null
let stateListeners: Array<(state: DemoState) => void> = []
let logListeners: Array<(text: string) => void> = []
let toastListeners: Array<(text: string) => void> = []
let sandboxListeners: Array<(text: string) => void> = []

function parseState(raw: string | DemoState): DemoState {
  try { return typeof raw === 'string' ? JSON.parse(raw) as DemoState : raw } catch { return structuredClone(demoState) }
}
function notifyState(state: DemoState) { stateListeners.forEach((listener) => listener(state)) }
function notifyLog(text: string) { logListeners.forEach((listener) => listener(text)) }
function notifyToast(text: string) { toastListeners.forEach((listener) => listener(text)) }
function notifySandbox(text: string) { sandboxListeners.forEach((listener) => listener(text)) }

export function isNativeBridge() { return Boolean(window.qt?.webChannelTransport && window.QWebChannel) }

export function setupBridge(): Promise<DemoState> {
  return new Promise((resolve) => {
    let attempts = 0
    const connect = () => {
      if (!isNativeBridge()) {
        attempts += 1
        if (attempts < 30) {
          window.setTimeout(connect, 100)
        } else {
          resolve(structuredClone(demoState))
        }
        return
      }
      new window.QWebChannel!(window.qt!.webChannelTransport, (channel) => {
        bridge = channel.objects.appBridge
        bridge.stateChanged.connect((raw) => notifyState(parseState(raw)))
        bridge.logAppended.connect(notifyLog)
        bridge.toastRaised.connect(notifyToast)
        bridge.sandboxFinished.connect(notifySandbox)
        bridge.getState((raw) => resolve(parseState(raw)))
      })
    }
    connect()
  })
}

export function bindNativeBridge(instance: WebChannelBridge) {
  bridge = instance
  bridge.stateChanged.connect((raw) => notifyState(parseState(raw)))
  bridge.logAppended.connect(notifyLog)
  bridge.toastRaised.connect(notifyToast)
}

export function subscribeState(listener: (state: DemoState) => void) {
  stateListeners.push(listener)
  return () => { stateListeners = stateListeners.filter((item) => item !== listener) }
}
export function subscribeLog(listener: (text: string) => void) {
  logListeners.push(listener)
  return () => { logListeners = logListeners.filter((item) => item !== listener) }
}
export function subscribeToast(listener: (text: string) => void) {
  toastListeners.push(listener)
  return () => { toastListeners = toastListeners.filter((item) => item !== listener) }
}
export function subscribeSandbox(listener: (text: string) => void) {
  sandboxListeners.push(listener)
  return () => { sandboxListeners = sandboxListeners.filter((item) => item !== listener) }
}
export function refreshState(): Promise<DemoState> {
  if (!bridge) return Promise.resolve(structuredClone(demoState))
  return new Promise((resolve) => bridge!.getState((raw) => resolve(parseState(raw))))
}
export function saveConfig(config: Record<string, any>) {
  if (!bridge) { demoState.config = structuredClone(config); notifyState(structuredClone(demoState)); notifyToast('配置已保存到演示状态'); return true }
  return bridge.saveConfig(JSON.stringify(config))
}
export function invokeBotAction(action: 'startBot' | 'stopBot' | 'restartBot' | 'toggleOffscreen') {
  if (!bridge) {
    if (action === 'startBot') demoState.bot = { running: true, pid: 31840, paused: false }
    if (action === 'stopBot') demoState.bot = { running: false, pid: null, paused: false }
    if (action === 'toggleOffscreen') demoState.wx.offscreen = !demoState.wx.offscreen
    notifyState(structuredClone(demoState)); notifyToast(action === 'startBot' ? 'AI 守护进程已启动' : action === 'stopBot' ? 'AI 守护进程已停止' : '状态已更新'); return true
  }
  return bridge[action]()
}
export function runSandboxTest(sender: string, message: string, imagePath = ''): Promise<string> {
  if (!bridge) return new Promise((resolve) => setTimeout(() => resolve('演示模式已生成一条自然口语回复。\n\n[知识库：未命中]\n[耗时：0.42 秒]'), 700))
  return new Promise((resolve) => bridge!.runSandboxTest(sender, message, imagePath, resolve))
}

export function chooseKnowledgeFile(): Promise<string> {
  if (!bridge) return Promise.resolve('')
  return new Promise((resolve) => bridge!.chooseKnowledgeFile(resolve))
}

export function addKnowledgeFile(path: string) {
  if (!bridge) return false
  return bridge.addKnowledgeFile(path)
}

export function removeKnowledgeDocument(docId: string) {
  if (!bridge) return false
  return bridge.removeKnowledgeDocument(docId)
}

export function getPromptCatalog(): Promise<Record<string, string>> {
  if (!bridge) return Promise.resolve(structuredClone(demoState.promptCatalog))
  return new Promise((resolve) => bridge!.getPromptCatalog((raw) => {
    try {
      resolve((typeof raw === 'string' ? JSON.parse(raw) : raw) as Record<string, string>)
    } catch {
      resolve(structuredClone(demoState.promptCatalog))
    }
  }))
}

export function getPersonaQuickTemplates(): Promise<Record<string, string>> {
  if (!bridge) return Promise.resolve(structuredClone(demoState.personaQuickTemplates))
  return new Promise((resolve) => bridge!.getPersonaQuickTemplates((raw) => {
    try {
      const parsed = (typeof raw === 'string' ? JSON.parse(raw) : raw) as Record<string, string>
      resolve(parsed && typeof parsed === 'object' ? parsed : {})
    } catch {
      resolve(structuredClone(demoState.personaQuickTemplates))
    }
  }))
}

export function addKnowledgeNote(title: string, body: string) {
  if (!bridge) return false
  return bridge.addKnowledgeNote(title, body)
}

export function toggleKnowledgeDocument(docId: string, enabled: boolean) {
  if (!bridge) return false
  return bridge.toggleKnowledgeDocument(docId, enabled)
}

export function previewKnowledgeDocument(docId: string): Promise<string> {
  if (!bridge) return Promise.resolve('')
  return new Promise((resolve) => bridge!.previewKnowledgeDocument(docId, resolve))
}

export function searchKnowledge(query: string): Promise<string> {
  if (!bridge) return Promise.resolve('')
  return new Promise((resolve) => bridge!.searchKnowledge(query, resolve))
}

export function invokeNativeAction(action: 'openKnowledgeFolder' | 'openLogFile' | 'clearLogs' | 'createDesktopShortcut') {
  if (!bridge) return false
  return bridge[action]()
}

export function invokeWindowAction(action: 'startWindowDrag' | 'minimizeWindow' | 'toggleMaximizeWindow' | 'closeWindow') {
  if (!bridge) return false
  bridge[action]()
  return true
}
