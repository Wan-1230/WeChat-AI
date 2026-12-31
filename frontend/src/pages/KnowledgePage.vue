<script setup lang="ts">
import { computed, ref } from 'vue'
import { BookOpen, FileText, FolderOpen, Plus, Search, Trash2, UploadCloud, Eye, Power } from 'lucide-vue-next'
import Panel from '../components/Panel.vue'
import { useAppStore } from '../stores/app'
const app = useAppStore(); const docs = computed(() => app.state.knowledge.docs ?? [])
const query = ref('')
const result = ref('')
const noteTitle = ref('')
const noteBody = ref('')
const preview = ref('')
async function search() { result.value = await app.knowledgeSearch(query.value) }
async function previewDoc(id: string) { preview.value = await app.previewDocument(id) }
function addNote() { if (noteBody.value.trim()) { app.addNote(noteTitle.value, noteBody.value); noteTitle.value = ''; noteBody.value = '' } }
</script>

<template><div class="knowledge-layout"><div class="knowledge-top"><MetricCardLite label="索引文档" :value="String(docs.length)" detail="份本地资料" :icon="FileText" /><MetricCardLite label="检索片段" :value="String(app.state.knowledge.chunks)" detail="已建立 BM25 索引" :icon="Search" /><MetricCardLite label="知识字符" :value="String(app.state.knowledge.characters)" detail="可挂载上下文" :icon="BookOpen" /></div><Panel title="本地知识库" subtitle="上传、启停、预览和删除都直接操作原项目知识库"><template #tools><button class="secondary-action small" @click="app.nativeAction('openKnowledgeFolder')"><FolderOpen :size="14" /> 打开目录</button><button class="primary-action small" @click="app.importKnowledge"><UploadCloud :size="14" /> 上传文档</button></template><div class="doc-table"><div class="doc-head"><span>文档名称</span><span>类型</span><span>状态</span><span>操作</span></div><div v-for="doc in docs" :key="doc.id" class="doc-row"><span><FileText :size="15" /> {{ doc.name }}</span><span>{{ doc.ext }}</span><span class="status-label" :class="doc.enabled === false ? '' : 'green'">{{ doc.enabled === false ? '已停用' : '已启用' }}</span><div class="doc-actions"><button @click="app.toggleDocument(String(doc.id), doc.enabled === false)"><Power :size="14" /></button><button @click="previewDoc(String(doc.id))"><Eye :size="14" /></button><button @click="app.deleteKnowledge(String(doc.id))"><Trash2 :size="14" /></button></div></div><div v-if="!docs.length" class="knowledge-empty"><div class="empty-orb"><BookOpen :size="25" /></div><h3>知识库还在等第一份资料</h3><p>上传 TXT、Markdown、DOCX、CSV 或 PDF，建立你的本地回复记忆。</p><button class="secondary-action" @click="app.importKnowledge"><Plus :size="15" /> 导入第一份资料</button></div></div><div class="knowledge-tools"><label><span>检索测试</span><div class="search-line"><input v-model="query" placeholder="输入一个问题测试知识库召回" @keyup.enter="search" /><button class="secondary-action small" @click="search"><Search :size="14" /> 检索</button></div></label><pre v-if="result" class="knowledge-output">{{ result }}</pre><label><span>新建知识笔记</span><input v-model="noteTitle" placeholder="笔记标题" /><textarea v-model="noteBody" placeholder="输入要加入知识库的正文" /><button class="secondary-action small" @click="addNote"><Plus :size="14" /> 保存笔记</button></label><pre v-if="preview" class="knowledge-output">{{ preview }}</pre></div></Panel></div></template>

<script lang="ts">
export default { components: { MetricCardLite: { props: ['label', 'value', 'detail', 'icon'], template: '<div class="metric-card glass-panel tone-blue"><div class="metric-top"><span>{{ label }}</span><component :is="icon" :size="17" /></div><strong>{{ value }}</strong><div class="metric-bottom"><span>{{ detail }}</span></div></div>' } } }
</script>
