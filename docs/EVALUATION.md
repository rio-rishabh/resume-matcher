# Evaluation

## What we measure

- **Requirement recall:** labelled requirements that the local model found.
- **Verdict agreement:** verdicts that equal the label.
- **Good jobs missed:** jobs marked good that fell out of the shortlist. This matters most,
  because Claude cannot recover a job it never sees.
- **Big-model tokens:** actual input and output from the API, against sending everything.
- **Time per job** on the Mac.

## Setups to compare

1. Claude reads the full resume and every job.
2. Local model only, no Claude.
3. Embedding similarity only.
4. This pipeline.

Label before looking at any output. Keep a few jobs aside and check them only at the end,
so prompts are not tuned to the test.

## Results

### 2026-12-30, first model check

Two made-up jobs and a made-up resume, 13 labelled requirements, run on a Linux CPU. Too
small to be more than a sanity check, and Mac timings will differ.

| Model | Labelled requirements found | Correct, found and judged right |
|---|---|---|
| qwen3.5:4b | 12 of 13 | 12 of 13 |
| qwen3.5:2b | 11 of 13 | 5 of 13 |

- Every requirement either model returned was word for word from the job post.
- With the 4B model, one call per job scored the same as one call per requirement, using
  less time. We use one call per job.
- The misses were nice-to-have items ("AWS deployment experience", "mentoring").
- The 2B model called one missing skill (PyTorch) partly met.

### 2026-12-30, version 1 on the example jobs

`python eval/run_eval.py` with qwen3.5:4b, 5 made-up jobs, 29 labelled requirements, on a
Linux CPU.

- Requirements found: 29 of 29
- Verdicts that agree: 26 of 29. All three differences were too strict, not too generous.
- Requirements dropped as not word for word: 1
- Time: 39 s per job. The Mac has not been timed yet.

The jobs, the labels and the prompts were written together, so treat this as a check that
the code works, not as proof of accuracy.
