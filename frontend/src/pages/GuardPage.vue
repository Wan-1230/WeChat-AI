<script setup lang="ts">
import { computed, ref } from 'vue'
import { Ban, Check, Plus, ShieldAlert, ShieldCheck, Trash2, Users } from 'lucide-vue-next'
import Panel from '../components/Panel.vue'
import { useAppStore } from '../stores/app'
const app = useAppStore()
const newAllowed = ref('')
const newBlocked = ref('')
const whitelist = computed(() => app.state.config.whitelist ?? [])
const blacklist = computed(() => app.state.config.blacklist ?? [])
function addTo(listName: 'whitelist' | 'blacklist', value: string) { const name = value.trim(); if (!name) return; app.state.config[listName] ??= []; if (!app.state.config[listName].includes(name)) app.state.config[listName].push(name); app.saveConfig() }
function addAllowed() { addTo('whitelist', newAllowed.value); newAllowed.value = '' }
function addBlocked() { addTo('blacklist', newBlocked.value); newBlocked.value = '' }
function remove(list: string[], value: string) { const index = list.indexOf(value); if (index >= 0) list.splice(index, 1); app.saveConfig() }
</script>
<template><div class="guard-layout"><div class="guard-banner glass-panel"><div class="guard-shield"><ShieldCheck :size="26" /></div><div><div class="eyebrow">当前策略</div><h2>{{ app.state.config.whitelist_mode === false ? '黑名单拦截模式' : '白名单物理防火墙' }}</h2><p>发送前二次校验，阻断群聊、服务号和未放行私聊。</p></div><button class="toggle large" :class="{ on: app.state.config.whitelist_mode !== false }" @click="app.state.config.whitelist_mode = app.state.config.whitelist_mode === false; app.saveConfig()"><i /></button></div><div class="guard-columns"><Panel title="允许回复" subtitle="只有名单内对象会触发自动回复" accent="green"><div class="add-row"><input v-model="newAllowed" placeholder="输入好友昵称" @keyup.enter="addAllowed" /><button class="primary-action small" @click="addAllowed"><Plus :size="14" /> 添加</button></div><div class="name-list"><div v-for="name in whitelist" :key="name" class="name-row"><span class="name-avatar"><Users :size="14" /></span><b>{{ name }}</b><button @click="remove(app.state.config.whitelist, name)"><Trash2 :size="14" /></button></div><div v-if="!whitelist.length" class="empty-state"><ShieldAlert :size="24" /><span>还没有放行好友</span><small>添加后，AI 才会处理对方消息</small></div></div></Panel><Panel title="明确阻断" subtitle="这些对象始终不会触发回复" accent="amber"><div class="add-row"><input v-model="newBlocked" placeholder="输入不允许回复的昵称" @keyup.enter="addBlocked" /><button class="secondary-action small" @click="addBlocked"><Ban :size="14" /> 加入黑名单</button></div><div class="name-list"><div v-for="name in blacklist" :key="name" class="name-row"><span class="name-avatar blocked"><Ban :size="14" /></span><b>{{ name }}</b><button @click="remove(app.state.config.blacklist, name)"><Trash2 :size="14" /></button><span class="blocked-label"><Check :size="12" /> 已拦截</span></div></div></Panel></div></div></template>

