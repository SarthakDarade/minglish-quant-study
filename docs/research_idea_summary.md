# Research Idea Summary: Lost in Compression

**Working Title:** *Lost in Compression: Asymmetric Degradation of Sub-4-Bit Quantized LLMs on Marathi-English Code-Mixed and Devanagari Prompts*  
**Domain:** Multilingual NLP, Edge AI, Post-Training Quantization (PTQ), Low-Resource & Code-Mixed Evaluation  
**Target Venues:** arXiv (`cs.CL`), ACL/EMNLP Student Research Workshop (SRW), CALCS, MRL / LoResLM  

---

## 1. The Core Problem
Deploying Large Language Models (LLMs) on consumer CPUs and edge hardware depends on aggressive post-training quantization—particularly 2-bit and 3-bit GGUF formats via `llama.cpp`. Standard quantization benchmarks evaluate almost exclusively on **monolingual English** and frequently declare 3-bit and 2-bit models "near-lossless."

However, hundreds of millions of users in South Asia interact with AI systems using **native scripts** (such as Devanagari Marathi) or **Romanized code-mixed registers** (such as Marathi-English, or "Minglish"). Because sub-4-bit quantization compresses weight precision and often relies on English-heavy calibration datasets (`imatrix`), English-only benchmarks risk masking severe non-English collapse.

---

## 2. Research Questions & Hypotheses

| # | Research Question | Core Hypothesis |
| :--- | :--- | :--- |
| **RQ1** | **Asymmetric Degradation:** Does sub-4-bit GGUF quantization degrade Minglish (`mr_mix`) and Devanagari (`mr_dev`) significantly faster than semantically identical English (`en`) prompts? | Yes. Non-English registers will exhibit steeper accuracy cliffs below 4 bits, even when English degradation remains statistically insignificant. |
| **RQ2** | **Calibration Bias:** Do English-calibrated importance-matrix quantizers (`IQ3_XS`) selectively protect English weights at the expense of non-English registers? | Yes. `IQ3_XS` will preserve English accuracy while causing sharper drops on `mr_mix` and `mr_dev` compared to standard `Q3_K_M`. |
| **RQ3** | **Script & Tokenizer Fertility:** How does subword fertility across scripts interact with low-bit resilience and CPU systems latency? | Higher Devanagari subword fertility will correlate with steeper `Q2_K` collapse and higher prefill latency, whereas Romanized Minglish will act as a quantization buffer. |

---

## 3. Experimental Design Overview
* **Architectures (3):** `Gemma-2-2B-it`, `Llama-3.2-3B-Instruct`, `Qwen2.5-3B-Instruct`
* **Quantization Levels (5):** `Q8_0` (baseline), `Q4_K_M`, `Q3_K_M`, `IQ3_XS`, `Q2_K`
* **Parallel Dataset (300 Prompts / 900 Queries):**
  * **100 Arithmetic Reasoning:** 10 problem templates $\times$ 10 instances with Python-verified ground truths.
  * **100 Factual QA:** World/Indian capitals (30), chemical symbols (20), general science/geography/history (50).
  * **100 Sentiment Classification:** Balanced Positive (34), Negative (33), Neutral (33).
* **Total Scale:** $3 \text{ models} \times 5 \text{ quants} \times 300 \text{ prompts} \times 3 \text{ languages} = \mathbf{13,500}$ deterministic CPU inferences.
* **Statistical Rigor:** Wilson 95% confidence intervals and continuity-corrected paired **McNemar's test** ($p$-values comparing every bit-width against `Q8_0` on the exact same 300 prompts).