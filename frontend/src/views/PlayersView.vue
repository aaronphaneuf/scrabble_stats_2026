<template>
  <section>
    <div class="page-header">
      <h1 class="tile-heading">
  <ScrabbleTile letter="P" size="md" />
  <span>layers</span>
</h1>
    </div>

    <LoadingState v-if="loading" />

    <div v-else class="card-list">
      <router-link
        v-for="player in players"
        :key="player.id"
        :to="`/players/${player.id}`"
        class="card-link"
      >
        <div class="card">
          <h3>{{ player.name }}</h3>
          <p>{{ player.email || "No email" }}</p>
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
const players = ref([]);

async function loadPlayers() {
  try {
    const response = await api.get("players/");
    players.value = response.data;
  } catch (error) {
    console.error("Failed to load players", error);
  } finally {
    loading.value = false;
  }
}

onMounted(loadPlayers);
</script>
