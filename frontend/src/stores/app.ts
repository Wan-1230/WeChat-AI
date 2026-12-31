import { computed, reactive, ref } from 'vue'
import { defineStore } from 'pinia'
import { addKnowledgeFile, addKnowledgeNote, chooseKnowledgeFile, invokeBotAction, invokeNativeAction, previewKnowledgeDocument, refreshState, removeKnowledgeDocument, searchKnowledge, setupBridge, subscribeLog, subscribeSandbox, subscribeState, subscribeToast, toggleKnowledgeDocument, runSandboxTest as bridgeSandbox, saveConfig as persistConfig } from '../bridge'
import type { DemoState } from '../bridge'
import { BUILTIN_PERSONAS, PERSONA_QUICK_TEMPLATES } from '../data/personas'

export const useAppStore = defineStore('app', () => {
  const loaded = ref(false)
  const state = reactive<DemoState>({ wx: { connected: false, version: '', hwnd: null, offscreen: false, minimized: false }, bot: { running: false, pid: null, paused: false }, config: {}, logs: '', knowledge: { enabled: true, docs: [], chunks: 0, characters: 0 }, promptCatalog: {}, personaQuickTemplates: {} })
  const toasts = ref<Array<{ id: number; text: string }>>([])
  const activeRoute = ref('dashboard')
  const searchOpen = ref(false)
  const sandboxBusy = ref(false)
  const sandboxOutput = ref('')
  let toastId = 0
  const statusLabel = computed(() => state.bot.running ? (state.bot.paused ? '已暂停' : '运行中') : '待启动')
  const statusTone = computed(() => state.bot.running ? (state.bot.paused ? 'warning' : 'success') : 'neutral')
  function apply(next: DemoState) { state.wx = next.wx; state.bot = next.bot; state.config = next.config; state.logs = next.logs; state.knowledge = next.knowledge; state.promptCatalog = next.promptCatalog ?? state.promptCatalog; state.personaQuickTemplates = next.personaQuickTemplates ?? state.personaQuickTemplates }
  function toast(text: string) { const id = ++toastId; toasts.value.push({ id, text }); window.setTimeout(() => { toasts.value = toasts.value.filter((item) => item.id !== id) }, 3200) }
  async function init() {
    const initial = await setupBridge()
    initial.promptCatalog = { ...BUILTIN_PERSONAS }
    initial.personaQuickTemplates = { ...PERSONA_QUICK_TEMPLATES }
    apply(initial)
    subscribeState(apply)
    subscribeLog((text) => { state.logs += text })
    subscribeToast(toast)
    subscribeSandbox((text) => { sandboxOutput.value = text; sandboxBusy.value = false })
    loaded.value = true
  }
  async function refresh() { apply(await refreshState()) }
  function setRoute(route: string) { activeRoute.value = route }
  function saveConfig() { persistConfig(state.config); toast('配置已保存并生效') }
  function botAction(action: 'startBot' | 'stopBot' | 'restartBot' | 'toggleOffscreen') { invokeBotAction(action); window.setTimeout(refresh, 180) }
  async function sandbox(sender: string, message: string, imagePath = '') { sandboxBusy.value = true; sandboxOutput.value = ''; sandboxOutput.value = await bridgeSandbox(sender, message, imagePath); sandboxBusy.value = false }
  async function importKnowledge() {
    const path = await chooseKnowledgeFile()
    if (!path) return
    if (addKnowledgeFile(path)) {
      await refresh()
      toast('知识库文档已加入索引')
    }
  }
  async function deleteKnowledge(docId: string) {
    if (removeKnowledgeDocument(docId)) {
      await refresh()
      toast('知识库文档已删除')
    }
  }
  async function addNote(title: string, body: string) {
    if (addKnowledgeNote(title, body)) { await refresh(); toast('知识库笔记已保存') }
  }
  async function toggleDocument(docId: string, enabled: boolean) {
    if (toggleKnowledgeDocument(docId, enabled)) { await refresh(); toast(enabled ? '文档已启用' : '文档已停用') }
  }
  async function previewDocument(docId: string) { return previewKnowledgeDocument(docId) }
  async function knowledgeSearch(query: string) { return searchKnowledge(query) }
  function nativeAction(action: 'openKnowledgeFolder' | 'openLogFile' | 'clearLogs' | 'createDesktopShortcut') {
    if (invokeNativeAction(action)) { if (action === 'clearLogs') refresh(); toast(action === 'clearLogs' ? '日志已清空' : '操作已完成') }
  }
  return { state, loaded, toasts, activeRoute, searchOpen, sandboxBusy, sandboxOutput, statusLabel, statusTone, init, refresh, setRoute, saveConfig, botAction, sandbox, importKnowledge, deleteKnowledge, addNote, toggleDocument, previewDocument, knowledgeSearch, nativeAction }
})
