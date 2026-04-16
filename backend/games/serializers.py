from collections import Counter

from django.db import transaction
from django.db.models import Count, Sum
from django.db.models.functions import Length, TruncMonth
from rest_framework import serializers

from .models import Game, Player, Play


class PlayerListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Player
        fields = ["id", "name", "email"]


class PlayerDetailSerializer(serializers.ModelSerializer):
    games_played = serializers.SerializerMethodField()
    games_won = serializers.SerializerMethodField()
    total_score = serializers.SerializerMethodField()

    class Meta:
        model = Player
        fields = [
            "id",
            "name",
            "email",
            "games_played",
            "games_won",
            "total_score",
        ]

    def get_games_played(self, obj):
        return obj.games.count()

    def get_games_won(self, obj):
        return obj.games_won.count()

    def get_total_score(self, obj):
        return obj.plays.aggregate(total=Sum("score"))["total"] or 0


class PlayerStatsSerializer(serializers.ModelSerializer):
    win_percentage = serializers.SerializerMethodField()
    word_cloud = serializers.SerializerMethodField()
    top_words = serializers.SerializerMethodField()
    word_lengths = serializers.SerializerMethodField()
    games_played = serializers.SerializerMethodField()
    games_won = serializers.SerializerMethodField()
    total_score = serializers.SerializerMethodField()
    top_removed_letters = serializers.SerializerMethodField()
    action_frequency = serializers.SerializerMethodField()
    played_frequency = serializers.SerializerMethodField()
    longest_word = serializers.SerializerMethodField()
    top_scoring_word = serializers.SerializerMethodField()
    available_years = serializers.SerializerMethodField()
    selected_year = serializers.SerializerMethodField()
    unique_words_count = serializers.SerializerMethodField()
    first_player_percentage = serializers.SerializerMethodField()
    avg_turns_per_game = serializers.SerializerMethodField()

    class Meta:
        model = Player
        fields = [
            "id",
            "name",
            "email",
            "selected_year",
            "available_years",
            "win_percentage",
            "word_cloud",
            "top_words",
            "word_lengths",
            "games_played",
            "games_won",
            "total_score",
            "top_removed_letters",
            "action_frequency",
            "played_frequency",
            "longest_word",
            "top_scoring_word",
            "unique_words_count",
            "unique_words_count",
            "first_player_percentage",
            "avg_turns_per_game",
        ]

    def _get_year(self):
        request = self.context.get("request")
        if not request:
            return None

        year = request.query_params.get("year")
        if not year:
            return None

        try:
            return int(year)
        except (TypeError, ValueError):
            return None

    def _filtered_games(self, obj):
        games = obj.games.all()
        year = self._get_year()
        if year:
            games = games.filter(played_on__year=year)
        return games

    def _filtered_plays(self, obj):
        plays = obj.plays.all()
        year = self._get_year()
        if year:
            plays = plays.filter(game__played_on__year=year)
        return plays

    def _filtered_games_won(self, obj):
        games_won = obj.games_won.all()
        year = self._get_year()
        if year:
            games_won = games_won.filter(played_on__year=year)
        return games_won

    def get_selected_year(self, obj):
        return self._get_year()

    def get_available_years(self, obj):
        years = obj.games.values_list("played_on__year", flat=True)
        unique_years = sorted({year for year in years if year is not None})
        return unique_years


    def get_games_played(self, obj):
        return self._filtered_games(obj).count()

    def get_games_won(self, obj):
        return self._filtered_games_won(obj).count()

    def get_win_percentage(self, obj):
        games_played = self._filtered_games(obj).count()
        games_won = self._filtered_games_won(obj).count()
        if games_played == 0:
            return 0
        return round((games_won / games_played) * 100, 2)

    def get_total_score(self, obj):
        return (
            self._filtered_plays(obj)
            .filter(score__gt=0)
            .aggregate(total=Sum("score"))["total"] or 0
        )

    def get_word_cloud(self, obj):
        words = self._filtered_plays(obj).filter(score__gt=0).values_list("text", flat=True)
        counts = Counter(word.lower() for word in words if len(word) > 1)
        return [{"word": word, "count": count} for word, count in counts.items()]

    def get_top_words(self, obj):
        words = self._filtered_plays(obj).filter(score__gt=0).values_list("text", flat=True)
        counts = Counter(word.lower() for word in words if len(word) > 1).most_common(5)
        return [{"word": word, "count": count} for word, count in counts]

    def get_word_lengths(self, obj):
        words = self._filtered_plays(obj).filter(score__gt=0).values_list("text", flat=True)
        counts = Counter(len(word) for word in words if len(word) > 1)
        return [{"length": length, "count": count} for length, count in counts.items()]

    def get_top_removed_letters(self, obj):
        letters = (
            self._filtered_plays(obj)
            .filter(play_type=Play.PlayType.REMOVE)
            .values_list("text", flat=True)
        )
        counts = Counter(letter.lower() for letter in letters if len(letter) == 1).most_common(5)
        return [{"letter": letter, "count": count} for letter, count in counts]

    def get_action_frequency(self, obj):
        plays = self._filtered_plays(obj)
        total_actions = plays.count()

        if total_actions == 0:
            return {
                "pass": {"actions": 0, "frequency": "0%"},
                "change": {"actions": 0, "frequency": "0%"},
            }

        pass_actions = plays.filter(play_type=Play.PlayType.PASS).count()
        change_actions = plays.filter(play_type=Play.PlayType.CHANGE).count()

        return {
            "pass": {
                "actions": pass_actions,
                "frequency": f"{round((pass_actions / total_actions) * 100, 2)}%",
            },
            "change": {
                "actions": change_actions,
                "frequency": f"{round((change_actions / total_actions) * 100, 2)}%",
            },
        }

    def get_played_frequency(self, obj):
        games = (
            self._filtered_games(obj)
            .annotate(play_month=TruncMonth("played_on"))
            .values("play_month")
            .annotate(count=Count("id"))
            .order_by("play_month")
        )

        return [
            {
                "month": item["play_month"].strftime("%Y-%m"),
                "count": item["count"],
            }
            for item in games
            if item["play_month"] is not None
        ]

    def get_longest_word(self, obj):
        word = (
            self._filtered_plays(obj)
            .filter(score__gt=0)
            .annotate(word_length=Length("text"))
            .order_by("-word_length", "-score")
            .values("text", "score", "word_length")
            .first()
        )
        if not word:
            return None

        return {
            "word": word["text"],
            "length": word["word_length"],
            "score": word["score"],
        }

    def get_top_scoring_word(self, obj):
        word = (
            self._filtered_plays(obj)
            .filter(score__gt=0)
            .order_by("-score", "text")
            .values("text", "score")
            .first()
        )
        if not word:
            return None

        return {
            "word": word["text"],
            "score": word["score"],
        }

    def get_unique_words_count(self, obj):
        plays = self._filtered_plays(obj).filter(score__gt=0)

        words = (
        plays.values_list("text", flat=True)
    )

        unique_words = {
        word.lower().strip()
        for word in words
        if word and len(word.strip()) > 1
    }

        return len(unique_words)

    def get_first_player_percentage(self, obj):
        games = self._filtered_games(obj)

        if not games.exists():
            return 0

        first_turn_games = 0

        for game in games:
            first_play = (
                game.plays
                .order_by("turn")
                .first()
            )

            if first_play and first_play.player_id == obj.id:
                first_turn_games += 1

        return round((first_turn_games / games.count()) * 100, 1)


    def get_avg_turns_per_game(self, obj):
        plays = self._filtered_plays(obj)

        if not plays.exists():
             return 0

        per_game_counts = (
             plays
             .values("game_id")
             .annotate(turns=Count("id"))
           )

        total_turns = sum(item["turns"] for item in per_game_counts)
        game_count = len(per_game_counts)

        return round(total_turns / game_count, 1)


class PlaySerializer(serializers.ModelSerializer):
    player_name = serializers.CharField(source="player.name", read_only=True)
    is_new_word = serializers.SerializerMethodField()

    class Meta:
        model = Play
        fields = [
            "id",
            "game",
            "turn",
            "player",
            "player_name",
            "text",
            "score",
            "play_type",
            "is_new_word",
        ]

    def get_is_new_word(self, obj):
        if obj.play_type != Play.PlayType.WORD:
            return False

        normalized = (obj.text or "").strip().lower()
        if not normalized:
            return False

        return not Play.objects.filter(
            player=obj.player,
            play_type=Play.PlayType.WORD,
            text__iexact=normalized,
            id__lt=obj.id,
        ).exists()


class PlayWriteSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=False)
    turn = serializers.IntegerField()
    player = serializers.PrimaryKeyRelatedField(queryset=Player.objects.all())
    text = serializers.CharField(max_length=255)
    score = serializers.IntegerField()


class GameListSerializer(serializers.ModelSerializer):
    winner_name = serializers.CharField(source="winner.name", read_only=True)
    player_count = serializers.SerializerMethodField()

    class Meta:
        model = Game
        fields = ["id", "played_on", "winner", "winner_name", "player_count"]

    def get_player_count(self, obj):
        return obj.players.count()


class GameDetailSerializer(serializers.ModelSerializer):
    winner_name = serializers.CharField(source="winner.name", read_only=True)
    players = PlayerListSerializer(many=True, read_only=True)
    plays = PlaySerializer(many=True, read_only=True)
    score_by_player = serializers.SerializerMethodField()
    game_score = serializers.SerializerMethodField()

    class Meta:
        model = Game
        fields = [
            "id",
            "played_on",
            "winner",
            "winner_name",
            "players",
            "plays",
            "score_by_player",
            "game_score",
            "notes",
        ]

    def get_score_by_player(self, obj):
        return obj.calculate_scores()

    def get_game_score(self, obj):
        return obj.plays.aggregate(total=Sum("score"))["total"] or 0


class GameWriteSerializer(serializers.ModelSerializer):
    player_ids = serializers.PrimaryKeyRelatedField(
        queryset=Player.objects.all(),
        many=True,
        write_only=True,
    )
    plays = PlayWriteSerializer(many=True, write_only=True)

    class Meta:
        model = Game
        fields = ["id", "played_on", "player_ids", "plays", "notes"]

    def validate(self, attrs):
        player_ids = {player.id for player in attrs.get("player_ids", [])}
        plays = attrs.get("plays", [])

        if len(player_ids) < 2:
            raise serializers.ValidationError("At least two players are required.")

        if not plays:
            raise serializers.ValidationError("At least one play is required.")

        for play in plays:
            if play["player"].id not in player_ids:
                raise serializers.ValidationError(
                    "Every play must belong to one of the selected players."
                )

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        players = validated_data.pop("player_ids", [])
        plays_data = validated_data.pop("plays", [])

        game = Game.objects.create(**validated_data)
        game.players.set(players)

        for item in plays_data:
            Play.objects.create(
                game=game,
                turn=item["turn"],
                player=item["player"],
                text=item["text"],
                score=item["score"],
            )

        game.update_winner()
        return game

    @transaction.atomic
    def update(self, instance, validated_data):
        players = validated_data.pop("player_ids", None)
        plays_data = validated_data.pop("plays", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if players is not None:
            instance.players.set(players)

        if plays_data is not None:
            keep_ids = []

            for item in plays_data:
                play_id = item.get("id")
                if play_id:
                    play = Play.objects.get(id=play_id, game=instance)
                    play.turn = item["turn"]
                    play.player = item["player"]
                    play.text = item["text"]
                    play.score = item["score"]
                    play.save()
                    keep_ids.append(play.id)
                else:
                    play = Play.objects.create(
                        game=instance,
                        turn=item["turn"],
                        player=item["player"],
                        text=item["text"],
                        score=item["score"],
                    )
                    keep_ids.append(play.id)

            instance.plays.exclude(id__in=keep_ids).delete()

        instance.update_winner()
        return instance
