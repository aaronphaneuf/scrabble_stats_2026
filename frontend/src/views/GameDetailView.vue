<template>
  <section>
    <div v-if="loading">Loading...</div>

    <div v-else-if="game">
      <div class="page-header page-header-row">
        <div>
          <h1 class="tile-heading">
            <ScrabbleTile letter="G" size="md" />
            <span>ame on {{ game.played_on }}</span>
          </h1>
        </div>

        <router-link :to="`/games/${game.id}/edit`" class="secondary-link-button">
          Edit Game
        </router-link>
      </div>

      <div class="card">
        <h2>Score by Player</h2>
        <ul>
          <li v-for="row in game.score_by_player" :key="row.player_id">
            {{ row.player_name }} — {{ row.total_score }}
            <span
              v-if="game.winner && row.player_id === game.winner"
              class="badge winner-badge"
            >
              Winner
            </span>
          </li>
        </ul>
      </div>

      <div class="card" v-if="game.notes">
        <h2>Notes</h2>
        <p>{{ game.notes }}</p>
      </div>

      <div class="card">
        <h2>Plays</h2>
        <ul class="plays-list">
          <li v-for="play in game.plays" :key="play.id">
            <strong>Turn {{ play.turn }}</strong>
            - {{ play.player_name }}
            - {{ play.text }}
            - {{ play.score }}
            <span v-if="play.is_new_word" class="badge success">New Word</span>
          </li>
        </ul>
      </div>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { useRoute } from "vue-router";
import api from "../api/client";
import ScrabbleTile from "../components/ScrabbleTile.vue";

const route = useRoute();
const loading = ref(true);
const game = ref(null);

async function loadGame() {
  try {
    const response = await api.get(`games/${route.params.id}/`);
    game.value = response.data;
  } catch (error) {
    console.error("Failed to load game", error);
  } finally {
    loading.value = false;
  }
}

onMounted(loadGame);
</script>
