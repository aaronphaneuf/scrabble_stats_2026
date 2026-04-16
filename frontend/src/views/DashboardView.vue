<template>
  <section>
    <div class="page-header">
      <h1 class="tile-heading">
  <ScrabbleTile letter="D" size="md" />
  <span>ashboard</span>
</h1>
      <p>Quick look.</p>
    </div>

    <LoadingState v-if="loading" />

    <div v-else class="stats-grid">
      <StatCard label="Players" :value="playerCount" />
      <StatCard label="Games" :value="gameCount" />
      <StatCard
  label="Plays"
  :value="playCount.toLocaleString()"
/>    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from "vue";
import api from "../api/client";
import StatCard from "../components/StatCard.vue";
import LoadingState from "../components/LoadingState.vue";
import ScrabbleTile from "../components/ScrabbleTile.vue";

const loading = ref(true);
const playerCount = ref(0);
const gameCount = ref(0);
const playCount = ref(0);

async function loadDashboard() {
  try {
    const [playersRes, gamesRes, playsRes] = await Promise.all([
      api.get("players/"),
      api.get("games/"),
      api.get("plays/"),
    ]);

    playerCount.value = playersRes.data.length;
    gameCount.value = gamesRes.data.length;
    playCount.value = playsRes.data.length;
  } catch (error) {
    console.error("Failed to load dashboard", error);
  } finally {
    loading.value = false;
  }
}

onMounted(loadDashboard);
</script>
