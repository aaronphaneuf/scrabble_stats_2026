<template>
  <section>
    <div class="page-header">
      <h1>Edit Game</h1>
      <p>Update plays, scores, and notes.</p>
    </div>

    <GameForm mode="edit" :game-id="route.params.id" />
  </section>
</template>

<script setup>
import { useRoute } from "vue-router";
import GameForm from "../components/GameForm.vue";

const route = useRoute();
</script>
