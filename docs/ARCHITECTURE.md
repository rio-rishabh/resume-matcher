# Architecture

## Idea

Based on MinionS (Narayan et al., ICML 2025, https://arxiv.org/abs/2502.15964): a small
local model does many narrow reading tasks, and a large model sees only the results. The
paper reports 5.7x lower big-model cost with 97.9% of its accuracy, using an 8B local model.

We differ in three ways. The task list is fixed in code, not written by the big model. All
evidence is checked by code. Jobs are shortlisted before the big model sees anything.

## Pipeline

| Step | Module | Runs on | Input | Output |
|---|---|---|---|---|
| 1. Read | `ingest.py` | code | PDF, TXT or MD | numbered resume lines, job texts |
| 2. Extract | `extract.py` | local model | one job post | requirements, copied word for word |
| 3. Match | `match.py` | local model | resume lines + one job's requirements | verdict and line numbers for each |
| 4. Score | `score.py` | code | verdicts | score, shortlist |
| 5. Final | `final.py` | Claude | shortlist evidence only | ranking, reasons, gaps |

Local results are cached on disk by a hash of model, prompt and input, so a rerun only
processes new jobs.

## Data shapes (`schemas.py`)

    Requirement   text, must_have
    Match         requirement, verdict (met | partial | missing), lines [int]
    JobResult     job_id, title, matches, score

Changing these shapes later means changing every step and redoing the eval labels, so
settle them early.

## Checks between steps

- A requirement that is not in the job text is dropped and counted.
- A line number outside the resume is removed.
- `met` or `partial` with no remaining line becomes `missing`.

These checks prove that a quote exists. They do not prove that it supports the requirement;
the eval measures that.

## Scoring

Must-have counts 2, nice-to-have counts 1. Met earns full weight, partial half, missing
none. The score is earned weight divided by total weight. A job with no extracted
requirements is reported as unread, never scored as zero.

## Models

- Local: `qwen3.5:4b` through Ollama, about 3.3 GB to download. `qwen3.5:2b` is smaller but was
  much less accurate in our first check (see `EVALUATION.md`). Set either with `--model`.
- Final: `claude-opus-5-6` through the Anthropic SDK. Without credentials, the same prompt
  is saved to a file that can be pasted into any chat.

## Privacy

Steps 1 to 4 stay on the Mac. Step 5 sends the shortlisted job titles, their requirements
and the resume lines cited as evidence. Emails, phone numbers and links are removed from
every resume line at step 1. Names are not, so a cited line that holds a name is sent as is.
