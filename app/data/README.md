# Data: simulated, not real

Every figure in these files is invented for this assignment. The district names are real places, but the rent, income, competitor counts and demand scores are made up to test the screening rules. Do not read them as facts about those places.

- `cities.json`: seven candidate districts for a fictional specialty coffee chain. `demand_score` (1 to 100) is a given input, not derived from anything. `notes` are deliberately neutral and contain no verdicts.
- `cities_extended.json`: the same seven districts, unchanged and first, plus thirteen more simulated districts (Amsterdam-Jordaan to Arnhem-Centrum), added at Santiago's request for the office app, which uses it by default. Its figures were chosen by the coding agent to cover every outcome: 11 approved, 5 rejected (each rule at least once), 4 sent for a decision, and boundary values (Aachen income exactly 30,000; Arnhem rent exactly 8,000 and 4 competitors). The six evaluation cases and the notebook run use `cities.json` only.
- `cities_malformed.json`: two records with bad values (rent `"TBD"`, competitor count `-2`) used to test that the tool asks for verified figures instead of guessing.

Source: the project baseline, `evidence/baseline/PROJECT_BRIEF.md`, section 4.
