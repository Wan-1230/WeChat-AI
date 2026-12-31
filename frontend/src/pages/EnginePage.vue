<script setup lang="ts">
import { computed, ref } from 'vue'
import { Check, Eye, EyeOff, Image, KeyRound, Mic, Save, Server, SlidersHorizontal, Sparkles } from 'lucide-vue-next'
import Panel from '../components/Panel.vue'
import { useAppStore } from '../stores/app'
const app = useAppStore()
const visible = ref(false)
function cfg() { app.state.config.openai_api ??= {}; return app.state.config.openai_api }
</script>

<template>
  <div class="settings-layout"><Panel title="模型连接" subtitle="兼容 OpenAI 标准协议，保存后后台自动热加载" accent="blue"><div class="form-stack"><label><span><Server :size="14" /> API Base URL</span><input v-model="cfg().api_base" placeholder="https://api.example.com/v1" /></label><label><span><KeyRound :size="14" /> API Key</span><div class="input-with-icon"><input v-model="cfg().api_key" :type="visible ? 'text' : 'password'" placeholder="填入模型服务密钥" /><button class="field-icon"><EyeOff v-if="!visible" :size="15" /><Eye v-else :size="15" /></button></div></label><label><span><Sparkles :size="14" /> 模型 ID</span><input v-model="cfg().model" placeholder="mimo-v2.6-flash" /></label></div></Panel><Panel title="回复行为" subtitle="控制回复节奏与输出格式" accent="violet"><div class="form-grid"><label><span><SlidersHorizontal :size="14" /> 温度 <small>{{ cfg().temperature }}</small></span><input v-model.number="cfg().temperature" type="range" min="0" max="2" step="0.1" /></label><label><span>拟人回复延迟 <small>{{ app.state.config.reply_delay_seconds ?? 0 }} 秒</small></span><input v-model.number="app.state.config.reply_delay_seconds" type="range" min="0" max="8" step="0.5" /></label><label><span>后台巡检间隔 <small>{{ app.state.config.check_interval_seconds ?? 0.8 }} 秒</small></span><input v-model.number="app.state.config.check_interval_seconds" type="range" min="0.3" max="3" step="0.1" /></label><label class="toggle-row"><span><Image :size="14" /> 启用好友图片识别</span><button class="toggle" :class="{ on: app.state.config.enable_image_vision }" @click="app.state.config.enable_image_vision = !app.state.config.enable_image_vision"><i /></button></label><label class="toggle-row"><span><Mic :size="14" /> 启用语音自动转文字</span><button class="toggle" :class="{ on: app.state.config.enable_voice_to_text }" @click="app.state.config.enable_voice_to_text = !app.state.config.enable_voice_to_text"><i /></button></label></div></Panel><div class="save-bar"><div><Check :size="15" /> 修改只会写入本地配置文件</div><button class="primary-action" @click="app.saveConfig"><Save :size="16" /> 保存所有配置并生效</button></div></div>
</template>
