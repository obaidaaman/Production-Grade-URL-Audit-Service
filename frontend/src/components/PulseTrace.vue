<template>
  <svg
    class="pulse-trace"
    viewBox="0 0 600 120"
    preserveAspectRatio="none"
    role="img"
    :aria-label="ariaLabel"
  >
    <path :d="currentPath" class="pulse-trace__ghost" fill="none" />
    <path
      ref="pathEl"
      :d="currentPath"
      class="pulse-trace__line"
      :class="`pulse-trace__line--${state}`"
      :style="dashStyle"
      fill="none"
    />
  </svg>
</template>

<script setup>
import { ref, computed, watch, onMounted, nextTick } from 'vue'

const props = defineProps({
  // idle | scanning | fast | medium | slow | error
  state: { type: String, default: 'idle' },
})

// Each is one lap across a 600x120 box, baseline at y=60.
// "error" resolves to a flatline — a monitor with no pulse reads as down.
const PATHS = {
  idle: 'M0,60 L520,60 L534,52 L548,68 L562,60 L600,60',
  scanning:
    'M0,60 L80,60 L95,20 L110,100 L125,60 L205,60 L220,20 L235,100 L250,60 ' +
    'L330,60 L345,20 L360,100 L375,60 L455,60 L470,20 L485,100 L500,60 ' +
    'L580,60 L595,42 L600,60',
  fast: 'M0,60 L250,60 L262,48 L274,72 L286,60 L600,60',
  medium: 'M0,60 L200,60 L215,30 L230,90 L245,60 L400,60 L412,44 L424,76 L436,60 L600,60',
  slow:
    'M0,60 L120,60 L135,10 L150,110 L165,60 L280,60 L292,20 L304,100 L316,60 ' +
    'L400,60 L412,26 L424,94 L436,60 L560,60 L572,44 L584,76 L596,60 L600,60',
  error: 'M0,60 L280,60 L292,45 L304,75 L316,60 L600,60',
}

const LABELS = {
  idle: 'Waiting to scan',
  scanning: 'Scan in progress',
  fast: 'Fast response',
  medium: 'Moderate response',
  slow: 'Slow response',
  error: 'No pulse — scan failed',
}

const currentPath = computed(() => PATHS[props.state] ?? PATHS.idle)
const ariaLabel = computed(() => LABELS[props.state] ?? 'Pulse trace')

const pathEl = ref(null)
const pathLength = ref(1200)

async function measure() {
  await nextTick()
  if (pathEl.value) pathLength.value = pathEl.value.getTotalLength()
}

onMounted(measure)
watch(currentPath, measure)

const dashStyle = computed(() =>
  props.state === 'scanning' ? { '--dash': String(pathLength.value) } : {},
)
</script>

<style scoped>
.pulse-trace {
  width: 100%;
  height: 120px;
  display: block;
  overflow: visible;
}

.pulse-trace__ghost {
  stroke: var(--border-strong);
  stroke-width: 1.5;
  stroke-linecap: round;
  stroke-linejoin: round;
  vector-effect: non-scaling-stroke;
  opacity: 0.5;
}

.pulse-trace__line {
  stroke: var(--signal);
  stroke-width: 2.5;
  stroke-linecap: round;
  stroke-linejoin: round;
  vector-effect: non-scaling-stroke;
  transition: stroke 0.4s ease;
}

.pulse-trace__line--idle {
  opacity: 0.55;
  animation: breathe 3.2s ease-in-out infinite;
}

.pulse-trace__line--scanning {
  stroke-dasharray: var(--dash, 1200);
  animation: sweep 1.1s linear infinite;
}

.pulse-trace__line--fast {
  stroke: var(--good);
}

.pulse-trace__line--medium,
.pulse-trace__line--slow {
  stroke: var(--warn);
}

.pulse-trace__line--error {
  stroke: var(--bad);
  animation: fade 1.4s ease-in-out infinite;
}

@keyframes breathe {
  0%,
  100% {
    opacity: 0.4;
  }
  50% {
    opacity: 0.75;
  }
}

@keyframes sweep {
  from {
    stroke-dashoffset: var(--dash, 1200);
  }
  to {
    stroke-dashoffset: 0;
  }
}

@keyframes fade {
  0%,
  100% {
    opacity: 0.9;
  }
  50% {
    opacity: 0.45;
  }
}

@media (prefers-reduced-motion: reduce) {
  .pulse-trace__line {
    animation: none !important;
  }
}
</style>
