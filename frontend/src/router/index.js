import { createRouter, createWebHistory } from "vue-router";

import DashboardView from "../views/DashboardView.vue";
import PlayersView from "../views/PlayersView.vue";
import PlayerDetailView from "../views/PlayerDetailView.vue";
import GamesView from "../views/GamesView.vue";
import GameDetailView from "../views/GameDetailView.vue";
import AddGameView from "../views/AddGameView.vue";
import EditGameView from "../views/EditGameView.vue";
import PlayerWordCloudView from "../views/PlayerWordCloudView.vue";

const routes = [
  { path: "/", name: "dashboard", component: DashboardView },
  { path: "/players", name: "players", component: PlayersView },
  { path: "/players/:id", name: "player-detail", component: PlayerDetailView, props: true },
  { path: "/games", name: "games", component: GamesView },
  { path: "/games/new", name: "add-game", component: AddGameView },
  { path: "/games/:id", name: "game-detail", component: GameDetailView, props: true },
  { path: "/games/:id/edit", name: "edit-game", component: EditGameView, props: true },
  {
  path: "/players/:id/wordcloud",
  name: "player-wordcloud",
  component: PlayerWordCloudView,
  props: true,
},
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
