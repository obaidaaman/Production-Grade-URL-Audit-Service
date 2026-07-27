<template>
  <div class="error-panel" role="alert">
    <span class="error-panel__mark">✕</span>
    <p class="error-panel__message">{{ message }}</p>
  </div>
</template>

<script setup>
defineProps({
  message: { type: String, required: true },
})
</script>

<style scoped>
.error-panel {
  margin-top: 2rem;
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  background: var(--bad-dim);
  border: 1px solid rgba(232, 96, 76, 0.35);
  border-radius: var(--radius);
  padding: 1rem 1.2rem;
  animation: rise 0.3s ease both;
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

.error-panel__mark {
  color: var(--bad);
  font-family: var(--font-mono);
  font-weight: 600;
  line-height: 1.5;
}

.error-panel__message {
  margin: 0;
  color: var(--text);
  line-height: 1.5;
}
</style>
