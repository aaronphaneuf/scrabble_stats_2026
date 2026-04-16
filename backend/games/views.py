from django.db.models import Prefetch
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Game, Player, Play
from .serializers import (
    GameDetailSerializer,
    GameListSerializer,
    GameWriteSerializer,
    PlaySerializer,
    PlayerDetailSerializer,
    PlayerListSerializer,
    PlayerStatsSerializer,
)

from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status

class PlayerViewSet(viewsets.ModelViewSet):
    queryset = Player.objects.all().order_by("name")

    def get_serializer_class(self):
        if self.action == "list":
            return PlayerListSerializer
        if self.action == "retrieve":
            return PlayerDetailSerializer
        return PlayerListSerializer

    @action(detail=True, methods=["get"])
    def stats(self, request, pk=None):
        player = self.get_object()
        serializer = PlayerStatsSerializer(
            player,
            context={"request": request},
        )
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def word_check(self, request, pk=None):
        player = self.get_object()
        text = (request.query_params.get("text") or "").strip()

        if not text:
            return Response(
                {"detail": "text query parameter is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        normalized = text.lower()
        exists = Play.objects.filter(
            player=player,
            play_type=Play.PlayType.WORD,
            text__iexact=normalized,
        ).exists()

        return Response(
            {
                "player_id": player.id,
                "player_name": player.name,
                "text": text,
                "is_new_word": not exists,
            }
        )

class GameViewSet(viewsets.ModelViewSet):
    queryset = (
        Game.objects.all()
        .prefetch_related(
            "players",
            Prefetch("plays", queryset=Play.objects.select_related("player")),
        )
        .select_related("winner")
        .order_by("-played_on")
    )

    def get_serializer_class(self):
        if self.action == "list":
            return GameListSerializer
        if self.action in ["create", "update", "partial_update"]:
            return GameWriteSerializer
        return GameDetailSerializer


class PlayViewSet(viewsets.ModelViewSet):
    queryset = (
        Play.objects.select_related("player", "game")
        .all()
        .order_by("game", "turn", "id")
    )

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:
            return PlayCreateSerializer
        return PlaySerializer
