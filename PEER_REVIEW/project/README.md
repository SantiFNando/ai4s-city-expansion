# Editorial triage assistant

Read [the project report](FINAL_ANSWER.ipynb), including the saved P016 success, P012 provider failure and P999 invalid request. The report and logs contain previously recorded results. You can compare the eight saved pairs under [runs/task5_v2](runs/task5_v2/) without model access. The evaluation used a designed, shared catalogue subset.

## Run the app

Install Python 3.11 or later and run `python -m pip install -r requirements.txt` from this folder. Initialize a Groq key you are permitted to use as the `GROQ_API_KEY` environment variable and run:

```sh
python -m app.editorial_agent P016
```

The model is `openai/gpt-oss-20b` through Groq. You can also try P012 (incomplete) or P999 (unknown proposal ID). The app prints the tool calls and report, then saves a JSON log under `runs/`. Model outputs and availability can vary. The saved benchmark uses an evaluation-only guard and retry policy. The report's Section 5 cell displays the saved comparison without calling Groq. Section 4 calls Groq if you run its code cells.

The proposals and publishing criteria are fictitious. The real book catalogue is sampled from publicly available Open Library data. Open Library requests that catalogue contributions be given under CC0. The included catalogue's individual descriptions were not independently cleared. ([Open Library data terms](https://openlibrary.org/help/faq/using))

This peer-review copy omits team identities, private work records, links to them, and stored comparison request messages. Editorial outputs, scores and runnable source files are retained.
