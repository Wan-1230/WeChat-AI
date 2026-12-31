<script setup lang="ts">
import { ArrowUpRight } from 'lucide-vue-next'
import type { Component } from 'vue'

defineProps<{ label: string; value: string; detail: string; tone?: 'green' | 'blue' | 'amber' | 'violet'; icon?: Component; trend?: string }>()
</script>

<template>
  <div class="metric-card glass-panel" :class="`tone-${tone ?? 'blue'}`">
    <div class="metric-top"><span>{{ label }}</span><component v-if="icon" :is="icon" :size="17" /></div>
    <strong>{{ value }}</strong>
    <div class="metric-bottom"><span>{{ detail }}</span><em v-if="trend"><ArrowUpRight :size="12" /> {{ trend }}</em></div>
  </div>
</template>
