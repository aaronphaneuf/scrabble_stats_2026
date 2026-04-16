<template>
  <div
    class="scrabble-tile"
    :class="tileSizeClass"
    :aria-label="`${displayLetter} worth ${score} points`"
  >
    <span class="scrabble-letter">{{ displayLetter }}</span>
    <span class="scrabble-score">{{ score }}</span>
  </div>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  letter: {
    type: String,
    required: true,
  },
  size: {
    type: String,
    default: "md",
  },
});

const SCORE_MAP = {
  A: 1, B: 3, C: 3, D: 2, E: 1, F: 4, G: 2, H: 4, I: 1,
  J: 8, K: 5, L: 1, M: 3, N: 1, O: 1, P: 3, Q: 10, R: 1,
  S: 1, T: 1, U: 1, V: 4, W: 4, X: 8, Y: 4, Z: 10,
  "": 0, "?": 0,
};

const normalizedLetter = computed(() => (props.letter || "").trim().toUpperCase());
const displayLetter = computed(() => normalizedLetter.value || "?");
const score = computed(() => SCORE_MAP[normalizedLetter.value] ?? 0);
const tileSizeClass = computed(() => `scrabble-tile--${props.size}`);
</script>

<style scoped>
.scrabble-tile {
  position: relative;
  border-radius: 10px;
  background: linear-gradient(180deg, #2b2f36 0%, #1d2127 100%);
  border: 2px solid #bfc4cc;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.12),
    0 2px 6px rgba(0, 0, 0, 0.2);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #f8fafc;
}

/* Shared typography */
.scrabble-letter,
.scrabble-score {
  font-weight: 700;
  line-height: 1;
}

/* 🔥 FIX: anchor score to bottom-right */
.scrabble-score {
  position: absolute;
  opacity: 0.9;
}

/* ---------- SMALL ---------- */

.scrabble-tile--sm {
  width: 44px;
  height: 44px;
}

.scrabble-tile--sm .scrabble-letter {
  font-size: 1.5rem;
}

.scrabble-tile--sm .scrabble-score {
  right: 4px;
  bottom: 3px;
  font-size: 0.55rem;
}

/* ---------- MEDIUM ---------- */

.scrabble-tile--md {
  width: 72px;
  height: 72px;
}

.scrabble-tile--md .scrabble-letter {
  font-size: 2.3rem;
}

.scrabble-tile--md .scrabble-score {
  right: 6px;
  bottom: 4px;
  font-size: 0.8rem;
}

/* ---------- LARGE ---------- */

.scrabble-tile--lg {
  width: 96px;
  height: 96px;
}

.scrabble-tile--lg .scrabble-letter {
  font-size: 3rem;
}

.scrabble-tile--lg .scrabble-score {
  right: 8px;
  bottom: 6px;
  font-size: 0.95rem;
}
</style>
