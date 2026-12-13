#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys
from typing import Optional

import requests

API_BASE = "https://api.chess.com/pub"
HEADERS = {"User-Agent": "ChessCliStats/1.2 (https://github.com/tu_usuario/chess-cli-stats)"}
CONFIG_PATH = Path.home() / ".config" / "chess-cli-stats" / "config.json"


def load_default_user() -> str:
    env_user = os.getenv("CHESS_USER", "").strip()
    if env_user:
        return env_user

    if CONFIG_PATH.is_file():
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            return str(data.get("default_user", "")).strip()
        except (OSError, json.JSONDecodeError):
            return ""

    return ""


def fetch_json(session: requests.Session, url: str, clean_user: str) -> Optional[dict]:
    try:
        resp = session.get(url, timeout=10)
    except requests.RequestException as exc:
        print(f"Error de red con {clean_user}: {exc}", file=sys.stderr)
        return None

    if resp.status_code == 404:
        print(f"Usuario no encontrado: {clean_user}", file=sys.stderr)
        return None
    if resp.status_code == 429:
        print("Límite de peticiones alcanzado (429). Intenta más tarde.", file=sys.stderr)
        return None
    if resp.status_code != 200:
        print(f"Error HTTP {resp.status_code} para {clean_user}", file=sys.stderr)
        return None

    return resp.json()


def fetch_player_data(session: requests.Session, username: str) -> Optional[tuple[str, dict, dict]]:
    clean_user = username.strip().lower()
    with ThreadPoolExecutor(max_workers=2) as sub_pool:
        stats_future = sub_pool.submit(fetch_json, session, f"{API_BASE}/player/{clean_user}/stats", clean_user)
        profile_future = sub_pool.submit(fetch_json, session, f"{API_BASE}/player/{clean_user}", clean_user)
        stats = stats_future.result()
        if not stats:
            return None
        profile = profile_future.result() or {}

    return clean_user, stats, profile


def print_user_stats(username: str, stats: dict, profile: dict) -> None:
    rapid = stats.get("chess_rapid", {}).get("last", {}).get("rating", "-")
    blitz = stats.get("chess_blitz", {}).get("last", {}).get("rating", "-")
    bullet = stats.get("chess_bullet", {}).get("last", {}).get("rating", "-")
    league = profile.get("league") or "-"
    print(
        f"{username:<18} Rapid: {str(rapid):<5} | Blitz: {str(blitz):<5} | "
        f"Bullet: {str(bullet):<5} | League: {league}"
    )


def main() -> None:
    default_user = load_default_user()

    parser = argparse.ArgumentParser(description="Muestra stats y liga de Chess.com en la terminal.")
    parser.add_argument(
        "-f",
        "--friend",
        nargs="+",
        dest="friends",
        default=[],
        help="Usuario(s) adicional(es) a consultar",
    )
    parser.add_argument(
        "--only-friends",
        action="store_true",
        help="Muestra solo los usuarios pasados con -f y omite el usuario por defecto",
    )
    parser.add_argument(
        "--no-league",
        action="store_true",
        help="Omite la consulta de liga para ahorrar una petición HTTP por jugador",
    )
    args = parser.parse_args()

    raw_targets = []
    if default_user and not args.only_friends:
        raw_targets.append(default_user)
    raw_targets.extend(args.friends)

    targets = list(dict.fromkeys(u.strip().lower() for u in raw_targets if u.strip()))

    if not targets:
        print(
            "No hay usuarios para consultar. Define CHESS_USER, crea config.json o pasa -f <usuario>.",
            file=sys.stderr,
        )
        sys.exit(1)

    printed = 0
    with requests.Session() as session:
        session.headers.update(HEADERS)

        def worker(user: str) -> Optional[tuple[str, dict, dict]]:
            if args.no_league:
                stats = fetch_json(session, f"{API_BASE}/player/{user}/stats", user)
                return (user, stats, {}) if stats else None
            return fetch_player_data(session, user)

        with ThreadPoolExecutor(max_workers=4) as pool:
            # pool.map mantiene el mismo orden en que pasaste los usuarios
            for result in pool.map(worker, targets):
                if result:
                    clean_user, stats, profile = result
                    print_user_stats(clean_user, stats, profile)
                    printed += 1

    if printed == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
