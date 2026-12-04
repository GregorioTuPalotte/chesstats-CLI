import argparse
import sys
import requests
from rich.console import Console
from rich.table import Table

API_BASE = "https://api.chess.com/pub"
HEADERS = {"User-Agent": "ChessCliStats/1.0 (https://github.com/tu_usuario/chess-cli-stats)"}


def fetch_stats(username: str) -> dict | None:
    clean_user = username.strip().lower()
    url = f"{API_BASE}/player/{clean_user}/stats"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
    except requests.RequestException as exc:
        print(f"[red]Error de red con {clean_user}: {exc}[/red]")
        return None

    if resp.status_code == 404:
        print(f"[yellow]Usuario no encontrado: {clean_user}[/yellow]")
        return None
    if resp.status_code == 429:
        print("[red]Límite de peticiones alcanzado (429). Intenta más tarde.[/red]")
        return None
    if resp.status_code != 200:
        print(f"[red]Error HTTP {resp.status_code} para {clean_user}[/red]")
        return None

    return resp.json()


def get_rating(data: dict, mode: str) -> int | None:
    return data.get(mode, {}).get("last", {}).get("rating")


def main() -> None:
    parser = argparse.ArgumentParser(description="Consulta stats de Chess.com en terminal.")
    parser.add_argument("users", nargs="+", help="Usernames de Chess.com")
    parser.add_argument(
        "--sort",
        choices=["rapid", "blitz", "bullet"],
        default="rapid",
        help="Ritmo por el cual ordenar la tabla",
    )
    args = parser.parse_args()

    console = Console()
    rows = []

    for user in args.users:
        data = fetch_stats(user)
        if not data:
            continue
        rapid = get_rating(data, "chess_rapid")
        blitz = get_rating(data, "chess_blitz")
        bullet = get_rating(data, "chess_bullet")
        rows.append((user, rapid, blitz, bullet))

    if not rows:
        sys.exit(1)

    sort_index = {"rapid": 1, "blitz": 2, "bullet": 3}[args.sort]
    rows.sort(key=lambda item: item[sort_index] if item[sort_index] is not None else -1, reverse=True)

    table = Table(title="Chess.com Stats")
    table.add_column("Jugador", style="cyan bold")
    table.add_column("Rapid", justify="right")
    table.add_column("Blitz", justify="right")
    table.add_column("Bullet", justify="right")

    for user, rapid, blitz, bullet in rows:
        table.add_row(
            user,
            str(rapid) if rapid is not None else "-",
            str(blitz) if blitz is not None else "-",
            str(bullet) if bullet is not None else "-",
        )

    console.print(table)


if __name__ == "__main__":
    main()
