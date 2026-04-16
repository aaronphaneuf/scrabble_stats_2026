from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import GameViewSet, PlayerViewSet, PlayViewSet

router = DefaultRouter()
router.register("players", PlayerViewSet, basename="player")
router.register("games", GameViewSet, basename="game")
router.register("plays", PlayViewSet, basename="play")

urlpatterns = [
    path("", include(router.urls)),
]
