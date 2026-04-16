<template>
  <div class="wordcloud-page-scroll">
    <div ref="containerRef" class="full-player-wordcloud"></div>
  </div>
</template>

<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import * as d3 from "d3";
import cloud from "d3-cloud";

const props = defineProps({
  words: {
    type: Array,
    default: () => [],
  },
});

const containerRef = ref(null);
let resizeObserver = null;

function normalizeWords(words) {
  return [...words]
    .filter((item) => item && item.word && Number(item.count) > 0)
    .map((item) => ({
      text: String(item.word),
      value: Number(item.count),
    }))
    .sort((a, b) => b.value - a.value);
}

function greyForValue(value, maxValue) {
  const normalized = maxValue > 0 ? value / maxValue : 0;
  const min = 110;
  const max = 30;
  const shade = Math.round(min - (min - max) * normalized);
  return `rgb(${shade}, ${shade}, ${shade})`;
}

function renderCloud() {
  if (!containerRef.value) return;

  const el = containerRef.value;
  const width = el.clientWidth;
  const height = el.clientHeight;

  if (!width || !height) return;

  const words = normalizeWords(props.words);

  d3.select(el).selectAll("*").remove();

  if (!words.length) {
    d3.select(el)
      .append("div")
      .attr("class", "full-player-wordcloud-empty")
      .text("No word data yet.");
    return;
  }

  const maxValue = Math.max(...words.map((w) => w.value), 1);

  const fontSize = d3
    .scaleSqrt()
    .domain([Math.min(...words.map((w) => w.value)), maxValue])
    .range([18, 96]);

  const layout = cloud()
    .size([width, height])
    .words(
      words.map((w) => ({
        text: w.text,
        value: w.value,
        size: fontSize(w.value),
      }))
    )
    .padding(4)
    .rotate(() => {
      const angles = [-30, -15, 0, 15, 30];
      return angles[Math.floor(Math.random() * angles.length)];
    })
    .font("impact, Inter, system-ui, sans-serif")
    .fontSize((d) => d.size)
    .on("end", draw);

  layout.start();

  function draw(data) {
    const svg = d3
      .select(el)
      .append("svg")
      .attr("width", width)
      .attr("height", height)
      .attr("viewBox", `0 0 ${width} ${height}`);

    svg
      .append("g")
      .attr("transform", `translate(${width / 2}, ${height / 2})`)
      .selectAll("text")
      .data(data)
      .enter()
      .append("text")
      .style("font-family", "Inter, system-ui, sans-serif")
      .style("font-size", (d) => `${d.size}px`)
      .style("font-weight", (d) => (d.value >= maxValue * 0.6 ? 700 : 500))
      .style("fill", (d) => greyForValue(d.value, maxValue))
      .attr("text-anchor", "middle")
      .attr("transform", (d) => `translate(${d.x}, ${d.y}) rotate(${d.rotate})`)
      .text((d) => d.text)
      .append("title")
      .text((d) => `${d.text}: ${d.value}`);
  }
}

async function rerender() {
  await nextTick();
  renderCloud();
}

onMounted(async () => {
  await rerender();

  if (containerRef.value) {
    resizeObserver = new ResizeObserver(() => {
      renderCloud();
    });
    resizeObserver.observe(containerRef.value);
  }
});

watch(
  () => props.words,
  async () => {
    await rerender();
  },
  { deep: true }
);

onBeforeUnmount(() => {
  if (resizeObserver) {
    resizeObserver.disconnect();
  }
});
</script>

<style scoped>
.full-player-wordcloud {
  width: 100%;
  min-height: 75vh;
  height: 75vh;
  overflow: hidden;
  position: relative;
}

.full-player-wordcloud-empty {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #6b7280;
}
</style>
