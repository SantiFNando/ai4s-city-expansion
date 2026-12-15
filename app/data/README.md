# Data: simulated, not real

Every figure in these files is invented for this assignment. The district names are real places, but the rent, income, competitor counts and demand scores are made up to test the screening rules. Do not read them as facts about those places.

- `cities.json`: seven candidate districts for a fictional specialty coffee chain. `demand_score` (1 to 100) is a given input, not derived from anything. `notes` are deliberately neutral and contain no verdicts.
- `cities_malformed.json`: two records with bad values (rent `"TBD"`, competitor count `-2`) used to test that the tool asks for verified figures instead of guessing.

Source: the project baseline, `evidence/baseline/PROJECT_BRIEF.md`, section 4.
