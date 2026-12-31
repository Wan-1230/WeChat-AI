<script setup lang="ts">
import { computed, ref } from 'vue'
import { Edit3, Plus, Save, Sparkles, Trash2, UserRound } from 'lucide-vue-next'
import Panel from '../components/Panel.vue'
import { useAppStore } from '../stores/app'
const app = useAppStore()
const selected = ref('默认人设')
const draft = ref('你就是微信账号主人本人，正在用手机随手回好友微信。请用第一人称自然口语回复，像平时和熟人发微信一样轻松接地气。')
const personas = computed(() => [{ name: '默认人设', detail: '全局生效 · 真人日常', tone: 'blue' }, ...Object.keys(app.state.config.friend_personas ?? {}).map((name) => ({ name, detail: '好友专属 · 已启用', tone: 'green' }))])
function add() { const name = `新好友 ${personas.value.length}`; app.state.config.friend_personas ??= {}; app.state.config.friend_personas[name] = ''; selected.value = name }
function save() { app.state.config.system_prompt = draft.value; app.saveConfig() }
</script>

<template><div class="personas-layout"><Panel title="角色库" subtitle="全局人设与好友专属策略"><template #tools><button class="text-button" @click="add"><Plus :size="14" /> 新增人设</button></template><div class="persona-list"><button v-for="item in personas" :key="item.name" class="persona-item" :class="{ selected: selected === item.name }" @click="selected = item.name"><span class="persona-avatar"><UserRound :size="16" /></span><span><b>{{ item.name }}</b><small>{{ item.detail }}</small></span><i :class="`state-${item.tone}`" /></button></div></Panel><Panel title="人设编辑器" subtitle="优先级越高的专属人设会覆盖全局语气" accent="violet"><div class="editor-head"><div class="editor-title"><span class="editor-icon"><Sparkles :size="17" /></span><div><b>{{ selected }}</b><small>当前正在编辑的回复人格</small></div></div><div class="editor-actions"><button class="icon-button"><Trash2 :size="15" /></button><button class="secondary-action small"><Edit3 :size="14" /> 编辑名称</button></div></div><textarea v-model="draft" class="prompt-editor" /><div class="editor-footer"><span>{{ draft.length }} 字 · 输出约束已启用</span><button class="primary-action" @click="save"><Save :size="15" /> 保存人设</button></div></Panel></div></template>
