<template>
  <div class="card">
    <h2>Word Cloud</h2>
    <div v-if="!words.length">
      <p>No word data yet.</p>
    </div>
    <div v-else ref="cloudRef" class="word-cloud-wrap"></div>
  </div>
</template>

<script setup>
import { nextTick, onMounted, ref, watch } from "vue";
import WordCloud from "wordcloud";

const props = defineProps({
  words: {
    type: Array,
    default: () => [],
  },
  full: {
    type: Boolean,
    default: false,
  },
});

const cloudRef = ref(null);

function renderCloud() {
  if (!cloudRef.value || !props.words.length) return;

  cloudRef.value.innerHTML = "";

WordCloud(cloudRef.value, {
  list: props.words.map((item) => [item.word, item.count]),
  gridSize: 10,
  weightFactor: 10,
  backgroundColor: "#ffffff",
  rotateRatio: 0.2,

  color: function (word, weight) {
    const min = 80;   // lightest grey
    const max = 20;   // darkest grey

    // normalize weight (roughly)
    const normalized = Math.min(weight, 10) / 10;

    const shade = Math.round(min - (min - max) * normalized);

    return `rgb(${shade}, ${shade}, ${shade})`;
  },
});}

onMounted(async () => {
  await nextTick();
  renderCloud();
});

watch(
  () => props.words,
  async () => {
    await nextTick();
    renderCloud();
  },
  { deep: true }
);
</script>
