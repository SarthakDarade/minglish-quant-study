
# Lost in Compression: Asymmetric Degradation of Sub-4-Bit Quantized LLMs on Marathi-English Code-Mixed and Devanagari Prompts

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Dataset: 300 Parallel Prompts](https://img.shields.io/badge/Dataset-300%20Parallel%20Prompts-green.svg)](data/benchmark.jsonl)
[![Evaluations: 13,500 Inferences](https://img.shields.io/badge/Evaluations-13%2C500%20CPU%20Inferences-orange.svg)](results/summary.csv)
[![DOI](https://zenodo.org/badge/github/1485148616.svg)](https://doi.org/10.5281/zenodo.24876599)

Empirical, cross-architecture study evaluating how sub-4-bit post-training weight quantization (GGUF via `llama.cpp`) affects compact instruction-tuned LLMs on **Marathi-English code-mixed ("Minglish")** and **native Devanagari Marathi** prompts compared to semantically identical **English** prompts.

---

## Key Findings (13,500 Deterministic CPU Inferences)

Across 3 architectures (`Gemma-2-2B-it`, `Llama-3.2-3B-Instruct`, `Qwen2.5-3B-Instruct`), 5 GGUF formats (`Q8_0`, `Q4_K_M`, `Q3_K_M`, `IQ3_XS`, `Q2_K`), and 300 parallel prompts across 3 registers (`en`, `mr_mix`, `mr_dev`):

1. **Invisible Sub-4-Bit Collapse (`Llama-3.2-3B`):** At `Q2_K`, English accuracy drop is statistically insignificant (**-3.33 pp**, McNemar $p = 0.1227$), while Minglish drops **-16.66 pp** ($p = 9.58 \times 10^{-7}$)—a **5x steeper collapse** hidden from English-only benchmarks.
2. **English `imatrix` Calibration Bias (`Qwen2.5-3B`):** Standard 3-bit `Q3_K_M` preserves Minglish (`77.00%` $\rightarrow$ `76.00%`, $p = 0.8011$), whereas English-calibrated `IQ3_XS` drops Minglish by **-9.67 pp** ($p = 1.96 \times 10^{-5}$) and Devanagari by **-25.33 pp** ($p = 1.92 \times 10^{-13}$) while cutting CPU decode speed nearly in half (`4.76` vs. `9.36 tok/s`).
3. **Extreme Item-Level Flip Asymmetry:** Prompts solved in both English and Devanagari at `Q8_0` break solely in Devanagari **33.5x to 87.0x** (and $\infty$) more often than solely in English under heavy compression.
4. **Distinct Architectural Failure Modes:** A five-class error taxonomy across all 13,500 completions shows:
   * `Qwen2.5-3B` (`Q2_K`): **216/300 (72.0%)** Devanagari completions enter runaway repetition loops.
   * `Gemma-2-2B` (`Q2_K`): **96/300** repetition cutoffs and **59/300** script-collapse errors in Devanagari.
   * `Llama-3.2-3B` (`Q4_K_M`): The +16.00 pp Devanagari jump ($p = 3.04 \times 10^{-8}$) comes from chronic formatting failures dropping from **158/300** at `Q8_0` to **106/300**.
5. **Romanization Buffers Quantization:** Staying in Latin script keeps Minglish token overhead at **1.10x–1.21x** (vs. **1.54x–3.15x** for Devanagari) and retains **+9.00 to +50.33 pp** higher accuracy than Devanagari across all 15 checkpoints.

> **Practical Takeaway:** For CPU deployments serving Indic users, **`Q4_K_M`** is the lowest safe default; `Q2_K` and English-calibrated `IQ3_XS` fail quietly on non-English inputs.

---

## Verified Summary Results (`Q8_0` $\rightarrow$ `Q2_K`, $N = 300$ per language)

Significance via continuity-corrected paired McNemar's test against `Q8_0` (`ns`: $p \ge 0.05$, `*` $p < 0.05$, `**` $p < 0.01$, `***` $p < 0.001$). Full tables with Wilson 95% CIs and intermediate bit-widths are in [`results/stats_summary.csv`](results/stats_summary.csv).

| Model | English (`en`) | Minglish (`mr_mix`) | Devanagari (`mr_dev`) | Devanagari Fertility (`mr_dev / en`) |
| :--- | :---: | :---: | :---: | :---: |
| **`Gemma-2-2B-it`** | 93.67% $\rightarrow$ 78.67% (**-15.00**, `***`) | 80.00% $\rightarrow$ 58.33% (**-21.67**, `***`) | 69.00% $\rightarrow$ 40.67% (**-28.33**, `***`) | **1.54x** (57.3 vs 37.2 tok) |
| **`Llama-3.2-3B-Instruct`** | 93.33% $\rightarrow$ 90.00% (**-3.33**, `ns`) | 75.33% $\rightarrow$ 58.67% (**-16.66**, `***`) | 41.33% $\rightarrow$ 30.33% (**-11.00**, `**`) | **2.00x** (55.7 vs 27.8 tok) |
| **`Qwen2.5-3B-Instruct`** | 95.00% $\rightarrow$ 78.00% (**-17.00**, `***`) | 77.00% $\rightarrow$ 52.33% (**-24.67**, `***`) | 42.33% $\rightarrow$ 9.67% (**-32.66**, `***`) | **3.15x** (91.9 vs 29.2 tok) |

![Systems Pareto Frontier](results/pareto_accuracy_vs_latency.png)

---

## Parallel Dataset (`data/benchmark.jsonl`)

300 strictly parallel prompts (900 queries per checkpoint) generated deterministically by `scripts/build_dataset.py`:
* **Arithmetic Reasoning (100 prompts):** 10 multi-step word-problem templates $\times$ 10 numerical sets with Python-verified ground truths.
* **Factual QA (100 prompts):** World/Indian capitals (30), chemical symbols (20), and general science, geography, and history facts (50).
* **Sentiment Classification (100 prompts):** Balanced Positive (34), Negative (33), and Neutral (33) consumer/service statements.

---

## Repository Structure

```text
minglish-quant-study/
├── data/
│   └── benchmark.jsonl             # 300 parallel prompts (en, mr_dev, mr_mix)
├── docs/                           # Idea summary, experimental log & findings
├── scripts/
│   ├── build_dataset.py            # Deterministic 300-prompt dataset generator
│   ├── run_eval.py                 # Automated llama-server runner & telemetry logger
│   ├── analyze.py                  # Word-boundary regex grader & degradation plots
│   ├── cmi_and_errors.py           # 5-class error taxonomy & script retention
│   ├── stats_tests.py              # Wilson 95% CIs & paired McNemar's test
│   └── extra_metrics.py            # Parallel flip matrix, fertility & Pareto frontier
├── results/
│   ├── *.jsonl                     # Raw logs for all 15 models (13,500 inferences)
│   ├── summary.csv                 # Overall accuracy, latency, RAM & token counts
│   ├── category_breakdown.csv      # Per-category accuracy & deltas
│   ├── stats_summary.csv           # McNemar p-values & Wilson 95% CIs
│   ├── error_taxonomy.csv          # 5-class failure counts across all 45 cells
│   ├── parallel_flip_matrix.csv    # Conditional en-right vs non-en-wrong flips
│   ├── qualitative_examples.md     # Side-by-side Q8_0 vs Q2_K failure snippets
│   └── *.png                       # Degradation, error-taxonomy & Pareto plots
└── paper.pdf                       # Full manuscript
```

## Reproduction
```bash
# 1. Build llama-server from llama.cpp
git clone [https://github.com/ggml-org/llama.cpp.git](https://github.com/ggml-org/llama.cpp.git)
cmake -B llama.cpp/build -S llama.cpp && cmake --build llama.cpp/build --target llama-server -j$(nproc)

# 2. Set up Python environment
python3 -m venv venv && source venv/bin/activate
pip install requests psutil pandas matplotlib

# 3. Generate dataset & run greedy evaluation (temp=0.0, top_p=1.0, seed=42, max_tokens=256)
python3 scripts/build_dataset.py
python3 scripts/run_eval.py

# 4. Run full analysis & plotting pipeline
python3 scripts/analyze.py
python3 scripts/cmi_and_errors.py
python3 scripts/stats_tests.py
python3 scripts/extra_metrics.py
```

## Citation
```bibtex
@misc{darade2026lostincompression,
  title={Lost in Compression: Asymmetric Degradation of Sub-4-Bit Quantized LLMs on Marathi-English Code-Mixed and Devanagari Prompts},
  author={Sarthak Santosh Darade},
  year={2026},
  howpublished={\url{[https://github.com/YOUR_GITHUB_USERNAME/minglish-quant-study](https://github.com/YOUR_GITHUB_USERNAME/minglish-quant-study)}}
}
```
