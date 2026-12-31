<script setup lang="ts">
import { computed, ref } from 'vue'
import { Check, Eye, EyeOff, Image, KeyRound, Mic, Save, Server, SlidersHorizontal, Sparkles } from 'lucide-vue-next'
import Panel from '../components/Panel.vue'
import { useAppStore } from '../stores/app'

const app = useAppStore()
const visible = ref(false)
const ignoredText = computed({
  get: () => (app.state.config.ignored_keywords ?? []).join('\n'),
  set: (value: string) => { app.state.config.ignored_keywords = value.split(/\r?\n/).map((item) => item.trim()).filter(Boolean) },
})
function cfg() {
  app.state.config.openai_api ??= {}
  return app.state.config.openai_api
}
</script>

<template>
  <div class="settings-layout">
    <Panel title="模型连接" subtitle="兼容 OpenAI 标准协议，保存后后台自动热加载">
      <div class="form-stack">
        <label><span><Server :size="14" /> API Base URL</span><input v-model="cfg().api_base" placeholder="https://api.example.com/v1" /></label>
        <label><span><KeyRound :size="14" /> API Key</span><div class="input-with-icon"><input v-model="cfg().api_key" :type="visible ? 'text' : 'password'" placeholder="填入模型服务密钥" /><button class="field-icon" @click="visible = !visible"><EyeOff v-if="!visible" :size="15" /><Eye v-else :size="15" /></button></div></label>
        <label><span><Sparkles :size="14" /> 模型 ID</span><input v-model="cfg().model" placeholder="deepseek-v4.1-flash-1214" /></label>
        <div class="config-hint">当前默认线路：Qwen Token Plan · deepseek-v4.1-flash-1214</div>
      </div>
    </Panel>

    <Panel title="回复行为" subtitle="控制回复节奏、输出格式和多模态能力">
      <div class="form-grid">
        <label><span><SlidersHorizontal :size="14" /> 温度 <small>{{ cfg().temperature }}</small></span><input v-model.number="cfg().temperature" type="range" min="0" max="2" step="0.1" /></label>
        <label><span>拟人回复延迟 <small>{{ app.state.config.reply_delay_seconds ?? 0 }} 秒</small></span><input v-model.number="app.state.config.reply_delay_seconds" type="range" min="0" max="10" step="0.5" /></label>
        <label><span>后台巡检间隔 <small>{{ app.state.config.check_interval_seconds ?? 0.8 }} 秒</small></span><input v-model.number="app.state.config.check_interval_seconds" type="range" min="0.3" max="5" step="0.1" /></label>
        <label class="toggle-row"><span><Image :size="14" /> 启用好友图片识别</span><button class="toggle" :class="{ on: app.state.config.enable_image_vision }" @click="app.state.config.enable_image_vision = !app.state.config.enable_image_vision"><i /></button></label>
        <label class="toggle-row"><span><Mic :size="14" /> 启用语音自动转文字</span><button class="toggle" :class="{ on: app.state.config.enable_voice_to_text }" @click="app.state.config.enable_voice_to_text = !app.state.config.enable_voice_to_text"><i /></button></label>
      </div>
    </Panel>

    <Panel title="输出格式与识别规则" subtitle="对应原项目中的前缀、忽略关键词和防误触设置">
      <div class="form-stack">
        <label class="toggle-row"><span>自动回复前添加前缀</span><button class="toggle" :class="{ on: app.state.config.include_prefix }" @click="app.state.config.include_prefix = !app.state.config.include_prefix"><i /></button></label>
        <label><span>前缀文本</span><input v-model="app.state.config.reply_prefix" placeholder="[AI自动回复] " /></label>
        <label><span>忽略关键词，每行一个</span><textarea v-model="ignoredText" class="keyword-editor" placeholder="按住鼠标&#10;语音输入文字&#10;按Enter发送" /></label>
      </div>
    </Panel>

    <Panel title="知识库检索参数" subtitle="这些参数会直接写入原项目 knowledge_base 配置">
      <div class="form-grid">
        <label><span>检索片段数 <small>{{ app.state.config.knowledge_base?.top_k ?? 3 }}</small></span><input v-model.number="app.state.config.knowledge_base.top_k" type="range" min="1" max="8" step="1" /></label>
        <label><span>上下文字符数 <small>{{ app.state.config.knowledge_base?.max_context_chars ?? 1800 }}</small></span><input v-model.number="app.state.config.knowledge_base.max_context_chars" type="range" min="500" max="6000" step="100" /></label>
        <label><span>直通阈值 <small>{{ app.state.config.knowledge_base?.direct_threshold ?? 3000 }}</small></span><input v-model.number="app.state.config.knowledge_base.direct_threshold" type="range" min="0" max="10000" step="100" /></label>
        <label class="toggle-row"><span>启用本地知识库</span><button class="toggle" :class="{ on: app.state.config.knowledge_base?.enabled !== false }" @click="app.state.config.knowledge_base.enabled = app.state.config.knowledge_base.enabled === false"><i /></button></label>
      </div>
    </Panel>

    <div class="save-bar"><div><Check :size="15" /> 修改只会写入本地配置文件</div><button class="primary-action" @click="app.saveConfig"><Save :size="16" /> 保存所有配置并生效</button></div>
  </div>
</template>

