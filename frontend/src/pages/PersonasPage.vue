<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import { Edit3, Plus, Save, Sparkles, Trash2, UserRound } from 'lucide-vue-next'
import Panel from '../components/Panel.vue'
import { useAppStore } from '../stores/app'
import { BUILTIN_PERSONAS, PERSONA_QUICK_TEMPLATES } from '../data/personas'

const app = useAppStore()
const selected = ref(Object.keys(BUILTIN_PERSONAS)[0])
const selectedKind = ref<'global' | 'friend'>('global')
const draft = ref('')
const newFriend = ref('')
const newFriendTemplate = ref('')
const editor = ref<HTMLTextAreaElement | null>(null)
const globalPersonas = computed(() => Object.keys(BUILTIN_PERSONAS))
const friendPersonas = computed(() => Object.keys(app.state.config.friend_personas ?? {}))
const quickTemplates = computed(() => Object.entries(PERSONA_QUICK_TEMPLATES))
const personas = computed(() => [
  ...globalPersonas.value.map((name) => ({ name, detail: '全局预设 · 原项目内置', tone: 'blue', kind: 'global' as const })),
  ...friendPersonas.value.map((name) => ({ name, detail: '好友专属 · 优先覆盖全局', tone: 'green', kind: 'friend' as const })),
])
function loadSelected() {
  if (selectedKind.value === 'global') {
    const savedPrompt = app.state.config.prompt_preset === selected.value ? app.state.config.system_prompt : ''
    draft.value = savedPrompt || BUILTIN_PERSONAS[selected.value as keyof typeof BUILTIN_PERSONAS] || ''
  }
  else draft.value = app.state.config.friend_personas?.[selected.value] ?? ''
}
watch(() => [app.state.config.prompt_preset, app.state.config.system_prompt], () => {
  if (selectedKind.value === 'global') loadSelected()
}, { immediate: true })
watch(() => app.state.config.friend_personas, loadSelected, { deep: true })
watch(quickTemplates, (items) => {
  if (!newFriendTemplate.value && items.length) newFriendTemplate.value = items[0][0]
}, { immediate: true })
function select(item: { name: string; kind: 'global' | 'friend' }) { selected.value = item.name; selectedKind.value = item.kind; loadSelected() }
function addFriend() {
  const name = newFriend.value.trim()
  if (!name) return
  app.state.config.friend_personas ??= {}
  if (app.state.config.friend_personas[name] && !window.confirm(`好友【${name}】已经有人设，是否覆盖？`)) return
  app.state.config.friend_personas[name] = PERSONA_QUICK_TEMPLATES[newFriendTemplate.value as keyof typeof PERSONA_QUICK_TEMPLATES] ?? '请用自然、简短、有来有回的微信口语回复。'
  newFriend.value = ''
  select({ name, kind: 'friend' })
  app.saveConfig()
}
function removeFriend() {
  if (selectedKind.value !== 'friend') return
  delete app.state.config.friend_personas[selected.value]
  selected.value = globalPersonas.value[0] ?? '✏️ 自由定制'
  selectedKind.value = 'global'
  loadSelected()
  app.saveConfig()
}
function save() {
  if (selectedKind.value === 'global') {
    app.state.config.system_prompt = draft.value
    app.state.config.prompt_preset = selected.value
    if (selected.value === '✏️ 自由定制') app.state.config.custom_prompt = draft.value
  } else {
    app.state.config.friend_personas ??= {}
    app.state.config.friend_personas[selected.value] = draft.value
  }
  app.saveConfig()
}
function focusEditor() {
  nextTick(() => editor.value?.focus())
}
</script>
<template>
  <div class="personas-layout">
    <Panel title="角色库" :subtitle="`原项目内置的全部全局人设与好友专属策略 · 全局预设 ${globalPersonas.length} 套`">
      <div class="persona-list"><button v-for="item in personas" :key="`${item.kind}-${item.name}`" class="persona-item" :class="{ selected: selected === item.name && selectedKind === item.kind }" @click="select(item)"><span class="persona-avatar"><UserRound :size="16" /></span><span><b>{{ item.name }}</b><small>{{ item.detail }}</small></span><i :class="`state-${item.tone}`" /></button></div>
      <div class="inline-add persona-add"><input v-model="newFriend" placeholder="输入好友备注名" @keyup.enter="addFriend" /><select v-model="newFriendTemplate" aria-label="好友人设快速模板"><option v-for="[name] in quickTemplates" :key="name" :value="name">{{ name }}</option></select><button class="secondary-action small" @click="addFriend"><Plus :size="14" /> 新增专属人设</button></div>
    </Panel>
    <Panel title="人设编辑器" subtitle="全局预设可直接修改，好友专属人设会优先覆盖全局语气">
      <div class="editor-head"><div class="editor-title"><span class="editor-icon"><Sparkles :size="17" /></span><div><b>{{ selected }}</b><small>{{ selectedKind === 'global' ? '原项目全局人设' : '好友备注名命中的专属人设' }}</small></div></div><div class="editor-actions"><button v-if="selectedKind === 'friend'" class="icon-button" aria-label="删除人设" @click="removeFriend"><Trash2 :size="15" /></button><button class="secondary-action small" @click="focusEditor"><Edit3 :size="14" /> 编辑内容</button></div></div>
      <textarea ref="editor" v-model="draft" class="prompt-editor" placeholder="在这里编辑人设词…" /><div class="editor-footer"><span>{{ draft.length }} 字 · {{ selectedKind === 'global' ? '切换预设不会丢失自由定制内容' : '命中后优先级高于全局人设' }}</span><button class="primary-action" @click="save"><Save :size="15" /> 保存人设</button></div>
    </Panel>
  </div>
</template>

