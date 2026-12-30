# Build plan

Each step ends with something you can run. Version 1 has code for steps 1 to 5. Step 5 has only
been tested against a stand-in server, not the real Claude API. **Start at step 6.**

1. **Read files.** Resume and jobs from PDF, TXT or MD into numbered lines.
   Done when: `pytest tests/test_ingest.py` passes and your own resume prints cleanly.
2. **Extract requirements** with the local model.
   Done when: at least 90% of hand-labelled requirements are found on the example jobs.
3. **Match and check evidence.**
   Done when: at least 85% of verdicts agree with the labels, with no unchecked quotes.
4. **Score and shortlist.**
   Done when: `matcher run` prints a ranked table for the examples.
5. **Final step with Claude.**
   Done when: it returns a ranking, and the run reports tokens sent against the estimate
   for sending everything.
6. **Test on your own jobs.** Label 20 to 30 real posts as good, maybe or no.
   Done when: the shortlist keeps every job you marked good.
7. **Compare four setups** (see `EVALUATION.md`) and write up the result.
8. **Only if step 3 falls short:** fine-tune a small model on Claude's answers, as LANTERN
   did (https://arxiv.org/html/2510.05490v1). This does not fit on the 8 GB Mac; plan on a
   rented or free cloud GPU.

## Choices that are costly to change later

- **Python with Ollama.** Every module depends on it.
- **The three verdicts** (met, partial, missing). Your labels use them.
- **Evidence as line numbers.** The checks, the cache and the final prompt rely on it.
- **Jobs arrive as files in a folder.** Collecting them from job sites is out of scope.
