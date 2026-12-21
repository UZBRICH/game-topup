"""Presentation data for games and digital-service catalogue cards.

This module contains no prices, stock, supplier or fulfilment information. Entries without
packages are catalogue previews only and cannot be purchased.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GameField:
    name: str
    label_key: str
    max_length: int = 40
    hint_key: str | None = None
    inputmode: str | None = None


@dataclass(frozen=True)
class Game:
    slug: str
    name: str  # brand names are not translated
    initials: str
    genre: str  # translation key suffix: genre.<genre>
    fields: tuple[GameField, ...]
    cover: str | None = None


GAMES: tuple[Game, ...] = (
    Game("pubg-mobile", "PUBG Mobile", "PM", "battle_royale",
         (GameField("player_id", "field.player_id", hint_key="field.hint.player_id", inputmode="numeric"),),
         "https://www.pubgmobile.com/images/event/brandassets/down-logo1.png"),
    Game("mobile-legends", "Mobile Legends: Bang Bang", "MLBB", "moba",
         (GameField("user_id", "field.user_id", hint_key="field.hint.ml_user_id", inputmode="numeric"),
          GameField("zone_id", "field.zone_id", 10, "field.hint.ml_zone_id", "numeric")),
         "/static/images/games/mobile-legends.svg"),
    Game("clash-of-clans", "Clash of Clans", "COC", "strategy",
         (GameField("player_tag", "field.player_tag", hint_key="field.hint.player_tag"),),
         "/static/images/games/clash-of-clans.svg"),
    Game("telegram", "Telegram", "TG", "digital_services",
         (GameField("username", "field.telegram_username"),),
         "/static/images/games/telegram.svg"),
    Game("free-fire", "Free Fire", "FF", "battle_royale",
         (GameField("player_id", "field.player_id", hint_key="field.hint.player_id", inputmode="numeric"),)),
    Game("roblox", "Roblox", "RB", "sandbox",
         (GameField("username", "field.username", hint_key="field.hint.roblox_username"),)),
    Game("brawl-stars", "Brawl Stars", "BS", "action",
         (GameField("player_tag", "field.player_tag", hint_key="field.hint.player_tag"),)),
    Game("standoff-2", "Standoff 2", "ST", "action",
         (GameField("player_id", "field.player_id", hint_key="field.hint.player_id", inputmode="numeric"),)),
)

GAMES_BY_SLUG = {game.slug: game for game in GAMES}
GENRES = tuple(dict.fromkeys(game.genre for game in GAMES))
