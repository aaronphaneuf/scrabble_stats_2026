<template>
  <section>
    <div class="page-header">
      <h1>{{ player?.name || "Player" }} - Word Cloud</h1>
      <router-link :to="`/players/${player?.id}`" class="secondary-link">
        ← Back to Player
      </router-link>
    </div>

    <LoadingState v-if="loading" />

    <div v-else-if="player && stats" class="full-wordcloud-page">
<div class="card full-wordcloud-shell">
  <FullPlayerWordCloud :words="stats.word_cloud" />
</div>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { useRoute } from "vue-router";
import api from "../api/client";
import LoadingState from "../components/LoadingState.vue";
import PlayerWordCloud from "../components/PlayerWordCloud.vue";
import FullPlayerWordCloud from "../components/FullPlayerWordCloud.vue";

const route = useRoute();

const loading = ref(true);
const player = ref(null);
const stats = ref(null);

async function loadData() {
  loading.value = true;

  try {
    const id = route.params.id;

    const [playerRes, statsRes] = await Promise.all([
      api.get(`players/${id}/`),
      api.get(`players/${id}/stats/`),
    ]);

    player.value = playerRes.data;
    stats.value = statsRes.data;
  } catch (error) {
    console.error("Failed to load full word cloud view", error);
  } finally {
    loading.value = false;
  }
}

onMounted(loadData);
</script>
