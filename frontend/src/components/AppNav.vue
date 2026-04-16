<template>
  <header class="app-nav">
    <div class="nav-inner">
      <router-link to="/" class="brand brand-with-tile">
        <ScrabbleTile :letter="title[0]" size="sm" />
        <span class="brand-text">{{ title.slice(1) }}</span>
      </router-link>

      <nav class="nav-links">
        <router-link to="/">Dashboard</router-link>
        <router-link to="/players">Players</router-link>
        <router-link to="/games">Games</router-link>
        <router-link to="/games/new">Add Game</router-link>
      </nav>
    </div>
  </header>
</template>

<script setup>
import ScrabbleTile from "../components/ScrabbleTile.vue";

const title = "Scrabble Stats";
</script>
