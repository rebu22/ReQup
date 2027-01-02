<script setup>
import Landing from './Landing.vue'
import Dashboard from './Dashboard.vue'

const isApp = window.location.pathname.startsWith('/app')
</script>

<template>
  <Dashboard v-if="isApp" />
  <Landing v-else />
</template>
