# Learning path: train and evaluate a small resume matcher

You write the code. Each step has a goal, what you should learn, hints, and a check that
tells you it is done. Claude Code coaches through `CLAUDE.md`.

**What you will be able to show:** a small model you fine-tuned on your own Mac, tested
against fair baselines on data it never saw, inside a pipeline that cuts large-model tokens.

## The question the project answers

> Can a fine-tuned model under 1B parameters judge "does this resume meet this requirement?"
> about as well as a 4B model?

Input: a numbered resume and one requirement. Output: `met`, `partial` or `missing`, and the
line numbers that prove it.

A starting clue: on 13 made-up requirements, untrained Qwen3.5 4B got 12 right and 2B got 5
(two of the 2B's misses were requirements it never picked out of the job post). That is far too few to conclude anything, but it suggests there is a gap for training to close.

## Where this differs from `docs/`

The files in `docs/` describe an earlier version and are unchanged. The pipeline idea in
`ARCHITECTURE.md` still holds. This path replaces the order in `PLAN.md`: evaluation comes
before the pipeline, and training is a main step that runs on your Mac, not a last resort on a
cloud GPU. Code files and results named in `docs/` do not exist here until you make them.

---

## Step 0. Set up

**Goal:** an empty project that runs one test and one local model call.

- Use Python 3.11 or newer, a virtual environment, `git init` and a `pyproject.toml`.
- Before your first commit, write a `.gitignore` covering `data/`, `.venv/` and model files.
  Your resume must never reach GitHub.
- Install Ollama from https://ollama.com/download, then `ollama pull qwen3.5:4b` (about 3.3 GB).
- Call it from Python at `http://localhost:11434/api/chat`. Look up `format` (forces JSON),
  `think`, `temperature` and `num_ctx`.

**Check:** `pytest` passes one trivial test, and your script prints JSON from the model.
**Explain:** what does `num_ctx` limit, and what happens to text that goes past it?

## Step 1. Read a resume

**Goal:** turn a PDF into clean, numbered lines.

- Try `pypdf`. Print the output for your own resume before writing any cleaning code.
- Expect wrapped bullets, odd symbols and two-column pages in the wrong order.
- Remove email, phone and links. Watch that a phone pattern does not eat "2022-2026".

**Check:** tests cover a wrapped bullet, a date range and an empty PDF.
**Explain:** why number the lines instead of asking the model to quote them?

## Step 2. Build the evaluation set first

**Goal:** about 150 to 200 labelled pairs of (resume, requirement).

- Collect 30 or more real job posts and copy out their requirements. Use your resume plus a
  few made-up ones for other backgrounds, so the model cannot learn "Java means met".
- Write labelling rules before you label. When is something `partial`? Is AWS ECS proof of "AWS"?
- Label by hand, without looking at any model's answer.
- A few days later, relabel 30 pairs blind and compare. This is your own consistency.
- **Split by job post**, not by pair: validation for choices, test for the end. Keep at least
  one resume that appears only in the test set.

**Check:** a script prints how many of each verdict are in each split, and no job is in two.
**Explain:** what goes wrong if pairs from one job land in both training and test?

## Step 3. Baselines and metrics

**Goal:** know what "good" means before training.

- Write the metrics yourself first, then compare with scikit-learn: accuracy, a 3x3 confusion
  matrix, and precision, recall and F1 per class, then macro F1.
- Score these on validation: always guess the commonest verdict; keyword overlap; the small
  model untrained (the one you will train in step 5); Qwen3.5 4B.
- Track how often the output is invalid, and whether a cited line really supports the verdict.
- Add a 95% interval by bootstrap: resample your pairs many times and recompute the metric.

**Check:** one command prints a table with every baseline.
**Explain:** if most pairs are `missing`, why is accuracy misleading? Which is worse here, a
false `met` or a false `missing`?

## Step 4. Make training data

**Goal:** about 500 to 1,000 pairs, separate from validation and test.

- Let Qwen3.5 4B label new pairs. This is **distillation**: a large teacher, a small student.
- Check at least 100 teacher labels by hand and record its error rate. The student will learn
  its mistakes too.
- Balance the verdicts. Add hard cases, such as "2+ years of Python" against "used Python once".
- Save chat-format JSONL as `train.jsonl` and `valid.jsonl`. The format is in the MLX guide:
  https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md

**Check:** a script proves no job post or resume from the test set is in the training data.
**Explain:** what limits a student trained only on a teacher's labels?

## Step 5. Fine-tune with LoRA on your Mac

**Goal:** a trained adapter that beats the same model untrained.

- Install `"mlx-lm[train]"`. Start with a model under 1B, such as Qwen3.5 0.8B in 4-bit, or
  Qwen3 0.6B. Do not start with 2B or 4B on 8 GB.
- Quit Ollama, the browser and other heavy apps first. Watch memory pressure in Activity
  Monitor. Yellow is fine for a while; red means stop.
- Read what each option does, then start from: batch size 1, 8 LoRA layers, `--mask-prompt`,
  `--grad-checkpoint`.
- First try to **overfit 10 examples**. If the loss does not fall close to zero, your data or
  format is wrong. Fix that before a real run.
- Then run on the full set. Plot training and validation loss.
- Change one thing at a time (learning rate, layers, amount of data) and log every run.

If memory runs out, in this order: shorten the inputs, use 4 layers, use a smaller model, then
move the same data to a free cloud GPU notebook.

**Check:** a run log with settings, both losses and validation macro F1 for at least 4 runs.
**Explain:** what do rank and `--mask-prompt` do? What does it mean when training loss falls
while validation loss rises?

## Step 6. Evaluate properly

**Goal:** an honest answer to the question at the top.

- Pick the best run on validation. Then run the **test set once**.
- Compare: untrained small model, your model, Qwen3.5 4B, and the step 3 baselines, each with
  its interval. The models see the same pairs, so bootstrap the *difference* between two models.
- Read every wrong answer and sort them into causes, such as years of experience, synonyms or
  bad labels.
- Measure speed and memory for your model and the 4B on your Mac.

**Check:** a results table, a confusion matrix and a short error analysis, all reproducible.
**Explain:** where does your model still lose, and what data would fix it?

## Step 7. Put it in the pipeline

**Goal:** rank real jobs and measure the token saving.

- Stages: extract requirements from each job, match with your model, score in plain code,
  shortlist, and send only the evidence for the best few to a large model.
- Your tuned model runs through `mlx_lm`, not Ollama: MLX's GGUF export covers only
  Mistral, Mixtral and Llama style models. Use the 4B in Ollama for extraction, finish it and
  unload it, then load your model.
- Compare large-model input tokens with sending the full resume and every job.
- Test with many real posts. On 5 very short made-up jobs with a shortlist of 3, the earlier
  version sent about 593 tokens against 580 for sending everything: no saving at all.
- Count good jobs that never reached the shortlist. The large model cannot rescue those.

**Check:** one command goes from a folder of jobs to a ranked list and a token count.
**Explain:** how much of the saving comes from compression, and how much from the shortlist?

## Step 8. Write it up

**Goal:** a repository a stranger can understand in two minutes.

- README: the question, a diagram, the results table, what failed, and how to rerun it.
- Do not publish your resume, or job posts you do not own. Use made-up examples.
- Fill this in only with numbers you measured:

> Fine-tuned a [size] language model with LoRA on an 8 GB M1 to match resumes to job
> requirements, raising macro F1 from [untrained] to [tuned] on [n] held-out pairs, against
> [4B score] for a model [x] times larger. Cut large-model input tokens by [y]% while
> keeping [z]% of good jobs in the shortlist.

A result where training did not help is still worth showing if you can explain why.

---

## Papers behind this

- MinionS, a small local model working with a large one (ICML 2025): https://arxiv.org/abs/2502.15964
- LANTERN, distilling job-fit models at LinkedIn (2025): https://arxiv.org/html/2510.05490v1
- Person-job ranking distilled from a large model (2026): https://arxiv.org/pdf/2601.10321
- LoRA (2021): https://arxiv.org/abs/2106.09685
