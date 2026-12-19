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


