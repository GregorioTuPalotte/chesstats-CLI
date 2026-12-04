#!/usr/bin/env python3
import argparse
import os
import sys
import requests

API_BASE = "https://api.chess.com/pub"
HEADERS = {"User-Agent": "ChessCliStats/1.0 (https://github.com/tu_usuario/chess-cli-stats)"}


def fetch_stats(username: str) -> dict | None:
    clean_user = username.strip().lower()
    url = f"{API_BASE}/player/{clean_user}/stats"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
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


def print_user_stats(username: str, data: dict) -> None:
    rapid = data.get("chess_rapid", {}).get("last", {}).get("rating", "-")
    blitz = data.get("chess_blitz", {}).get("last", {}).get("rating", "-")
    bullet = data.get("chess_bullet", {}).get("last", {}).get("rating", "-")
    print(f"{username:<18} Rapid: {str(rapid):<5} | Blitz: {str(blitz):<5} | Bullet: {str(bullet):<5}")


def main() -> None:
    default_user = os.getenv("CHESS_USER", "").strip()

    parser = argparse.ArgumentParser(description="Muestra stats de Chess.com en la terminal.")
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
        help="Muestra solo los usuarios pasados con -f y omite CHESS_USER",
    )
    args = parser.parse_args()

    raw_targets = []
    if default_user and not args.only_friends:
        raw_targets.append(default_user)
    raw_targets.extend(args.friends)

    # Deduplica manteniendo el orden y normalizando a minúsculas
    targets = list(dict.fromkeys(u.strip().lower() for u in raw_targets if u.strip()))

    if not targets:
        print(
            "No hay usuarios para consultar. Define CHESS_USER o pasa usuarios con -f <usuario>.",
            file=sys.stderr,
        )
        sys.exit(1)

    printed = 0
    for user in targets:
        data = fetch_stats(user)
        if data:
            print_user_stats(user, data)
            printed += 1

    if printed == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
