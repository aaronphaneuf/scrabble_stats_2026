from django.db import models
from django.db.models import Sum


class Player(models.Model):
    name = models.CharField(max_length=255, unique=True)
    email = models.EmailField(blank=True, default="")

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Game(models.Model):
    played_on = models.DateField()
    players = models.ManyToManyField(Player, related_name="games")
    winner = models.ForeignKey(
        Player,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="games_won",
    )
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-played_on"]

    def __str__(self) -> str:
        return f"Game {self.id} - {self.played_on}"

    def calculate_scores(self):
        rows = (
            self.plays.values("player", "player__name")
            .annotate(total_score=Sum("score"))
            .order_by("-total_score", "player__name")
        )

        return [
            {
                "player_id": row["player"],
                "player_name": row["player__name"],
                "total_score": row["total_score"] or 0,
            }
            for row in rows
        ]

    def update_winner(self):
        scores = self.calculate_scores()

        if not scores:
            self.winner = None
            self.save(update_fields=["winner"])
            return None

        top_score = scores[0]["total_score"]
        tied = [row for row in scores if row["total_score"] == top_score]

        if len(tied) != 1:
            self.winner = None
            self.save(update_fields=["winner"])
            return None

        winner_id = tied[0]["player_id"]
        self.winner_id = winner_id
        self.save(update_fields=["winner"])
        return self.winner


class Play(models.Model):
    class PlayType(models.TextChoices):
        WORD = "word", "Word"
        PASS = "pass", "Pass"
        CHANGE = "change", "Change"
        REMOVE = "remove", "Remove"
        OTHER = "other", "Other"

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="plays")
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="plays")
    turn = models.PositiveIntegerField()
    text = models.CharField(max_length=255)
    score = models.IntegerField()
    play_type = models.CharField(
        max_length=20,
        choices=PlayType.choices,
        default=PlayType.WORD,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["game", "turn", "id"]
        indexes = [
            models.Index(fields=["game", "turn"]),
            models.Index(fields=["player"]),
            models.Index(fields=["play_type"]),
        ]

    def __str__(self) -> str:
        return f"{self.player.name}: {self.text} ({self.score})"

    def save(self, *args, **kwargs):
        normalized = (self.text or "").strip().lower()

        if normalized == "pass":
            self.play_type = self.PlayType.PASS
        elif normalized == "change":
            self.play_type = self.PlayType.CHANGE
        elif len(normalized) == 1 and self.score < 0:
            self.play_type = self.PlayType.REMOVE
        elif normalized:
            self.play_type = self.PlayType.WORD
        else:
            self.play_type = self.PlayType.OTHER

        super().save(*args, **kwargs)
