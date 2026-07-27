<template>
  <header class="app-header">
    <div class="app-header__mark" :class="{ 'app-header__mark--live': status === 'loading' }" />
    <span class="app-header__wordmark">PAGE&nbsp;PULSE</span>
    <span class="app-header__tag">url audit</span>
  </header>

  <main class="app-main">
    <div class="panel">
      <PulseTrace :state="pulseState" />

      <ScanForm :loading="status === 'loading'" @scan="handleScan" />

      <p v-if="status === 'idle'" class="app-hint">
        Enter a URL to check its pulse — status, latency, and what it's serving.
      </p>

      <ResultPanel v-else-if="status === 'success'" :result="result" />
      <ErrorPanel v-else-if="status === 'error'" :message="error" />
    </div>
  </main>

  <footer class="app-footer">
    <span>
      Built for Digital Heroes Training Task ·
      <a href="https://digitalheroesco.com" target="_blank" rel="noopener noreferrer"
        >digitalheroesco.com</a
      >
    </span>
  </footer>
</template>

<script setup>
import { computed } from 'vue'
import PulseTrace from './components/PulseTrace.vue'
import ScanForm from './components/ScanForm.vue'
import ResultPanel from './components/ResultPanel.vue'
import ErrorPanel from './components/ErrorPanel.vue'
import { useAudit } from './composables/useAudit'

const { status, result, error, scan } = useAudit()

function handleScan(url) {
  scan(url)
}

const pulseState = computed(() => {
  if (status.value === 'loading') return 'scanning'
  if (status.value === 'error') return 'error'
  if (status.value === 'success') {
    const ms = result.value?.response_time_ms ?? 0
    if (ms < 200) return 'fast'
    if (ms < 800) return 'medium'
    return 'slow'
  }
  return 'idle'
})
</script>

<style scoped>
.app-header {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 1.5rem 2rem;
  border-bottom: 1px solid var(--border);
}

.app-header__mark {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: var(--signal);
  box-shadow: 0 0 0 3px var(--signal-dim);
}

.app-header__mark--live {
  animation: blink 1s ease-in-out infinite;
}

@keyframes blink {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.35;
  }
}

.app-header__wordmark {
  font-family: var(--font-mono);
  font-weight: 600;
  letter-spacing: 0.14em;
  font-size: 0.9rem;
}

.app-header__tag {
  font-family: var(--font-mono);
  font-size: 0.78rem;
  color: var(--text-faint);
}

.app-main {
  flex: 1;
  display: flex;
  justify-content: center;
  padding: 3rem 1.5rem 4rem;
}

.panel {
  width: 100%;
  max-width: 640px;
}

.app-hint {
  margin-top: 2rem;
  color: var(--text-muted);
  font-size: 0.95rem;
  text-align: center;
}

.app-footer {
  border-top: 1px solid var(--border);
  padding: 1.25rem 2rem;
  text-align: center;
  font-family: var(--font-mono);
  font-size: 0.78rem;
  color: var(--text-faint);
}

.app-footer a {
  color: var(--text-muted);
}

.app-footer a:hover {
  color: var(--signal);
}
</style>
