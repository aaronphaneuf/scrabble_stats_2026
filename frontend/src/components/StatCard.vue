<template>
  <div
    class="card stat-card"
    :class="{ 'stat-card--with-comparison': comparison }"
  >
    <p class="stat-label">{{ label }}</p>
    <p class="stat-value">{{ value }}</p>

    <div
      v-if="comparison"
      class="comparison-badge"
      :class="comparison.direction"
    >
      <span>
        {{
          comparison.direction === "up"
            ? "▲"
            : comparison.direction === "down"
              ? "▼"
              : "•"
        }}
      </span>
      <span>{{ comparison.percent }}%</span>
    </div>
  </div>
</template>

<script setup>
defineProps({
  label: {
    type: String,
    required: true,
  },
  value: {
    type: [String, Number],
    required: true,
  },
  comparison: {
    type: Object,
    default: null,
  },
});
</script>

<style scoped>
.stat-card {
  position: relative;
}

.stat-label {
  margin: 0 0 0.5rem;
  color: var(--muted-text, #6b7280);
  font-size: 0.9rem;
}

.stat-value {
  margin: 0;
  font-size: 1.8rem;
  font-weight: 700;
  line-height: 1.1;
}

.stat-card--with-comparison .stat-value {
  padding-right: 4.5rem;
}

.comparison-badge {
  position: absolute;
  right: 1rem;
  bottom: 1rem;
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  font-size: 0.85rem;
  font-weight: 700;
  line-height: 1;
}

.comparison-badge.up {
  color: #16a34a;
}

.comparison-badge.down {
  color: #dc2626;
}

.comparison-badge.flat {
  color: #6b7280;
}
</style>
