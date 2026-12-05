# Verified Results & Research Findings ($N = 300$ per Language)

All results below are derived from the complete **13,500-inference** benchmark (`results/summary.csv`, `results/category_breakdown.csv`, and `results/stats_summary.csv`).

---

## 1. Overall Quantization Degradation (`Q8_0` $\rightarrow$ `Q2_K`)

Significance via continuity-corrected paired McNemar's test against `Q8_0` (`ns`: not significant, `*` $p < 0.05$, `**` $p < 0.01$, `***` $p < 0.001$).

| Model | English (`en`) `Q8_0` $\rightarrow$ `Q2_K` | Minglish (`mr_mix`) `Q8_0` $\rightarrow$ `Q2_K` | Devanagari (`mr_dev`) `Q8_0` $\rightarrow$ `Q2_K` | Devanagari Fertility (`mr_dev / en`) |
| :--- | :---: | :---: | :---: | :---: |
| **`Llama-3.2-3B`** | 93.33% $\rightarrow$ 90.00% (**-3.33%**, `ns`, $p=0.1227$) | 75.33% $\rightarrow$ 58.67% (**-16.66%**, `***`, $p=9.58\times 10^{-7}$) | 41.33% $\rightarrow$ 30.33% (**-11.00%**, `**`, $p=0.0036$) | **2.00x** (55.7 vs 27.8 tok) |
| **`Qwen2.5-3B`** | 95.00% $\rightarrow$ 78.00% (**-17.00%**, `***`, $p=1.75\times 10^{-9}$) | 77.00% $\rightarrow$ 52.33% (**-24.67%**, `***`, $p=1.42\times 10^{-14}$) | 42.33% $\rightarrow$ 9.67% (**-32.66%**, `***`, $p=1.78\times 10^{-17}$) | **3.15x** (91.9 vs 29.2 tok) |
| **`Gemma-2-2B`** | 93.67% $\rightarrow$ 78.67% (**-15.00%**, `***`, $p=7.22\times 10^{-10}$) | 80.00% $\rightarrow$ 58.33% (**-21.67%**, `***`, $p=6.85\times 10^{-14}$) | 69.00% $\rightarrow$ 40.67% (**-28.33%**, `***`, $p=3.11\times 10^{-17}$) | **1.54x** (57.3 vs 37.2 tok) |

---

## 2. Five Headline Findings

1. **The "Invisible" Sub-4-Bit Collapse (`Llama-3.2-3B`):**  
   At both `Q3_K_M` ($p = 0.1859$) and `Q2_K` ($p = 0.1227$), English degradation is statistically indistinguishable from zero. On the exact same prompts in Minglish, accuracy drops significantly at `Q3_K_M` (**-9.33%**, $p = 4.91 \times 10^{-4}$) and `Q2_K` (**-16.66%**, $p = 9.58 \times 10^{-7}$)—a **5x steeper collapse** invisible to English-only benchmarks.

2. **English `imatrix` Calibration Bias (`Qwen2.5-3B`):**  
   Standard 3-bit quantization (`Q3_K_M`) preserves Minglish with no significant loss (`77.00%` $\rightarrow$ `76.00%`, $p = 0.8011$, `ns`). Switching to English-calibrated `IQ3_XS` triggers a sharp, significant drop on Minglish (**-9.67%**, $p = 1.96 \times 10^{-5}$) and crushes Devanagari (**-25.33%**, $p = 1.92 \times 10^{-13}$), while also running slower on CPU (`4.76 tok/s` vs. `9.36 tok/s`).

3. **Arithmetic Reasoning Suffers the Sharpest Linguistic Divergence:**  
   At `Q2_K`, `Gemma-2-2B` loses only **-3.0%** on English reasoning (`88%` $\rightarrow$ `85%`), but plunges **-30.0%** on Minglish reasoning (`82%` $\rightarrow$ `52%`) and **-37.0%** on Devanagari reasoning (`51%` $\rightarrow$ `14%`). `Qwen2.5-3B` shows the same pattern (`en` -11%, `mr_mix` -31%, `mr_dev` -27%).

4. **Romanization Acts as a Quantization Buffer:**  
   Across all 15 model-quantization pairs, Romanized Minglish (`mr_mix`) incurs only a **1.10x–1.21x** token overhead (compared to **1.54x–3.15x** for Devanagari) and retains **+11% to +50%** higher accuracy than Devanagari.

5. **Transparent Anomaly (`Llama-3.2-3B Q4_K_M`):**  
   On `Llama-3.2-3B`, Devanagari accuracy *improved* from `Q8_0` (`41.33%`) to `Q4_K_M` (`57.33%`, $p = 3.04 \times 10^{-8}$) before collapsing at `Q2_K` (`30.33%`). Error taxonomy inspection shows that `Q8_0` suffered chronic instruction-formatting failures on Devanagari, which moderate 4-bit weight perturbation incidentally mitigated.

---

## 3. Practical Recommendations for Edge AI Practitioners
* **Avoid `Q2_K` for multilingual deployments**—even when English benchmarks look acceptable.
* **Avoid English-calibrated `IQ3` checkpoints** on CPU; they degrade non-English accuracy and fall off the latency Pareto frontier compared to `Q3_K_M` and `Q4_K_M`.
* **Default to `Q4_K_M`** as the safest accuracy-latency-RAM sweet spot for Indian code-mixed and native-script workloads.