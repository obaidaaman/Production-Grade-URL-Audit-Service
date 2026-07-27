<template>
  <form class="scan-form" @submit.prevent="submit">
    <label class="scan-form__label" for="target-url">Target URL</label>
    <div class="scan-form__row">
      <input
        id="target-url"
        v-model.trim="url"
        type="text"
        inputmode="url"
        autocomplete="off"
        spellcheck="false"
        placeholder="https://example.com"
        class="scan-form__input"
        :disabled="loading"
      />
      <button type="submit" class="scan-form__button" :disabled="loading || !url">
        {{ loading ? 'Scanning…' : 'Scan' }}
      </button>
    </div>
  </form>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  loading: { type: Boolean, default: false },
})

const emit = defineEmits(['scan'])

const url = ref('')

function submit() {
  if (!url.value) return
  emit('scan', url.value)
}
</script>

<style scoped>
.scan-form__label {
  display: block;
  font-family: var(--font-mono);
  font-size: 0.72rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-muted);
  margin-bottom: 0.5rem;
}

.scan-form__row {
  display: flex;
  gap: 0.75rem;
}

.scan-form__input {
  flex: 1;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  color: var(--text);
  font-family: var(--font-mono);
  font-size: 0.95rem;
  padding: 0.85rem 1rem;
  transition:
    border-color 0.2s ease,
    background 0.2s ease;
}

.scan-form__input::placeholder {
  color: var(--text-faint);
}

.scan-form__input:hover:not(:disabled) {
  border-color: var(--border-strong);
}

.scan-form__input:focus {
  border-color: var(--signal);
}

.scan-form__input:disabled {
  opacity: 0.6;
}

.scan-form__button {
  background: var(--signal);
  color: #06201c;
  border: none;
  border-radius: var(--radius-sm);
  font-family: var(--font-display);
  font-weight: 600;
  font-size: 0.95rem;
  padding: 0 1.5rem;
  cursor: pointer;
  transition:
    filter 0.15s ease,
    transform 0.1s ease;
}

.scan-form__button:hover:not(:disabled) {
  filter: brightness(1.08);
}

.scan-form__button:active:not(:disabled) {
  transform: translateY(1px);
}

.scan-form__button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 520px) {
  .scan-form__row {
    flex-direction: column;
  }
}
</style>
