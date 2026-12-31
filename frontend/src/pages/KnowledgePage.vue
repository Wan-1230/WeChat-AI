<script setup lang="ts">
import { computed } from 'vue'
import { BookOpen, FileText, FolderOpen, Plus, Search, Trash2, UploadCloud } from 'lucide-vue-next'
import Panel from '../components/Panel.vue'
import { useAppStore } from '../stores/app'
const app = useAppStore(); const docs = computed(() => app.state.knowledge.docs ?? [])
</script>

<template><div class="knowledge-layout"><div class="knowledge-top"><MetricCardLite label="索引文档" :value="String(docs.length)" detail="份本地资料" :icon="FileText" /><MetricCardLite label="检索片段" :value="String(app.state.knowledge.chunks)" detail="已建立 BM25 索引" :icon="Search" /><MetricCardLite label="知识字符" :value="String(app.state.knowledge.characters)" detail="可挂载上下文" :icon="BookOpen" /></div><Panel title="本地知识库" subtitle="上传后自动解析，回复时按需检索"><template #tools><button class="primary-action small" @click="app.importKnowledge"><UploadCloud :size="14" /> 上传文档</button></template><div class="doc-table"><div class="doc-head"><span>文档名称</span><span>类型</span><span>状态</span><span>操作</span></div><div v-for="doc in docs" :key="doc.id" class="doc-row"><span><FileText :size="15" /> {{ doc.name }}</span><span>{{ doc.ext }}</span><span class="status-label green">已启用</span><button @click="app.deleteKnowledge(String(doc.id))"><Trash2 :size="14" /></button></div><div v-if="!docs.length" class="knowledge-empty"><div class="empty-orb"><BookOpen :size="25" /></div><h3>知识库还在等第一份资料</h3><p>上传 TXT、Markdown、DOCX、CSV 或 PDF，建立你的本地回复记忆。</p><button class="secondary-action" @click="app.importKnowledge"><Plus :size="15" /> 导入第一份资料</button></div></div></Panel></div></template>

<script lang="ts">
export default { components: { MetricCardLite: { props: ['label', 'value', 'detail', 'icon'], template: '<div class="metric-card glass-panel tone-blue"><div class="metric-top"><span>{{ label }}</span><component :is="icon" :size="17" /></div><strong>{{ value }}</strong><div class="metric-bottom"><span>{{ detail }}</span></div></div>' } } }
</script>
