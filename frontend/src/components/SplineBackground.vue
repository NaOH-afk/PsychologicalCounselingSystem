<template>
  <div class="spline-bg">
    <canvas ref="canvasRef" class="spline-canvas"></canvas>
    <div class="spline-overlay"></div>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { Application } from '@splinetool/runtime'

const canvasRef = ref(null)
let app = null

onMounted(async () => {
  const canvas = canvasRef.value
  if (!canvas) return

  app = new Application(canvas)
  await app.load('https://prod.spline.design/us3ALejTXl6usHZ7/scene.splinecode')
})

onBeforeUnmount(() => {
  try {
    app?.dispose?.()
  } catch (_) {
    // ignore dispose errors
  }
  app = null
})
</script>

<style scoped>
.spline-bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  pointer-events: auto;
}

.spline-canvas {
  display: block;
  width: 100%;
  height: 100%;
}

.spline-overlay {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background:
    linear-gradient(to right, rgba(0, 0, 0, 0.75), transparent 30%, transparent 70%, rgba(0, 0, 0, 0.75)),
    linear-gradient(to bottom, transparent 45%, rgba(0, 0, 0, 0.85));
}
</style>
