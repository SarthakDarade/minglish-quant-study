# Experimental & Engineering Log

This log documents the full end-to-end execution of `minglish-quant-study`, including hardware configuration, iterative debugging, scaling milestones, and final artifact generation.

---

## 1. Environment & Inference Protocol
* **Hardware:** Ubuntu 24.04.5 LTS Linux VPS (CPU-only execution)
* **Inference Engine:** `llama.cpp` (`llama-server`, compiled from source)
* **Decoding Parameters (Deterministic):**
  * `temperature = 0.0`
  * `top_p = 1.0`
  * `seed = 42`
  * `max_tokens = 256`
  * `context_size = 2048`
* **Grading Rule:** Regex extraction of the final `Answer: <value>` line, followed by lowercase normalization and word-boundary matching (`(?<!\w)gt(?!\w)`).

---

## 2. Chronological Execution Milestones

### Phase 1: 5-Prompt Pilot & Grading Calibration
* **Observation:** Initial 5-prompt pilot showed `Q8_0` English accuracy at only `40%` (2/5).
* **Root Cause:** `max_tokens=128` truncated multi-step arithmetic reasoning, and naive substring matching caused false positives/negatives.
* **Fix:** Increased `max_tokens` to `256`, enforced a standardized `Answer: <value>` prompt suffix across all three languages, and upgraded `scripts/analyze.py` to word-boundary regex grading.

### Phase 2: 30-Prompt Cross-Architecture Validation (15 Models)
* **Issue — Corrupted Model Downloads:** `llama3.2-3b` failed to boot (`failed to read magic`). `wget` had silently written 0-byte files after hitting 404s on `IQ3_XS`, `Q2_K`, and `Q3_K_M`.
  * **Fix:** Switched to `curl -fL` with verified fallback URLs (`bartowski` / `unsloth`) and verified all 15 `.gguf` files were `> 1.0 GB`.
* **Issue — Port 8080 Health Check Timeout:** Resuming `run_eval.py` restarted `llama-server` even for models that were already `90/90` complete, causing port contention.
  * **Fix:** Patched `scripts/run_eval.py` to check `len(completed) >= len(dataset) * 3` and return immediately before spawning `llama-server`.
* **Outcome:** All 15 models completed `90/90` evaluations cleanly, confirming strong `Q8_0` English baselines (`93.3%`–`100%`) and revealing early architecture-specific failure signatures (Gemma script collapse at `Q2_K`, Qwen repetition loops, Llama format failures).

### Phase 3: Scaling to 300 Parallel Prompts (13,500 Inferences)
* **Dataset Generation:** Built `scripts/build_dataset.py` to deterministically generate `data/benchmark.jsonl` (300 parallel prompts: 100 Reasoning, 100 Factual QA, 100 Classification) with zero arithmetic errors.
* **Execution:** Cleared pilot logs and launched the full 13,500-inference run inside `tmux` (`full300`).
* **Issue — Request ReadTimeout (180s):** `gemma2-2b_IQ3_XS` timed out on `fact_062 (mr_dev)` due to slow CPU `IQ3` dequantization combined with a 256-token Devanagari repetition loop.
  * **Fix:** Raised request timeout to `300s`, wrapped `requests.post` in a `try/except` block to log `__TIMEOUT__` and cleanly restart `llama-server` without crashing the overnight run.
* **Issue — Startup Timeout on Model 14/15 (`qwen2.5-3b_Q4_K_M`):** After ~2 days of continuous execution, disk I/O contention caused server startup to exceed `60s`.
  * **Fix:** Verified 13 completed `.jsonl` files were intact, cleared stale `llama-server` processes, bumped `wait_for_server(timeout=180)`, and resumed to finish the final 2 models.
* **Outcome:** `All models finished.` — 13,500/13,500 inferences logged to `results/*.jsonl`.

### Phase 4: Statistical Testing & Extra Publishable Metrics
* **Issue — `NoneType` Crash in Error Taxonomy:** `scripts/cmi_and_errors.py` threw `TypeError: '>=' not supported between instances of 'NoneType' and 'int'` on timed-out rows where `predicted_n` was `None`.
  * **Fix:** Patched to `(rec.get("predicted_n") or 0) >= 250` and re-ran cleanly.
* **Statistical & Systems Suite:**
  * Executed `scripts/stats_tests.py` $\rightarrow$ generated `results/stats_summary.csv` (Wilson 95% CIs + paired McNemar's test $p$-values).
  * Executed `scripts/extra_metrics.py` $\rightarrow$ generated `results/parallel_flip_matrix.csv`, `results/fertility_correlation.csv`, `results/pareto_accuracy_vs_latency.png`, and `results/qualitative_examples.md`.
* **Artifact Packaging:** Bundled `data/`, `results/`, and `scripts/` into `minglish-quant-artifacts.tar.gz` for transfer to local workstation and Overleaf compilation.