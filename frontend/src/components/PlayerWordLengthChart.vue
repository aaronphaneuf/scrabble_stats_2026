<template>
  <div class="card">
    <h2>Word Length</h2>

    <div v-if="!chartData.labels.length">
      <p>No data yet.</p>
    </div>

    <div v-else class="chart-wrap">
      <Bar :data="chartData" :options="chartOptions" />
    </div>

    <p class="helper-text">x = word length, y = count</p>
  </div>
</template>

<script setup>
import { computed } from "vue";
import { Bar } from "vue-chartjs";
import {
  Chart as ChartJS,
  Title,
  Tooltip,
  Legend,
  BarElement,
  CategoryScale,
  LinearScale,
} from "chart.js";

ChartJS.register(
  Title,
  Tooltip,
  Legend,
  BarElement,
  CategoryScale,
  LinearScale
);

const props = defineProps({
  dataPoints: {
    type: Array,
    default: () => [],
  },
});

const sortedPoints = computed(() =>
  [...props.dataPoints].sort((a, b) => a.length - b.length)
);

/* 🔥 grayscale based on frequency */
const chartData = computed(() => {
  const maxCount = Math.max(
    ...sortedPoints.value.map((item) => item.count),
    1
  );

  return {
    labels: sortedPoints.value.map((item) => String(item.length)),
    datasets: [
      {
        label: "Count",
        data: sortedPoints.value.map((item) => item.count),

        backgroundColor: sortedPoints.value.map((item) => {
          const normalized = item.count / maxCount;

          const min = 140; // light grey
          const max = 60;  // dark grey

          const shade = Math.round(min - (min - max) * normalized);

          return `rgb(${shade}, ${shade}, ${shade})`;
        }),

        borderWidth: 0,
        borderRadius: 6,

        /* makes bars feel fuller */
        barPercentage: 0.9,
        categoryPercentage: 0.9,
      },
    ],
  };
});

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  animation: false,

  plugins: {
    legend: {
      display: false,
    },
  },

  scales: {
    x: {
      grid: {
        display: false, // cleaner look
      },
    },
    y: {
      beginAtZero: true,
      ticks: {
        precision: 0,
      },
      grid: {
        color: "rgba(0,0,0,0.05)", // subtle lines
      },
    },
  },
};
</script>
