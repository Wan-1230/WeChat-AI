<script setup lang="ts">
defineProps<{ title: string; subtitle?: string; accent?: 'blue' | 'green' | 'amber' | 'violet' }>()
</script>

<template><section class="panel glass-panel" :class="`accent-${accent ?? 'blue'}`"><header class="panel-header"><div><h2>{{ title }}</h2><p v-if="subtitle">{{ subtitle }}</p></div><div class="panel-tools"><slot name="tools" /></div></header><div class="panel-body"><slot /></div></section></template>
