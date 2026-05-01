# Curling League Manager

Module 6 — PyQt5 GUI

## What it does

GUI app for managing curling leagues. You can create leagues, add teams to them, and add members to teams. Data is saved to a file so it persists between runs.

## What is uv and why do I need it?

`uv` is a Python package manager (basically a faster, modern replacement for `pip` + `venv`). Instead of manually creating a virtual environment and installing packages yourself, `uv` handles all of that in one step. It also pins exact dependency versions so the project runs the same way on any machine.

If you don't have it installed:

```bash
# Mac/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Or see the full install guide at https://docs.astral.sh/uv/

## Setup

Once you have `uv`, navigate to the Module_6 folder and run:

```bash
cd Module_6
uv sync
```

This reads `pyproject.toml`, creates a `.venv` folder, and installs PyQt5 automatically. You don't need to activate the virtual environment manually — `uv run` handles that.

## Running without uv

If you'd rather not use `uv`, you can set up a virtual environment manually:

```bash
cd Module_6
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m curling_league
```

## Running the app (with uv)

```bash
uv run python -m curling_league
```

or

```bash
uv run python main.py
```

Either one works. The `uv run` prefix makes sure it uses the project's virtual environment instead of whatever Python happens to be on your system path.

## How to use

- Type a league name in the text box and click **Add League**
- Select a league and click **Edit League** to open it and manage teams
- Inside the league editor, same idea — type a team name and add it
- Click **Edit Team** to open the team and add/update/remove members (name + email)
- Use **File → Load Database** and **File → Save Database** to load/save your data
- A sample database (`sample.db`) is included — load it from the File menu to see example data

## Importing teams from CSV

In the league editor there's an import button. The CSV needs to look like this:

```
Team name, Member name, Member email
Team A, Jane Doe, jane@example.com
Team A, John Doe, john@example.com
Team B, Foo Bar, foo@example.com
```

One row per member. Export works the same way in reverse.

## Notes

- Database is saved as a pickle file (`.db`)
- Tested on Python 3.14 with PyQt5 5.15.11
