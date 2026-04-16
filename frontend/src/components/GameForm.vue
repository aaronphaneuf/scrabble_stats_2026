<template>
  <section>
    <form class="form-layout" @submit.prevent="submitForm">
      <div class="card">
        <h2>{{ submitLabel }}</h2>

        <div class="form-stack">
          <label>
            Date Played
            <input v-model="form.played_on" type="date" required />
          </label>

          <label>
            Notes
            <textarea v-model="form.notes" rows="3" />
          </label>
        </div>

        <p v-if="draftStatus && mode === 'create'" class="draft-status">
          {{ draftStatus }}
        </p>

        <div v-if="mode === 'create'" class="form-actions top-actions">
          <button
            type="button"
            class="secondary-button"
            @click="discardDraftAndReset"
          >
            Clear Draft
          </button>
        </div>
      </div>

      <div class="card">
        <h2>Players</h2>

        <div class="checkbox-grid">
          <label
            v-for="player in players"
            :key="player.id"
            class="checkbox-row"
          >
            <input
              v-model="form.player_ids"
              type="checkbox"
              :value="player.id"
            />
            <span>{{ player.name }}</span>
          </label>
        </div>

        <p class="helper-text">Select at least two players.</p>
      </div>

      <div class="card">
        <div class="section-header">
          <h2>Plays</h2>
                  </div>

        <div v-if="!form.plays.length" class="empty-state">
          No plays yet. Add the first play to begin.
        </div>

        <div v-else>
          <div class="plays-table-wrapper desktop-only">
            <table class="plays-table">
              <thead>
                <tr>
                  <th>Turn</th>
                  <th>Player</th>
                  <th>Word / Action</th>
                  <th>Score</th>
                  <th>New Word</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(play, index) in form.plays" :key="play.localKey">
                  <td>
                    <input
                      v-model.number="play.turn"
                      type="number"
                      min="1"
                      class="table-input"
                    />
                  </td>
                  <td>
                    <select
                      v-model.number="play.player"
                      class="table-input"
                      @change="handleWordBlur(play)"
                    >
                      <option :value="null">Select player</option>
                      <option
                        v-for="player in selectedPlayers"
                        :key="player.id"
                        :value="player.id"
                      >
                        {{ player.name }}
                      </option>
                    </select>
                  </td>
                  <td>
                    <input
                      v-model="play.text"
                      type="text"
                      class="table-input"
                      placeholder="Enter word, pass, change..."
                      @blur="handleWordBlur(play)"
                    />
                  </td>
                  <td>
                    <input
                      v-model.number="play.score"
                      type="number"
                      class="table-input"
                    />
                  </td>
                  <td>
                    <span v-if="play.isCheckingWord" class="badge muted">
                      Checking...
                    </span>
                    <span
                      v-else-if="play.isNewWord === true"
                      class="badge success"
                    >
                      New
                    </span>
                    <span
                      v-else-if="play.isNewWord === false"
                      class="badge neutral"
                    >
                      Seen before
                    </span>
                  </td>
                  <td>
                    <button
                      type="button"
                      class="danger-button"
                      @click="removePlayRow(index)"
                    >
                      Remove
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="mobile-only play-card-list">
            <div
              v-for="(play, index) in form.plays"
              :key="play.localKey"
              class="play-entry-card"
            >
              <div class="play-card-header">
                <strong>Play {{ index + 1 }}</strong>
                <button
                  type="button"
                  class="danger-button"
                  @click="removePlayRow(index)"
                >
                  Remove
                </button>
              </div>

              <div class="form-stack">
                <label>
                  Turn
                  <input
                    v-model.number="play.turn"
                    type="number"
                    min="1"
                  />
                </label>

                <label>
                  Player
                  <select
                    v-model.number="play.player"
                    @change="handleWordBlur(play)"
                  >
                    <option :value="null">Select player</option>
                    <option
                      v-for="player in selectedPlayers"
                      :key="player.id"
                      :value="player.id"
                    >
                      {{ player.name }}
                    </option>
                  </select>
                </label>

                <label>
                  Word / Action
                  <input
                    v-model="play.text"
                    type="text"
                    placeholder="Enter word, pass, change..."
                    @blur="handleWordBlur(play)"
                  />
                </label>

                <label>
                  Score
                  <input
                    v-model.number="play.score"
                    type="number"
                  />
                </label>

                <div>
                  <span v-if="play.isCheckingWord" class="badge muted">
                    Checking...
                  </span>
                  <span
                    v-else-if="play.isNewWord === true"
                    class="badge success"
                  >
                    New word
                  </span>
                  <span
                    v-else-if="play.isNewWord === false"
                    class="badge neutral"
                  >
                    Seen before
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <p class="helper-text">
        Rows are editable before save, and also when editing an existing game. <br>
          Passing = pass (0 points), Changing Letters = change (0 points), Removing Letters = letter
          (-points).
        </p>
        <button type="button" class="secondary-button" @click="addPlayRow">
            Add Play
          </button>

      </div>

      <div
        v-if="newWordNotice.visible"
        class="card notice-card"
      >
        <h3>New Word</h3>
        <p>
          <strong>{{ newWordNotice.playerName }}</strong> has not played
          <strong>{{ newWordNotice.word }}</strong> before.
        </p>
        <button
          type="button"
          class="secondary-button"
          @click="clearNewWordNotice"
        >
          Dismiss
        </button>
      </div>

      <div class="card">
        <h2>Running Totals</h2>

        <div v-if="selectedPlayers.length" class="score-grid">
          <div
            v-for="player in selectedPlayers"
            :key="player.id"
            class="score-card"
          >
            <p class="score-player">{{ player.name }}</p>
            <p class="score-total">{{ scoreTotals[player.id] || 0 }}</p>
          </div>
        </div>

        <p v-else class="helper-text">Select players to see totals.</p>

        <div class="winner-preview">
          <strong>Winner Preview:</strong>
          <span v-if="winnerPreview">
            {{ winnerPreview.name }} ({{ winnerPreview.score }})
          </span>
          <span v-else>No winner yet</span>
        </div>
      </div>

      <div class="form-actions">
        <button type="submit" :disabled="submitting">
          {{ submitting ? savingLabel : submitLabel }}
        </button>
      </div>

      <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>
      <p v-if="successMessage" class="success-text">{{ successMessage }}</p>
    </form>
  </section>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { useRouter } from "vue-router";
import api from "../api/client";

function makeLocalKey() {
  if (
    typeof globalThis.crypto !== "undefined" &&
    typeof globalThis.crypto.randomUUID === "function"
  ) {
    return globalThis.crypto.randomUUID();
  }

  return `${Date.now()}-${Math.random().toString(36).slice(2, 11)}`;
}

const props = defineProps({
  mode: {
    type: String,
    default: "create",
  },
  gameId: {
    type: [String, Number, null],
    default: null,
  },
});

const router = useRouter();
const mode = props.mode;

const STORAGE_KEY =
  props.mode === "edit"
    ? `scrabble-game-draft-edit-${props.gameId}`
    : "scrabble-game-draft-new";

const players = ref([]);
const submitting = ref(false);
const errorMessage = ref("");
const successMessage = ref("");
const hasRestoredDraft = ref(false);
const isLoaded = ref(false);
const justSaved = ref(false);
const draftStatus = ref("");
const draftSavedAt = ref(null);

const form = ref({
  played_on: "",
  notes: "",
  player_ids: [],
  plays: [],
});

const newWordNotice = ref({
  visible: false,
  playerName: "",
  word: "",
});

const submitLabel = computed(() =>
  props.mode === "edit" ? "Save Changes" : "Create Game"
);

const savingLabel = computed(() =>
  props.mode === "edit" ? "Saving..." : "Creating..."
);

const selectedPlayers = computed(() =>
  players.value.filter((player) => form.value.player_ids.includes(player.id))
);

const scoreTotals = computed(() => {
  const totals = {};

  for (const player of selectedPlayers.value) {
    totals[player.id] = 0;
  }

  for (const play of form.value.plays) {
    const playerId = Number(play.player);
    const score = Number(play.score) || 0;

    if (!playerId) continue;

    if (!(playerId in totals)) {
      totals[playerId] = 0;
    }

    totals[playerId] += score;
  }

  return totals;
});

const winnerPreview = computed(() => {
  const entries = Object.entries(scoreTotals.value);

  if (!entries.length) return null;

  const sorted = [...entries].sort((a, b) => b[1] - a[1]);
  const topScore = sorted[0][1];
  const tied = sorted.filter((entry) => entry[1] === topScore);

  if (tied.length !== 1) {
    return { name: "Tie", score: topScore };
  }

  const winnerId = Number(sorted[0][0]);
  const player = players.value.find((p) => p.id === winnerId);

  if (!player) return null;

  return {
    name: player.name,
    score: topScore,
  };
});

function buildPlayRow(play = {}) {
  return {
    id: play.id ?? null,
    localKey: `${play.id ?? "new"}-${makeLocalKey()}`,
    turn: play.turn ?? form.value.plays.length + 1,
    player: play.player ?? null,
    text: play.text ?? "",
    score: play.score ?? 0,
    isNewWord:
      typeof play.is_new_word === "boolean"
        ? play.is_new_word
        : (typeof play.isNewWord === "boolean" ? play.isNewWord : null),
    isCheckingWord: false,
  };
}

function addPlayRow() {
  form.value.plays.push(buildPlayRow());
}

function removePlayRow(index) {
  const play = form.value.plays[index];
  if (!play) return;

  const wordText = (play.text || "").trim();
  const label = wordText || `turn ${play.turn || index + 1}`;

  const confirmed = window.confirm(
    `Delete "${label}"? This row will be removed from the game form.`
  );

  if (!confirmed) return;

  form.value.plays.splice(index, 1);
}

function clearNewWordNotice() {
  newWordNotice.value = {
    visible: false,
    playerName: "",
    word: "",
  };
}

function formatDraftSavedTime(date) {
  return date.toLocaleTimeString([], {
    hour: "numeric",
    minute: "2-digit",
  });
}

function setDraftSavedStatus() {
  const now = new Date();
  draftSavedAt.value = now;
  draftStatus.value = `Draft saved at ${formatDraftSavedTime(now)}`;
}

function buildDraftPayload() {
  return {
    played_on: form.value.played_on,
    notes: form.value.notes,
    player_ids: [...form.value.player_ids],
    plays: form.value.plays.map((play) => ({
      id: play.id ?? null,
      turn: play.turn ?? 1,
      player: play.player ?? null,
      text: play.text ?? "",
      score: play.score ?? 0,
      isNewWord: play.isNewWord ?? null,
    })),
  };
}

function saveDraftToStorage() {
  if (!isLoaded.value || justSaved.value) return;

  const payload = buildDraftPayload();

  const hasMeaningfulContent =
    payload.played_on ||
    payload.notes.trim() ||
    payload.player_ids.length > 0 ||
    payload.plays.some(
      (play) =>
        play.turn ||
        play.player ||
        (play.text && play.text.trim()) ||
        Number(play.score) !== 0
    );

  if (!hasMeaningfulContent) {
    localStorage.removeItem(STORAGE_KEY);
    draftStatus.value = "";
    draftSavedAt.value = null;
    return;
  }

  localStorage.setItem(STORAGE_KEY, JSON.stringify(payload));
  setDraftSavedStatus();
}

function restoreDraftFromStorage() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return false;

  try {
    const draft = JSON.parse(raw);

    form.value.played_on = draft.played_on || "";
    form.value.notes = draft.notes || "";
    form.value.player_ids = Array.isArray(draft.player_ids) ? draft.player_ids : [];
    form.value.plays = Array.isArray(draft.plays)
      ? draft.plays.map((play) =>
          buildPlayRow({
            id: play.id ?? null,
            turn: play.turn ?? 1,
            player: play.player ?? null,
            text: play.text ?? "",
            score: play.score ?? 0,
            isNewWord: play.isNewWord ?? null,
          })
        )
      : [];

    hasRestoredDraft.value = true;
    draftStatus.value = "Draft restored";
    return true;
  } catch (error) {
    console.error("Failed to restore draft", error);
    localStorage.removeItem(STORAGE_KEY);
    return false;
  }
}

function clearDraft() {
  localStorage.removeItem(STORAGE_KEY);
  draftStatus.value = "";
  draftSavedAt.value = null;
}

function discardDraftAndReset() {
  const confirmed = window.confirm(
    "Clear this draft? All unsaved game details will be removed."
  );

  if (!confirmed) return;

  const today = new Date();
  const localDate = new Date(today.getTime() - today.getTimezoneOffset() * 60000)
    .toISOString()
    .split("T")[0];

  clearDraft();
  form.value = {
    played_on: localDate,
    notes: "",
    player_ids: [],
    plays: [],
  };
  successMessage.value = "";
  errorMessage.value = "";
  clearNewWordNotice();
}
function formHasContent() {
  return Boolean(
    form.value.played_on ||
      form.value.notes.trim() ||
      form.value.player_ids.length ||
      form.value.plays.some(
        (play) =>
          play.turn ||
          play.player ||
          (play.text && play.text.trim()) ||
          Number(play.score) !== 0
      )
  );
}

function promptToRestoreDraft() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return;

  const shouldRestore = window.confirm(
    "We found an unsaved game draft. Would you like to restore it?"
  );

  if (shouldRestore) {
    restoreDraftFromStorage();
  } else {
    draftStatus.value = "Unsaved draft available";
  }
}

function handleBeforeUnload(event) {
  if (justSaved.value) return;
  if (!formHasContent()) return;

  event.preventDefault();
  event.returnValue = "";
}

async function loadPlayers() {
  const response = await api.get("players/");
  players.value = response.data;
}

async function loadGame() {
  if (props.mode !== "edit" || !props.gameId) return;

  const response = await api.get(`games/${props.gameId}/`);
  const game = response.data;

  form.value.played_on = game.played_on;
  form.value.notes = game.notes || "";
  form.value.player_ids = game.players.map((player) => player.id);
  form.value.plays = game.plays.map((play) => buildPlayRow(play));
}

async function handleWordBlur(play) {
  const normalizedText = (play.text || "").trim();
  const playerId = Number(play.player);

  play.isNewWord = null;

  if (!playerId || !normalizedText) {
    return;
  }

  const lowered = normalizedText.toLowerCase();

  if (lowered === "pass" || lowered === "change") {
    return;
  }

  if (normalizedText.length === 1 && Number(play.score) < 0) {
    return;
  }

  play.isCheckingWord = true;

  try {
    const response = await api.get(`players/${playerId}/word_check/`, {
      params: { text: normalizedText },
    });

    const isNewWord = response.data.is_new_word;
    play.isNewWord = isNewWord;

    if (isNewWord) {
      const player = players.value.find((p) => p.id === playerId);

      newWordNotice.value = {
        visible: true,
        playerName: player?.name || "Player",
        word: normalizedText,
      };
    }
  } catch (error) {
    console.error("Failed to check word", error);
  } finally {
    play.isCheckingWord = false;
  }
}

async function submitForm() {
  errorMessage.value = "";
  successMessage.value = "";
  submitting.value = true;

  try {
    const payload = {
      played_on: form.value.played_on,
      notes: form.value.notes,
      player_ids: form.value.player_ids,
      plays: form.value.plays.map((play) => {
        const row = {
          turn: Number(play.turn) || 1,
          player: Number(play.player),
          text: (play.text || "").trim(),
          score: Number(play.score) || 0,
        };

        if (play.id) {
          row.id = play.id;
        }

        return row;
      }),
    };

    let response;

    if (props.mode === "edit" && props.gameId) {
      response = await api.patch(`games/${props.gameId}/`, payload);
      justSaved.value = true;
      clearDraft();
      successMessage.value = "Game updated successfully.";
      router.push(`/games/${props.gameId}`);
    } else {
      response = await api.post("games/", payload);
      justSaved.value = true;
      clearDraft();
      successMessage.value = "Game created successfully.";
      router.push(`/games/${response.data.id}`);
    }

    return response;
  } catch (error) {
    console.error("Failed to save game", error);

    if (error.response?.data) {
      errorMessage.value = JSON.stringify(error.response.data);
    } else {
      errorMessage.value = "Could not save game.";
    }
  } finally {
    submitting.value = false;
  }
}

watch(
  () => form.value.player_ids,
  (newIds) => {
    form.value.plays = form.value.plays.map((play) => {
      if (play.player && !newIds.includes(play.player)) {
        return {
          ...play,
          player: null,
          isNewWord: null,
        };
      }
      return play;
    });
  },
  { deep: true }
);

watch(
  form,
  () => {
    saveDraftToStorage();
  },
  { deep: true }
);

onMounted(async () => {
  window.addEventListener("beforeunload", handleBeforeUnload);

  try {
    await loadPlayers();
    await loadGame();

    if (props.mode === "create") {
      promptToRestoreDraft();
      if (!form.value.played_on) {
  const today = new Date().toISOString().split("T")[0];
  form.value.played_on = today;
}
    }
  } catch (error) {
    console.error("Failed to initialize form", error);
    errorMessage.value = "Could not load game form.";
  } finally {
    isLoaded.value = true;
  }
});

onBeforeUnmount(() => {
  window.removeEventListener("beforeunload", handleBeforeUnload);
});
</script>
