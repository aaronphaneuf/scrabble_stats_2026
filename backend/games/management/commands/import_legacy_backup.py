import json
import zipfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from games.models import Game, Play, Player


class Command(BaseCommand):
    help = "Import legacy Scrabble data from backup.json or a zip containing backup.json"

    def add_arguments(self, parser):
        parser.add_argument(
            "source",
            type=str,
            help="Path to backup.json or the old project zip file",
        )
        parser.add_argument(
            "--wipe",
            action="store_true",
            help="Delete existing Player/Game/Play records before import",
        )

    def handle(self, *args, **options):
        source = Path(options["source"]).expanduser().resolve()
        wipe = options["wipe"]

        if not source.exists():
            raise CommandError(f"File not found: {source}")

        objects = self._load_source(source)

        legacy_users = [obj for obj in objects if obj.get("model") == "gameplay.user"]
        legacy_games = [obj for obj in objects if obj.get("model") == "gameplay.game"]
        legacy_words = [obj for obj in objects if obj.get("model") == "gameplay.word"]

        if not legacy_users and not legacy_games and not legacy_words:
            raise CommandError(
                "No gameplay.user / gameplay.game / gameplay.word records found."
            )

        self.stdout.write(
            self.style.NOTICE(
                f"Found {len(legacy_users)} users, "
                f"{len(legacy_games)} games, "
                f"{len(legacy_words)} plays in legacy backup."
            )
        )

        with transaction.atomic():
            if wipe:
                self.stdout.write(self.style.WARNING("Wiping existing game data..."))
                Play.objects.all().delete()
                Game.objects.all().delete()
                Player.objects.all().delete()

            player_map = self._import_players(legacy_users)
            game_map = self._import_games(legacy_games, player_map)
            play_count = self._import_plays(legacy_words, player_map, game_map)

        self.stdout.write(self.style.SUCCESS("Import complete."))
        self.stdout.write(
            self.style.SUCCESS(
                f"Players: {len(player_map)} | Games: {len(game_map)} | Plays: {play_count}"
            )
        )

    def _load_source(self, source: Path):
        if source.suffix.lower() == ".json":
            with source.open("r", encoding="utf-8") as f:
                return json.load(f)

        if source.suffix.lower() == ".zip":
            with zipfile.ZipFile(source, "r") as zf:
                backup_name = None
                for name in zf.namelist():
                    lower = name.lower()
                    if lower.endswith("backup/backup.json") or lower.endswith("backup.json"):
                        backup_name = name
                        break

                if not backup_name:
                    raise CommandError("Could not find backup.json inside the zip file.")

                with zf.open(backup_name) as f:
                    return json.load(f)

        raise CommandError("Source must be a .json file or a .zip file.")

    def _import_players(self, legacy_users):
        player_map = {}

        for obj in legacy_users:
            legacy_pk = obj["pk"]
            fields = obj.get("fields", {})

            name = (fields.get("name") or "").strip()
            email = (fields.get("email") or "").strip()

            if not name:
                name = f"Legacy Player {legacy_pk}"

            player, _ = Player.objects.get_or_create(
                name=name,
                defaults={"email": email},
            )

            if email and player.email != email:
                player.email = email
                player.save(update_fields=["email"])

            player_map[legacy_pk] = player

        return player_map

    def _import_games(self, legacy_games, player_map):
        game_map = {}

        for obj in legacy_games:
            legacy_pk = obj["pk"]
            fields = obj.get("fields", {})

            played_on = self._parse_legacy_date(fields.get("date"))
            winner_raw = fields.get("winner")
            player_ids = fields.get("player", [])

            winner = None
            winner_id = self._safe_int(winner_raw)
            if winner_id is not None:
                winner = player_map.get(winner_id)

            game = Game.objects.create(
                played_on=played_on,
                winner=winner,
                notes="",
            )

            players = []
            for old_player_id in player_ids:
                player = player_map.get(old_player_id)
                if player:
                    players.append(player)

            if players:
                game.players.set(players)

            game_map[legacy_pk] = game

        return game_map

    def _import_plays(self, legacy_words, player_map, game_map):
        created = 0

        for obj in legacy_words:
            fields = obj.get("fields", {})

            legacy_game_id = fields.get("game")
            legacy_player_id = fields.get("player")

            game = game_map.get(legacy_game_id)
            player = player_map.get(legacy_player_id)

            if not game or not player:
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipping play {obj.get('pk')} "
                        f"(missing game {legacy_game_id} or player {legacy_player_id})."
                    )
                )
                continue

            text = (fields.get("word") or "").strip()
            score = fields.get("score", 0)
            turn = fields.get("turn", 0)

            Play.objects.create(
                game=game,
                player=player,
                turn=turn if turn is not None else 0,
                text=text,
                score=score if score is not None else 0,
            )
            created += 1

        return created

    def _parse_legacy_date(self, value):
        if not value:
            raise CommandError("Encountered a game with no date.")

        if isinstance(value, datetime):
            return value.date()

        if isinstance(value, str):
            normalized = value.replace("Z", "+00:00")
            try:
                return datetime.fromisoformat(normalized).date()
            except ValueError:
                pass

            for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S"):
                try:
                    return datetime.strptime(value, fmt).date()
                except ValueError:
                    continue

        raise CommandError(f"Could not parse legacy date: {value!r}")

    def _safe_int(self, value):
        if value in (None, ""):
            return None
        try:
            return int(value)
        except (TypeError, ValueError):
            return None
