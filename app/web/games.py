"""Display data for the five launch games.

This is presentation data only: names, genre filter keys and which account fields the form
shows. It carries no prices, stock or supplier information. The required account fields are
indicative and must be confirmed against the backend/supplier contract.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GameField:
    name: str
    label_key: str
    max_length: int = 40


@dataclass(frozen=True)
class Game:
    slug: str
    name: str  # brand names are not translated
    initials: str
    genre: str  # translation key suffix: genre.<genre>
    fields: tuple[GameField, ...]


GAMES: tuple[Game, ...] = (
    Game("pubg-mobile", "PUBG Mobile", "PM", "battle_royale", (GameField("player_id", "field.player_id"),)),
    Game(
        "mobile-legends",
        "Mobile Legends",
        "ML",
        "moba",
        (GameField("user_id", "field.user_id"), GameField("zone_id", "field.zone_id", 10)),
    ),
    Game("free-fire", "Free Fire", "FF", "battle_royale", (GameField("player_id", "field.player_id"),)),
    Game("roblox", "Roblox", "RB", "sandbox", (GameField("username", "field.username"),)),
    Game("brawl-stars", "Brawl Stars", "BS", "action", (GameField("player_tag", "field.player_tag"),)),
)

GAMES_BY_SLUG = {game.slug: game for game in GAMES}
GENRES = tuple(dict.fromkeys(game.genre for game in GAMES))
