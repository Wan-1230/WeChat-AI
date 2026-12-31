<script setup lang="ts">
import { ref } from 'vue'
import { Bot, Clock3, ImagePlus, LoaderCircle, MessageSquareText, Send, Sparkles } from 'lucide-vue-next'
import Panel from '../components/Panel.vue'
import { useAppStore } from '../stores/app'
const app = useAppStore(); const sender = ref('测试好友'); const message = ref('今天的工作终于忙完了，想找个人聊聊天。')
function run() { if (message.value.trim()) app.sandbox(sender.value, message.value) }
</script>

<template><div class="sandbox-layout"><Panel title="输入一条消息" subtitle="不触碰真实微信，先在沙盒里验证人设和知识库"><div class="sandbox-form"><label><span>好友昵称</span><input v-model="sender" /></label><label><span>发送内容</span><textarea v-model="message" placeholder="输入一段待回复的微信消息" /></label><div class="sandbox-tools"><button class="secondary-action"><ImagePlus :size="15" /> 附带图片</button><button class="primary-action" :disabled="app.sandboxBusy" @click="run"><LoaderCircle v-if="app.sandboxBusy" class="spin" :size="15" /><Send v-else :size="15" /> {{ app.sandboxBusy ? '正在生成' : '触发 AI 拟真回复测试' }}</button></div></div></Panel><Panel title="回复预览" subtitle="输出会显示命中的人设、知识库和请求耗时" accent="green"><div class="sandbox-result" :class="{ filled: app.sandboxOutput }"><div v-if="!app.sandboxOutput" class="result-empty"><div class="result-icon"><Bot :size="25" /></div><h3>等待一次测试</h3><p>生成后的微信口语、命中策略和耗时会显示在这里。</p></div><template v-else><div class="result-badge"><Sparkles :size="14" /> GENERATED / LOCAL PREVIEW</div><pre>{{ app.sandboxOutput }}</pre><div class="result-meta"><span><MessageSquareText :size="14" /> 人设已加载</span><span><Clock3 :size="14" /> 请求完成</span></div></template></div></Panel></div></template>
