<template>
  <div class="result">
    <div class="result__stats">
      <div class="stat" :class="statusClass">
        <span class="stat__label">Status</span>
        <span class="stat__value">{{ result.status_code }}</span>
      </div>
      <div class="stat" :class="latencyClass">
        <span class="stat__label">Latency</span>
        <span class="stat__value">{{ result.response_time_ms }}<small>ms</small></span>
      </div>
      <div class="stat">
        <span class="stat__label">Size</span>
        <span class="stat__value">{{ sizeLabel }}</span>
      </div>
      <div class="stat">
        <span class="stat__label">Redirected</span>
        <span class="stat__value">{{ result.redirected ? 'Yes' : 'No' }}</span>
      </div>
    </div>

    <dl class="result__details">
      <template v-if="result.title">
        <dt>Title</dt>
        <dd>{{ result.title }}</dd>
      </template>
      <template v-if="result.meta_description">
        <dt>Description</dt>
        <dd>{{ result.meta_description }}</dd>
      </template>
      <template v-if="result.redirected">
        <dt>Final URL</dt>
        <dd class="mono">{{ result.final_url }}</dd>
      </template>
      <dt>Content type</dt>
      <dd class="mono">{{ result.content_type || '—' }}</dd>
      <dt>Server</dt>
      <dd class="mono">{{ result.server || 'Not disclosed' }}</dd>
      <dt>Encoding</dt>
      <dd class="mono">{{ result.encoding || '—' }}</dd>
      <dt>Scanned at</dt>
      <dd class="mono">{{ scannedAt }}</dd>
    </dl>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  result: { type: Object, required: true },
})

const statusClass = computed(() => {
  const code = props.result.status_code
  if (code >= 200 && code < 300) return 'stat--good'
  if (code >= 300 && code < 400) return 'stat--warn'
  return 'stat--bad'
})

const latencyClass = computed(() => {
  const ms = props.result.response_time_ms
  if (ms < 200) return 'stat--good'
  if (ms < 800) return 'stat--warn'
  return 'stat--bad'
})

const sizeLabel = computed(() => {
  const bytes = props.result.content_length
  if (bytes == null) return '—'
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
})

const scannedAt = computed(() => {
  if (!props.result.timestamp) return '—'
  try {
    return new Date(props.result.timestamp).toLocaleString()
  } catch {
    return props.result.timestamp
  }
})
</script>

<style scoped>
.result {
  margin-top: 2rem;
  animation: rise 0.35s ease both;
}

@keyframes rise {
  from {
    opacity: 0;
    transform: translateY(6px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.result__stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1px;
  background: var(--border);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
}

.stat {
  background: var(--surface);
  padding: 1rem 1.1rem;
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.stat__label {
  font-family: var(--font-mono);
  font-size: 0.68rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-muted);
}

.stat__value {
  font-family: var(--font-mono);
  font-size: 1.4rem;
  font-weight: 500;
  color: var(--text);
}

.stat__value small {
  font-size: 0.85rem;
  color: var(--text-muted);
  margin-left: 0.15rem;
}

.stat--good .stat__value {
  color: var(--good);
}

.stat--warn .stat__value {
  color: var(--warn);
}

.stat--bad .stat__value {
  color: var(--bad);
}

.result__details {
  margin: 1.5rem 0 0;
  display: grid;
  grid-template-columns: max-content 1fr;
  gap: 0.6rem 1.5rem;
}

.result__details dt {
  font-family: var(--font-mono);
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--text-muted);
  white-space: nowrap;
  padding-top: 0.1rem;
}

.result__details dd {
  margin: 0;
  color: var(--text);
  word-break: break-word;
}

.result__details dd.mono {
  font-family: var(--font-mono);
  font-size: 0.9rem;
  color: var(--text-muted);
}

@media (max-width: 640px) {
  .result__stats {
    grid-template-columns: repeat(2, 1fr);
  }

  .result__details {
    grid-template-columns: 1fr;
    gap: 0.15rem 0;
  }

  .result__details dt {
    margin-top: 0.6rem;
  }
}
</style>
