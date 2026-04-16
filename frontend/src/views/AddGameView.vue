<template>
  <section>
    <div class="page-header">
      <h1 class="tile-heading">
  <ScrabbleTile letter="A" size="md" />
  <span>dd Game</span>
</h1>
      <p>Enter players and plays.</p>
    </div>

    <GameForm mode="create" />
  </section>
</template>

<script setup>
import GameForm from "../components/GameForm.vue";
import ScrabbleTile from "../components/ScrabbleTile.vue";
</script>
