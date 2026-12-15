# Data: simulated, not real

Every figure in these files is invented for this assignment. The district names are real places, but the rent, income, competitor counts and demand scores are made up to test the screening rules. Do not read them as facts about those places.

- `cities.json`: seven candidate districts for a fictional specialty coffee chain. `demand_score` (1 to 100) is a given input, not derived from anything. `notes` are deliberately neutral and contain no verdicts.
- `cities_netherlands.json`: the office app's default list, at Santiago's request Dutch districts only, named "City, area" so they read easily, plus Zoetermeer (Stadshart). Eleven districts; figures for districts carried over from the other lists are unchanged, Zoetermeer's are invented by the coding agent. A full screening gives 7 approved, 2 rejected and 2 for a decision (Amsterdam on demand, Zoetermeer on no competitors). The six evaluation cases and the notebook run still use `cities.json`, which keeps its Belgian and German districts.
- `cities_extended.json`: the earlier 20-district list (7 graded plus 13 simulated, including Belgian and German districts), superseded by `cities_netherlands.json` at Santiago's request and no longer used by the app. Kept unchanged because a recorded check examined it.
- `cities_malformed.json`: two records with bad values (rent `"TBD"`, competitor count `-2`) used to test that the tool asks for verified figures instead of guessing.

Source: the project baseline, `evidence/baseline/PROJECT_BRIEF.md`, section 4.
