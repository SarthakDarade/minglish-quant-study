import glob
import json
import math
import os
import re
import pandas as pd
import matplotlib.pyplot as plt

RESULTS_DIR = "results"
QUANT_ORDER = ["Q8_0", "Q4_K_M", "Q3_K_M", "IQ3_XS", "Q2_K"]
LANG_COLORS = {"en": "#1f77b4", "mr_mix": "#ff7f0e", "mr_dev": "#d62728"}
LANG_LABELS = {"en": "English", "mr_mix": "Minglish", "mr_dev": "Devanagari"}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", str(text).strip().lower()).strip(".,;:!?\"'`*")


def is_correct(extracted: str, ground_truth: str) -> int:
    ans = normalize(extracted)
    gt = normalize(ground_truth)
    if not ans or not gt:
        return 0
    if ans == gt:
        return 1
    pattern = r"(?<!\w)" + re.escape(gt) + r"(?!\w)"
    return int(re.search(pattern, ans) is not None)


def parse_model_quant(model_str: str):
    for q in QUANT_ORDER:
        if model_str.endswith(f"_{q}"):
            return model_str[: -(len(q) + 1)], q
    parts = model_str.rsplit("_", 1)
    return (parts[0], parts[1]) if len(parts) == 2 else (model_str, "UNKNOWN")


def pearson_r(xs, ys):
    n = len(xs)
    if n < 2:
        return float("nan")
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(num / den, 4) if den > 0 else float("nan")


def load_all():
    rows = []
    for path in sorted(glob.glob(os.path.join(RESULTS_DIR, "*.jsonl"))):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line)
                base_model, quant = parse_model_quant(rec["model"])
                ans = rec.get("extracted_answer", rec.get("output", ""))
                rec["base_model"] = base_model
                rec["quant"] = quant
                rec["correct"] = is_correct(ans, rec["ground_truth"])
                rows.append(rec)
    return pd.DataFrame(rows)


def compute_flip_matrix(df: pd.DataFrame):
    """Conditioned on prompts where Q8_0 got BOTH en and target lang right."""
    flip_rows = []
    for base_model, mdf in df.groupby("base_model"):
        piv = mdf.pivot_table(index="id", columns=["quant", "lang"], values="correct", aggfunc="first")
        for target_lang in ("mr_mix", "mr_dev"):
            if ("Q8_0", "en") not in piv.columns or ("Q8_0", target_lang) not in piv.columns:
                continue
            both_q8 = piv[(piv[("Q8_0", "en")] == 1) & (piv[("Q8_0", target_lang)] == 1)]
            n_base = len(both_q8)
            for q in QUANT_ORDER[1:]:
                if (q, "en") not in piv.columns or (q, target_lang) not in piv.columns:
                    continue
                en_ok = both_q8[(q, "en")] == 1
                tg_ok = both_q8[(q, target_lang)] == 1
                both_kept = int((en_ok & tg_ok).sum())
                only_tg_flipped = int((en_ok & ~tg_ok).sum())
                only_en_flipped = int((~en_ok & tg_ok).sum())
                both_flipped = int((~en_ok & ~tg_ok).sum())
                asymmetry_ratio = round(only_tg_flipped / only_en_flipped, 2) if only_en_flipped > 0 else float("inf")
                flip_rows.append({
                    "base_model": base_model,
                    "pair": f"en_vs_{target_lang}",
                    "quant": q,
                    "q8_both_correct": n_base,
                    "both_kept": both_kept,
                    "only_non_en_flipped": only_tg_flipped,
                    "only_en_flipped": only_en_flipped,
                    "both_flipped": both_flipped,
                    "non_en_flip_%": round((only_tg_flipped / n_base) * 100, 2) if n_base else 0.0,
                    "flip_asymmetry_x": asymmetry_ratio,
                })
    out = pd.DataFrame(flip_rows)
    out.to_csv(os.path.join(RESULTS_DIR, "parallel_flip_matrix.csv"), index=False)
    print("\n=== 1. PARALLEL FLIP MATRIX (Conditioned on Q8_0 Both Correct) ===")
    print(out.to_string(index=False))


def compute_fertility_correlation(df: pd.DataFrame):
    """Correlate subword fertility (avg_prompt_n / en_prompt_n) with Q8_0 -> Q2_K drop."""
    fert_rows = []
    for base_model, mdf in df.groupby("base_model"):
        en_tok = mdf[(mdf["quant"] == "Q8_0") & (mdf["lang"] == "en")]["prompt_n"].mean()
        for lang in ("en", "mr_mix", "mr_dev"):
            q8_sub = mdf[(mdf["quant"] == "Q8_0") & (mdf["lang"] == lang)]
            q2_sub = mdf[(mdf["quant"] == "Q2_K") & (mdf["lang"] == lang)]
            if q8_sub.empty or q2_sub.empty:
                continue
            lang_tok = q8_sub["prompt_n"].mean()
            fertility = round(lang_tok / en_tok, 3)
            q8_acc = q8_sub["correct"].mean() * 100.0
            q2_acc = q2_sub["correct"].mean() * 100.0
            delta = round(q2_acc - q8_acc, 2)
            fert_rows.append({
                "base_model": base_model,
                "lang": lang,
                "avg_prompt_n": round(lang_tok, 2),
                "fertility_vs_en": fertility,
                "q8_acc_%": round(q8_acc, 2),
                "q2_acc_%": round(q2_acc, 2),
                "delta_q2_%": delta,
            })
    fdf = pd.DataFrame(fert_rows)
    fdf.to_csv(os.path.join(RESULTS_DIR, "fertility_correlation.csv"), index=False)
    r_all = pearson_r(fdf["fertility_vs_en"].tolist(), fdf["delta_q2_%"].tolist())
    mr_dev = fdf[fdf["lang"] == "mr_dev"]
    r_dev = pearson_r(mr_dev["fertility_vs_en"].tolist(), mr_dev["delta_q2_%"].tolist())
    print("\n=== 2. TOKEN FERTILITY vs Q2_K ACCURACY DROP ===")
    print(fdf.to_string(index=False))
    print(f"\nPearson r (all 9 model-lang points): {r_all}")
    print(f"Pearson r (mr_dev only across 3 models): {r_dev}")


def plot_pareto_frontier(df: pd.DataFrame):
    """Plot Accuracy vs Mean Wall Latency (ms) per architecture."""
    agg = (
        df.groupby(["base_model", "quant", "lang"], as_index=False)
        .agg(accuracy=("correct", lambda s: s.mean() * 100.0), avg_wall_ms=("wall_ms", "mean"))
    )
    models = sorted(agg["base_model"].unique())
    fig, axes = plt.subplots(1, len(models), figsize=(16, 5), sharey=True)
    if len(models) == 1:
        axes = [axes]

    for ax, base_model in zip(axes, models):
        sub = agg[agg["base_model"] == base_model]
        for lang in ("en", "mr_mix", "mr_dev"):
            ldf = sub[sub["lang"] == lang].copy()
            ldf["quant"] = pd.Categorical(ldf["quant"], categories=QUANT_ORDER, ordered=True)
            ldf = ldf.sort_values("quant")
            ax.plot(
                ldf["avg_wall_ms"], ldf["accuracy"],
                marker="o", linewidth=1.8, color=LANG_COLORS[lang], label=LANG_LABELS[lang]
            )
            for _, r in ldf.iterrows():
                ax.annotate(
                    str(r["quant"]),
                    (r["avg_wall_ms"], r["accuracy"]),
                    textcoords="offset points", xytext=(4, 4), fontsize=7.5, alpha=0.85
                )
        ax.set_title(base_model)
        ax.set_xlabel("Mean Wall Latency (ms)")
        ax.grid(True, linestyle="--", alpha=0.45)
    axes[0].set_ylabel("Accuracy (%)")
    axes[-1].legend(loc="lower right")
    fig.suptitle("Systems Pareto Frontier: Accuracy vs. Wall-Clock Latency", fontsize=13)
    plt.tight_layout()
    out_png = os.path.join(RESULTS_DIR, "pareto_accuracy_vs_latency.png")
    plt.savefig(out_png, dpi=220)
    plt.close()
    print(f"\n=== 3. PARETO FRONTIER PLOT ===\nSaved to {out_png}")


def export_qualitative_examples(df: pd.DataFrame):
    """Export side-by-side Q8_0 vs Q2_K examples where en stayed right but mr_mix/mr_dev broke."""
    lines = ["# Qualitative Failure Examples (Q8_0 vs Q2_K)\n"]
    for base_model, mdf in df.groupby("base_model"):
        lines.append(f"\n## {base_model}\n")
        q8 = mdf[mdf["quant"] == "Q8_0"].set_index(["id", "lang"])
        q2 = mdf[mdf["quant"] == "Q2_K"].set_index(["id", "lang"])

        for target_lang in ("mr_mix", "mr_dev"):
            lines.append(f"### {target_lang} (English intact at Q2_K, {target_lang} failed)\n")
            found = 0
            for pid in sorted(mdf["id"].unique()):
                if found >= 3:
                    break
                try:
                    q8_en, q8_tg = q8.loc[(pid, "en")], q8.loc[(pid, target_lang)]
                    q2_en, q2_tg = q2.loc[(pid, "en")], q2.loc[(pid, target_lang)]
                except KeyError:
                    continue
                if q8_en["correct"] == 1 and q8_tg["correct"] == 1 and q2_en["correct"] == 1 and q2_tg["correct"] == 0:
                    q8_out = str(q8_tg["output"]).replace("\n", " ")[:220]
                    q2_out = str(q2_tg["output"]).replace("\n", " ")[:220]
                    lines.append(
                        f"- **{pid}** (`{q8_tg['category']}`, GT: `{q8_tg['ground_truth']}`)\n"
                        f"  - `Q8_0 ({target_lang})` -> Extracted: `{q8_tg['extracted_answer']}` | Output: {q8_out}\n"
                        f"  - `Q2_K ({target_lang})` -> Extracted: `{q2_tg['extracted_answer']}` | Output: {q2_out}\n"
                    )
                    found += 1

    out_md = os.path.join(RESULTS_DIR, "qualitative_examples.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"\n=== 4. QUALITATIVE EXAMPLES ===\nSaved to {out_md}")


def main():
    df = load_all()
    compute_flip_matrix(df)
    compute_fertility_correlation(df)
    plot_pareto_frontier(df)
    export_qualitative_examples(df)


if __name__ == "__main__":
    main()
