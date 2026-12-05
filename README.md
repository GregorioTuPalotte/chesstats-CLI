# chesstats-CLI
See you chess.com stats on your terminal.

## Quick aclaration
Both scripts works like expected but chess_stats_py3_9_and_below.py is made for python 3.9.10 for older Slackware Linux systems, anyway you can use it with the most recent version of python with no problem, is just made for it to work on my current Slackware setup.

## Motivation and purpose
The purpose of this is more for my lazy bum that doesn't want to open Firefox and check my stats there and I thought that I'd rather enjoy looking at them raw in my terminal with one command, and for sure somebody else thinks the same, so for them to not vibe-code it, I did it for them.

# More detailed description
A lightweight, cross-platform command-line tool written in Python to fetch and display Chess.com player ratings (`Rapid`, `Blitz`, and `Bullet`) directly in your terminal.

## Requirements
* **Python 3.9 or higher**
* **`requests`** (`>= 2.25.0`) — the only external dependency
* **Git** *(optional, only required if cloning the repository instead of downloading a ZIP archive)*

# Quickest way to install
Download the script, go to the directory where it is and run "python chess_stats.py" 
If you are on windows follow the complete installation guide below, even there is surely a more direct way to install it on windows this is the recommended.

---

## Installation

### Linux & macOS (Unix-like Systems)

1. **Get the source code:**
```bash
git clone https://github.com/your-username/chess-cli-stats.git
cd chess-cli-stats

```

2. **Create a virtual environment and install dependencies:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

```

*(Alternatively, install globally for your user with `pip3 install --user requests`.)*
3. **Make the script executable *(optional)*:**
```bash
chmod +x chess_stats.py

```

You can also symlink or move it to a directory in your `$PATH` (such as `~/.local/bin/chess-stats`) to run it from anywhere.


### Windows (PowerShell / CMD)

1. **Install Python 3.9+:**
Download it from [python.org](https://www.python.org/downloads/) and check **"Add python.exe to PATH"** during setup.
2. **Get the source code:**
* **With Git:**
```powershell
git clone https://github.com/your-username/chess-cli-stats.git
cd chess-cli-stats

```

* **Without Git:** Click **Code → Download ZIP** on GitHub, extract the archive, and open PowerShell inside the extracted folder.
  File "/home/slacker/Downloads/chess_stats.py", line 109, in <module>
    main()
  File "/home/slacker/Downloads/chess_stats.py", line 67, in main
    parser = argparse.ArgumentParser(description="Muestra stats de Chess.com en la terminal.")
NameError: name 'argparse' is not defined


3. **Create a virtual environment and install dependencies:**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

```

*(If PowerShell blocks script execution, either run `pip install -r requirements.txt` directly without activating `.venv`, or use Command Prompt with `.venv\Scripts\activate.bat`.)*


## Configuration (Default User)

You can set a default Chess.com username so running the tool without arguments automatically displays your own stats. The script checks two sources in the following order:

1. The `CHESS_USER` environment variable
2. A local `config.json` file

### Option 1: Environment Variable

* **Linux / macOS (current session):**
```bash
export CHESS_USER="your_chess_username"

```

To persist it across sessions, append that line to `~/.bashrc` or `~/.zshrc`.
* **Windows PowerShell (current session):**
```powershell
$env:CHESS_USER="your_chess_username"

```

To persist it for your Windows user account:
```powershell
[System.Environment]::SetEnvironmentVariable("CHESS_USER", "your_chess_username", "User")

```

### Option 2: `config.json` File

Create a `config.json` file inside your home configuration directory:

* **Linux / macOS:** `~/.config/chess-cli-stats/config.json`
* **Windows:** `C:\Users\<YourWindowsUsername>\.config\chess-cli-stats\config.json`

Add your username in UTF-8 encoding:

```json
{
  "default_user": "your_chess_username"
}

```

## Usage

Replace `python3` with `python` on Windows (or `./chess_stats.py` on Unix if you added execute permissions).

### Check your default user's stats

```bash
python3 chess_stats.py

```

### Check your stats alongside one friend

```bash
python3 chess_stats.py -f "hikaru"

```

### Check your stats alongside multiple friends

```bash
python3 chess_stats.py -f "hikaru" "magnuscarlsen" "gothamchess"

```

### Check only specific users (ignore default user)

```bash
python3 chess_stats.py -f "hikaru" "magnuscarlsen" --only-friends

```

### View available CLI flags

```bash
python3 chess_stats.py --help

```

## Example Output

```text
your_username      Rapid: 1420  | Blitz: 1315  | Bullet: 1280
hikaru             Rapid: 3294  | Blitz: 3341  | Bullet: 3312
magnuscarlsen      Rapid: 2925  | Blitz: 3328  | Bullet: 3290

```

*Note: Modes with no rated games played display `-`.*
