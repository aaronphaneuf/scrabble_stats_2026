<template>
  <section>
    <LoadingState v-if="loading" />

    <div v-else-if="player && stats">
      <div class="page-header">
        <div class="player-header">
          <div>
            <div class="player-name">
              <ScrabbleTile :letter="firstLetter" size="md" />
              <h1 class="player-name-text">{{ restOfName }}</h1>
            </div>
            <p>{{ player.email || "No email on file" }}</p>
          </div>
        </div>
      </div>

      <div class="card filter-card">
        <div class="filter-stack">
          <label>
            Filter by Year
            <select v-model="selectedYear" @change="handleYearChange">
              <option value="">All years</option>
              <option
                v-for="year in stats.available_years"
                :key="year"
                :value="String(year)"
              >
                {{ year }}
              </option>
            </select>
          </label>

          <label>
            Compare to Player
            <select v-model="comparePlayerId" @change="loadComparisonPlayer">
              <option value="">No comparison</option>
              <option
                v-for="compareOption in comparisonOptions"
                :key="compareOption.id"
                :value="String(compareOption.id)"
              >
                {{ compareOption.name }}
              </option>
            </select>
          </label>
        </div>

        <p v-if="comparisonPlayer" class="helper-text comparison-helper">
          Comparing {{ player.name }} against {{ comparisonPlayer.name }}
        </p>
      </div>

      <div class="stats-grid">
        <StatCard
          label="Games Played"
          :value="stats.games_played"
          :comparison="buildComparison(stats.games_played, compareStats?.games_played)"
        />
        <StatCard
          label="Games Won"
          :value="stats.games_won"
          :comparison="buildComparison(stats.games_won, compareStats?.games_won)"
        />
        <StatCard
          label="Win %"
          :value="stats.win_percentage"
          :comparison="buildComparison(stats.win_percentage, compareStats?.win_percentage)"
        />
        <StatCard
          label="Total Score"
          :value="formattedTotalScore"
          :comparison="buildComparison(stats.total_score, compareStats?.total_score)"
        />
      </div>

      <div class="stats-grid">
        <StatCard
          label="Passed"
          :value="`${stats.action_frequency.pass.actions} Times`"
          :comparison="
            buildComparison(
              stats.action_frequency.pass.actions,
              compareStats?.action_frequency?.pass?.actions
            )
          "
        />
        <StatCard
          label="Changed Letters"
          :value="`${stats.action_frequency.change.actions} Times`"
          :comparison="
            buildComparison(
              stats.action_frequency.change.actions,
              compareStats?.action_frequency?.change?.actions
            )
          "
        />
        <StatCard
          label="Unique Words"
          :value="stats.unique_words_count.toLocaleString()"
          :comparison="
            buildComparison(
              stats.unique_words_count,
              compareStats?.unique_words_count
            )
          "
        />
        <StatCard
          label="First Player %"
          :value="stats.first_player_percentage"
          :comparison="
            buildComparison(
              stats.first_player_percentage,
              compareStats?.first_player_percentage
            )
          "
        />
        <StatCard
          label="Avg Turns / Game"
          :value="stats.avg_turns_per_game"
          :comparison="
            buildComparison(
              stats.avg_turns_per_game,
              compareStats?.avg_turns_per_game
            )
          "
        />
      </div>

      <div class="stats-grid stats-grid--two">
        <StatCard
          label="Top Scoring Word"
          :value="formattedTopScoringWord"
        />
        <StatCard
          label="Longest Word"
          :value="formattedLongestWord"
        />
      </div>

      <PlayerGamesPerMonthChart :data-points="stats.played_frequency" />

      <PlayerWordLengthChart :data-points="stats.word_lengths" />

      <PlayerWordCloud :words="stats.word_cloud" />

      <div class="wordcloud-link">
        <router-link
          :to="`/players/${player.id}/wordcloud`"
          class="secondary-link"
        >
          View Full Word Cloud
        </router-link>
      </div>

      <div class="card">
        <h2>Top Words</h2>
        <ul v-if="stats.top_words.length">
          <li v-for="item in stats.top_words" :key="item.word">
            {{ item.word }} - {{ item.count }}
          </li>
        </ul>
        <p v-else>No words yet.</p>
      </div>

      <div class="card">
        <h2>Top 5 Removed Letters</h2>

        <ul v-if="stats.top_removed_letters.length">
          <li v-for="item in stats.top_removed_letters" :key="item.letter">
            {{ item.letter }} - {{ item.count }}
          </li>
        </ul>

        <p v-else>No removed letters yet.</p>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute } from "vue-router";
import api from "../api/client";
import LoadingState from "../components/LoadingState.vue";
import StatCard from "../components/StatCard.vue";
import PlayerGamesPerMonthChart from "../components/PlayerGamesPerMonthChart.vue";
import PlayerWordCloud from "../components/PlayerWordCloud.vue";
import ScrabbleTile from "../components/ScrabbleTile.vue";
import PlayerWordLengthChart from "../components/PlayerWordLengthChart.vue";

const route = useRoute();

const loading = ref(true);
const player = ref(null);
const stats = ref(null);
const players = ref([]);
const compareStats = ref(null);
const selectedYear = ref("");
const comparePlayerId = ref("");

const firstLetter = computed(() => {
  if (!player.value?.name) return "?";
  return player.value.name.trim().charAt(0).toUpperCase();
});

const restOfName = computed(() => {
  if (!player.value?.name) return "";
  return player.value.name.trim().slice(1);
});

const formattedTotalScore = computed(() => {
  const value = stats.value?.total_score ?? 0;
  return Number(value).toLocaleString();
});

const formattedTopScoringWord = computed(() => {
  const word = stats.value?.top_scoring_word;
  if (!word) return "No data";
  return `${word.word} (${word.score})`;
});

const formattedLongestWord = computed(() => {
  const word = stats.value?.longest_word;
  if (!word) return "No data";
  return `${word.word} (${word.length})`;
});

const comparisonOptions = computed(() => {
  if (!player.value) return [];
  return players.value.filter((p) => p.id !== player.value.id);
});

const comparisonPlayer = computed(() => {
  if (!comparePlayerId.value) return null;
  return (
    comparisonOptions.value.find(
      (p) => String(p.id) === String(comparePlayerId.value)
    ) || null
  );
});

function buildComparison(currentValue, otherValue) {
  if (!comparePlayerId.value || otherValue === undefined || otherValue === null) {
    return null;
  }

  const current = Number(currentValue);
  const other = Number(otherValue);

  if (!Number.isFinite(current) || !Number.isFinite(other)) {
    return null;
  }

  if (current === other) {
    return {
      direction: "flat",
      percent: 0,
    };
  }

  if (other === 0) {
    return {
      direction: current > 0 ? "up" : "flat",
      percent: current > 0 ? 100 : 0,
    };
  }

  const percent = Math.round((Math.abs(current - other) / Math.abs(other)) * 100);

  return {
    direction: current > other ? "up" : "down",
    percent,
  };
}

async function loadComparisonPlayer() {
  if (!comparePlayerId.value) {
    compareStats.value = null;
    return;
  }

  try {
    const response = await api.get(`players/${comparePlayerId.value}/stats/`, {
      params: selectedYear.value ? { year: selectedYear.value } : {},
    });

    compareStats.value = response.data;
  } catch (error) {
    console.error("Failed to load comparison player stats", error);
    compareStats.value = null;
  }
}

async function handleYearChange() {
  await loadPlayer();
  await loadComparisonPlayer();
}

async function loadPlayer() {
  loading.value = true;

  try {
    const id = route.params.id;

    const [playerRes, statsRes, playersRes] = await Promise.all([
      api.get(`players/${id}/`),
      api.get(`players/${id}/stats/`, {
        params: selectedYear.value ? { year: selectedYear.value } : {},
      }),
      api.get("players/"),
    ]);

    player.value = playerRes.data;
    stats.value = statsRes.data;
    players.value = playersRes.data;
  } catch (error) {
    console.error("Failed to load player", error);
  } finally {
    loading.value = false;
  }
}

onMounted(loadPlayer);
</script>

<style scoped>
.filter-stack {
  display: grid;
  gap: 1rem;
}

.comparison-helper {
  margin-top: 0.75rem;
}

@media (min-width: 700px) {
  .filter-stack {
    grid-template-columns: repeat(2, minmax(0, 260px));
    align-items: end;
  }
}
</style>
