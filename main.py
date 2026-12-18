from pathlib import Path
import sqlite3
from typing import Optional

from fastapi import FastAPI, HTTPException, Query

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "acc.db"

app = FastAPI(
    title="ACC Reality Check API",
    description="ACC men's basketball results and Torvik ratings from the project SQLite database.",
    version="1.0.0",
)

def connect():
    if not DB_PATH.exists():
        raise RuntimeError(f"Database not found at {DB_PATH}. Upload acc.db beside the api folder.")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def current_snapshot(conn):
    row = conn.execute("SELECT MAX(snapshot_date) AS d FROM ratings").fetchone()
    return row["d"]

def team_match(conn, name: str):
    row = conn.execute(
        """
        SELECT team_id, team_name
        FROM teams
        WHERE lower(team_name) = lower(?)
           OR team_id IN (
                SELECT team_id FROM team_crosswalk
                WHERE lower(espn_name) = lower(?) OR lower(torvik_name) = lower(?)
           )
        LIMIT 1
        """,
        (name, name, name),
    ).fetchone()
    return row

@app.get("/")
def root():
    return {"message": "ACC Reality Check API", "docs": "/docs", "routes": [
        "/teams", "/teams/{team}", "/games?date=YYYY-MM-DD",
        "/matchup?a=...&b=...", "/leaders?stat=points"
    ]}

@app.get("/teams")
def get_teams():
    with connect() as conn:
        snapshot = current_snapshot(conn)
        rows = conn.execute(
            """
            WITH records AS (
                SELECT team_id, COUNT(*) AS games_played, SUM(win) AS wins
                FROM team_games
                GROUP BY team_id
            ),
            opponent_strength AS (
                SELECT tg.team_id, AVG(r.barthag) AS avg_opponent_barthag
                FROM team_games tg
                LEFT JOIN team_crosswalk otc ON tg.opp_id = otc.team_id
                LEFT JOIN ratings r
                  ON r.torvik_name = otc.torvik_name AND r.snapshot_date = ?
                GROUP BY tg.team_id
            )
            SELECT t.team_id, t.team_name,
                   COALESCE(rec.games_played, 0) AS games_played,
                   COALESCE(rec.wins, 0) AS wins,
                   ROUND(100.0 * rec.wins / NULLIF(rec.games_played, 0), 1) AS win_pct,
                   ROUND(r.adjoe - r.adjde, 1) AS efficiency_margin,
                   r.barthag,
                   ROUND(os.avg_opponent_barthag, 3) AS avg_opponent_barthag,
                   CASE
                     WHEN COALESCE(rec.games_played, 0) = 0 THEN 'No games in database'
                     WHEN COALESCE(rec.wins, 0) = rec.games_played
                       AND COALESCE(os.avg_opponent_barthag, 0) < 0.5
                       THEN 'Undefeated; lighter schedule'
                     WHEN (r.adjoe - r.adjde) >= 15 THEN 'Strong efficiency margin'
                     WHEN (r.adjoe - r.adjde) < 0 THEN 'Negative efficiency margin'
                     ELSE 'Record and rating in context'
                   END AS label
            FROM teams t
            JOIN team_crosswalk tc ON t.team_id = tc.team_id
            LEFT JOIN records rec ON t.team_id = rec.team_id
            LEFT JOIN opponent_strength os ON t.team_id = os.team_id
            LEFT JOIN ratings r
              ON r.torvik_name = tc.torvik_name AND r.snapshot_date = ?
            WHERE t.conference = 'ACC'
            ORDER BY win_pct DESC, t.team_name
            """,
            (snapshot, snapshot),
        ).fetchall()
        return [dict(row) for row in rows]

@app.get("/teams/{team}")
def get_team(team: str):
    with connect() as conn:
        match = team_match(conn, team)
        if match is None:
            raise HTTPException(status_code=404, detail=f"Unknown team: {team}")
        snapshot = current_snapshot(conn)
        summary = conn.execute(
            """
            SELECT t.team_id, t.team_name, r.record, r.adjoe, r.adjde, r.barthag,
                   ROUND(r.adjoe-r.adjde, 1) AS efficiency_margin
            FROM teams t
            JOIN team_crosswalk tc ON t.team_id = tc.team_id
            LEFT JOIN ratings r
              ON r.torvik_name = tc.torvik_name AND r.snapshot_date = ?
            WHERE t.team_id = ?
            """,
            (snapshot, match["team_id"]),
        ).fetchone()
        last_games = conn.execute(
            """
            SELECT game_date, opp_name AS opponent, pts_for, pts_against, margin, site
            FROM team_games
            WHERE team_id = ?
            ORDER BY game_date DESC, game_id DESC
            LIMIT 5
            """,
            (match["team_id"],),
        ).fetchall()
        return {"summary": dict(summary), "last_five_games": [dict(row) for row in last_games]}

@app.get("/games")
def get_games(date: str = Query(..., pattern=r"^\d{4}-\d{2}-\d{2}$")):
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT game_id, game_date, home_name, home_score, away_name, away_score, neutral
            FROM games
            WHERE game_date = ?
            ORDER BY game_id
            """,
            (date,),
        ).fetchall()
        return {"date": date, "games": [dict(row) for row in rows]}

@app.get("/matchup")
def matchup(a: str, b: str):
    with connect() as conn:
        ta, tb = team_match(conn, a), team_match(conn, b)
        if ta is None or tb is None:
            missing = a if ta is None else b
            raise HTTPException(status_code=404, detail=f"Unknown team: {missing}")
        snapshot = current_snapshot(conn)
        rows = conn.execute(
            """
            SELECT t.team_id, t.team_name, r.barthag, r.adjoe, r.adjde,
                   r.adjoe-r.adjde AS efficiency_margin
            FROM teams t
            JOIN team_crosswalk tc ON t.team_id = tc.team_id
            JOIN ratings r ON tc.torvik_name = r.torvik_name
            WHERE t.team_id IN (?, ?) AND r.snapshot_date = ?
            """,
            (ta["team_id"], tb["team_id"], snapshot),
        ).fetchall()
        if len(rows) != 2:
            raise HTTPException(status_code=404, detail="A current rating was not found for both teams.")
        first, second = dict(rows[0]), dict(rows[1])
        favorite = first["team_name"] if first["barthag"] > second["barthag"] else second["team_name"]
        return {
            "snapshot_date": snapshot,
            "team_a": first,
            "team_b": second,
            "favorite": favorite,
            "barthag_gap": round(abs(first["barthag"] - second["barthag"]), 4),
            "efficiency_margin_gap": round(first["efficiency_margin"] - second["efficiency_margin"], 1),
        }

@app.get("/leaders")
def leaders(stat: str = Query("points")):
    allowed = {"points", "rebounds", "assists", "steals", "blocks"}
    if stat not in allowed:
        raise HTTPException(status_code=400, detail=f"stat must be one of: {', '.join(sorted(allowed))}")
    # Column name is selected only from this fixed allow-list; request text is never interpolated.
    column = stat
    with connect() as conn:
        rows = conn.execute(
            f"""
            SELECT pg.player_name, t.team_name,
                   ROUND(AVG(COALESCE(pg.{column}, 0)), 2) AS per_game,
                   COUNT(DISTINCT pg.game_id) AS games
            FROM player_games pg
            JOIN teams t ON pg.team_id = t.team_id
            WHERE t.conference = 'ACC'
            GROUP BY pg.player_id, pg.player_name, t.team_name
            ORDER BY per_game DESC, pg.player_name
            LIMIT 50
            """
        ).fetchall()
        return {"stat": stat, "leaders": [dict(row) for row in rows]}
