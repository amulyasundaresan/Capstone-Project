# Capstone-Project
Amulya Sundaresan, Anya Huang, Kate Peevey, Ashley Huo

# Run Notebook
Run the notebook through the Colab link at the top of the notebook.

# Research Question
Which ACC men's basketball teams are as good as their win-loss records suggest, and which have benefited from weaker opponents?

# Data Sources

## Bart Torvik's men's basketball ratings ##
[12-18-26 results csv](https://barttorvik.com/2027_team_results.csv)

The notebook uses a copy of the December 18, 2026 snapshot stored as 'Torvik_12_18.csv' in the project repository

## ESPN public JSON endpoints ## 
[Scoreboard](https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard) (`groups=2`, one date at a time) and [Game summary](https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/summary) (`event=<game_id>`). The notebook requests scoreboards from **November 1, 2026 through the previous day** and summaries for completed games. The last day of extraction will be the last time the notebook was run.

Raw responses are stored in 'raw/torvik/', 'raw/scoreboard/', and 'raw/summary/' so there are no repeated downloads.

# Tables in our Database
## Database Tables

Our project uses a SQLite database named `acc.db` containing six main tables. These tables organize team information, Torvik ratings, game results, and individual player statistics.

### 1. `teams`
Stores information about each team.

| Column | Description |
|---|---|
| `team_id` | ESPN team identifier (Primary Key) |
| `team_name` | Team name |
| `conference` | Team's conference |

### 2. `team_crosswalk`
Connects team names between ESPN and Bart Torvik to ensure consistent identification across both data sources.

| Column | Description |
|---|---|
| `team_id` | ESPN team identifier (Primary Key) |
| `espn_name` | Team name as listed by ESPN |
| `norm_name` | Standardized team name used for matching |
| `torvik_name` | Corresponding team name in Bart Torvik |

### 3. `ratings`
Stores Bart Torvik's team ratings for each snapshot date. This table includes ratings for Division I teams, allowing us to evaluate the strength of opponents as well as ACC teams.

| Column | Description |
|---|---|
| `snapshot_date` | Date the ratings were collected |
| `torvik_name` | Team name as listed by Torvik |
| `conference` | Team's conference |
| `rank` | National ranking |
| `record` | Team's win-loss record |
| `adjoe` | Adjusted offensive efficiency |
| `adjde` | Adjusted defensive efficiency |
| `barthag` | Estimated probability of beating an average Division I team |
| `adjt` | Adjusted tempo |
| `sos` | Strength of schedule, if included in the updated database |

**Primary Key:** (`snapshot_date`, `torvik_name`)

### 4. `games`
Stores game-level information, with one row representing each game.

| Column | Description |
|---|---|
| `game_id` | Unique ESPN game identifier (Primary Key) |
| `game_date` | Game date in Eastern time |
| `utc_start` | Original game start time in UTC |
| `neutral` | Indicates whether the game was played at a neutral site |
| `home_id` | Home team's ESPN identifier |
| `home_name` | Home team's name |
| `home_score` | Home team's final score |
| `away_id` | Away team's ESPN identifier |
| `away_name` | Away team's name |
| `away_score` | Away team's final score |

### 5. `team_games`
Stores one row per team per game. Each game appears twice, once for each participating team. This table includes game results, team statistics, and estimated possessions.

| Column | Description |
|---|---|
| `game_id` | Unique game identifier |
| `game_date` | Date of the game |
| `team_id` | ESPN identifier of the team |
| `team_name` | Team name |
| `opp_id` | Opponent's ESPN identifier |
| `opp_name` | Opponent's name |
| `site` | Whether the team played home, away, or at a neutral site |
| `pts_for` | Points scored by the team |
| `pts_against` | Points scored by the opponent |
| `margin` | Difference between points scored and allowed |
| `win` | Indicates whether the team won |
| `fgm` | Field goals made |
| `fga` | Field goals attempted |
| `tpm` | Three-pointers made |
| `tpa` | Three-pointers attempted |
| `ftm` | Free throws made |
| `fta` | Free throws attempted |
| `oreb` | Offensive rebounds |
| `reb` | Total rebounds |
| `ast` | Assists |
| `stl` | Steals |
| `blk` | Blocks |
| `tov` | Turnovers |
| `poss` | Estimated possessions for the team |
| `game_poss` | Estimated total game possessions |

### 6. `player_games`
Stores individual player statistics, with one row representing each player's performance in a particular game.

| Column | Description |
|---|---|
| `game_id` | Unique game identifier |
| `team_id` | Player's team identifier |
| `player_id` | Unique player identifier |
| `player_name` | Player's name |
| `minutes` | Minutes played |
| `points` | Points scored |
| `rebounds` | Total rebounds |
| `assists` | Assists |
| `steals` | Steals |
| `blocks` | Blocks |
| `turnovers` | Turnovers |

# Notebook Outline 

1. **Extract:** Retrieved the Torvik CSV, daily ESPN scoreboards, and summaries for completed games; reused raw files on reruns.
2. **Transform:** Normalized and manually fixed ESPN/Torvik school names and only kept completed games; flattened team and player box scores.
3. **Load:** Stored data in `acc.db` using SQLite primary keys and `INSERT OR REPLACE`. 
4. **Analyze:** Answered six questions with SQL and created charts.
5. **Publish:** Served results from the SQLite database on PythonAnywhere.

Reflection questions are answered in the main project notebook at the very end of the notebook.

# Live API

- **Base URL:** `https://anyahuang66.pythonanywhere.com`
- **Routes:**
  - `GET /` — API info and route index
  - `GET /teams` — all teams (used for Chart 4)
  - `GET /teams/{team}` — details for a single team
  - `GET /games?date=YYYY-MM-DD` — games on a given date
  - `GET /matchup?a=...&b=...` — head-to-head comparison between two teams
  - `GET /leaders?stat=points` — statistical leaders
  - `GET /docs` — interactive API documentation

# Presentation Video
https://www.youtube.com/watch?v=4qVI4NanmDM


