<template>
  <section>
    <div class="page-header">
      <h1 class="tile-heading">
  <ScrabbleTile letter="G" size="md" />
  <span>ames</span>
</h1>
    </div>

    <LoadingState v-if="loading" />

    <div v-else class="card-list">
      <router-link
        v-for="game in games"
        :key="game.id"
        :to="`/games/${game.id}`"
        class="card-link"
      >
        <div class="card">
          <h3>{{ game.played_on }}</h3>
          <p>Winner: {{ game.winner_name || "None" }}</p>
          <p>Players: {{ game.player_count }}</p>
        </div>
      </router-link>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from "vue";
import api from "../api/client";
import LoadingState from "../components/LoadingState.vue";
import ScrabbleTile from "../components/ScrabbleTile.vue";

const loading = ref(true);
const games = ref([]);

async function loadGames() {
  try {
    const response = await api.get("games/");
    games.value = response.data;
  } catch (error) {
    console.error("Failed to load games", error);
  } finally {
    loading.value = false;
  }
}

onMounted(loadGames);
</script>
