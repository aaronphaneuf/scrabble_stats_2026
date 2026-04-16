<template>
  <div class="card">
    <h2>Games Played Per Month</h2>

    <div v-if="!chartData.labels.length">
      <p>No data yet.</p>
    </div>

    <div v-else class="chart-scroll-outer">
      <div class="chart-scroll-inner" :style="{ width: chartWidth }">
        <div class="chart-wrap chart-wrap--scrollable">
          <Bar :data="chartData" :options="chartOptions" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onBeforeUnmount } from "vue";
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

const isMobile = ref(false);

function updateIsMobile() {
  isMobile.value = window.innerWidth <= 768;
}

function monthKey(date) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  return `${year}-${month}`;
}

function monthLabel(key) {
  const [year, month] = key.split("-");
  const date = new Date(Number(year), Number(month) - 1, 1);
  return date.toLocaleString("en-CA", { month: "short", year: "numeric" });
}

function buildFilledMonths(points) {
  if (!points.length) return [];

  const sorted = [...points].sort((a, b) => a.month.localeCompare(b.month));
  const countsByMonth = Object.fromEntries(
    sorted.map((item) => [item.month, item.count])
  );

  const [startYear, startMonth] = sorted[0].month.split("-").map(Number);
  const [endYear, endMonth] = sorted[sorted.length - 1].month.split("-").map(Number);

  const current = new Date(startYear, startMonth - 1, 1);
  const end = new Date(endYear, endMonth - 1, 1);

  const filled = [];

  while (current <= end) {
    const key = monthKey(current);
    filled.push({
      month: key,
      label: monthLabel(key),
      count: countsByMonth[key] ?? 0,
    });
    current.setMonth(current.getMonth() + 1);
  }

  return filled;
}

const filledData = computed(() => buildFilledMonths(props.dataPoints));

const chartData = computed(() => ({
  labels: filledData.value.map((item) => item.label),
  datasets: [
    {
      label: "Games",
      data: filledData.value.map((item) => item.count),
      barPercentage: isMobile.value ? 0.9 : 0.8,
      categoryPercentage: isMobile.value ? 0.9 : 0.8,
    },
  ],
}));

const chartWidth = computed(() => {
  const monthCount = filledData.value.length;

  if (!monthCount) return "100%";

  if (isMobile.value) {
    const pxPerMonth = 34;
    const minWidth = 520;
    return `${Math.max(monthCount * pxPerMonth, minWidth)}px`;
  }

  if (monthCount <= 60) {
    return "100%";
  }

  return `${monthCount * 34}px`;
});

const chartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  animation: false,
  scales: {
    x: {
      ticks: {
        autoSkip: !isMobile.value,
        maxTicksLimit: isMobile.value ? 8 : undefined,
        maxRotation: isMobile.value ? 45 : 45,
        minRotation: isMobile.value ? 45 : 45,
        font: {
          size: isMobile.value ? 10 : 12,
        },
      },
    },
    y: {
      beginAtZero: true,
      ticks: {
        precision: 0,
        font: {
          size: isMobile.value ? 10 : 12,
        },
      },
    },
  },
  plugins: {
    legend: {
      display: false,
    },
  },
}));

onMounted(() => {
  updateIsMobile();
  window.addEventListener("resize", updateIsMobile);
});

onBeforeUnmount(() => {
  window.removeEventListener("resize", updateIsMobile);
});
</script>
