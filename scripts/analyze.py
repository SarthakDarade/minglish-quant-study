import glob
import json
import os
import re
import pandas as pd
import matplotlib.pyplot as plt

RESULTS_DIR = "results"
QUANT_ORDER = ["Q8_0", "Q4_K_M", "Q3_K_M", "IQ3_XS", "Q2_K"]
CATEGORIES = ["reasoning", "factual", "classification"]
LANG_LABELS = {
    "en": "English",
    "mr_dev": "Marathi (Devanagari)",
    "mr_mix": "Minglish (Code-Mixed)",
}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", str(text).strip().lower()).strip(".,;:!?\"'`*")


def is_correct(extracted: str, ground_truth: str) -> int:
    ans = normalize(extracted)
    gt = normalize(ground_truth)
    if not ans or not gt:
        return 0
    if ans == gt:
        return 1
    # Word-boundary match prevents "0" matching "10" or "au" matching "august"
    pattern = r"(?<!\w)" + re.escape(gt) + r"(?!\w)"
    return int(re.search(pattern, ans) is not None)


def parse_model_quant(model_str: str):
    for q in QUANT_ORDER:
        if model_str.endswith(f"_{q}"):
            return model_str[: -(len(q) + 1)], q
    parts = model_str.rsplit("_", 1)
    return (parts[0], parts[1]) if len(parts) == 2 else (model_str, "UNKNOWN")


def add_delta(df: pd.DataFrame, group_cols: list) -> pd.DataFrame:
    baselines = (
        df[df["quant"] == "Q8_0"]
        .set_index(group_cols)["accuracy"]
        .to_dict()
    )
    df["delta_vs_q8"] = df.apply(
        lambda r: round(
            r["accuracy"] - baselines.get(tuple(r[c] for c in group_cols), r["accuracy"]),
            2,
        ),
        axis=1,
    )
    return df


def main():
    rows = []
    for path in sorted(glob.glob(os.path.join(RESULTS_DIR, "*.jsonl"))):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line)
                base_model, quant = parse_model_quant(rec["model"])
                rec["base_model"] = base_model
                rec["quant"] = quant
                ans = rec.get("extracted_answer", rec.get("output", ""))
                rec["correct"] = is_correct(ans, rec["ground_truth"])
                rows.append(rec)

    if not rows:
        raise RuntimeError("No result records found in results/*.jsonl")

    df = pd.DataFrame(rows)

    # 1. Overall summary with avg_prompt_n
    summary = (
        df.groupby(["base_model", "quant", "lang"], as_index=False)
        .agg(
            n=("correct", "count"),
            accuracy=("correct", lambda s: round(s.mean() * 100.0, 2)),
            avg_prompt_n=("prompt_n", lambda s: round(s.mean(), 1)),
            avg_prompt_ms=("prompt_ms", lambda s: round(s.mean(), 1)),
            avg_tok_s=("predicted_per_second", lambda s: round(s.mean(), 2)),
            peak_ram_mb=("peak_ram_mb", "max"),
        )
    )
    summary = add_delta(summary, ["base_model", "lang"])
    summary["quant"] = pd.Categorical(summary["quant"], categories=QUANT_ORDER, ordered=True)
    summary = summary.sort_values(["base_model", "quant", "lang"])

    summary_csv = os.path.join(RESULTS_DIR, "summary.csv")
    summary.to_csv(summary_csv, index=False)

    print("\n=== OVERALL QUANTIZATION SUMMARY ===")
    print(summary.to_string(index=False))

    # 2. Category breakdown
    cat_summary = (
        df.groupby(["base_model", "quant", "category", "lang"], as_index=False)
        .agg(
            n=("correct", "count"),
            accuracy=("correct", lambda s: round(s.mean() * 100.0, 2)),
        )
    )
    cat_summary = add_delta(cat_summary, ["base_model", "category", "lang"])
    cat_summary["quant"] = pd.Categorical(cat_summary["quant"], categories=QUANT_ORDER, ordered=True)
    cat_summary = cat_summary.sort_values(["base_model", "category", "quant", "lang"])

    cat_csv = os.path.join(RESULTS_DIR, "category_breakdown.csv")
    cat_summary.to_csv(cat_csv, index=False)

    print("\n=== CATEGORY ACCURACY BREAKDOWN ===")
    print(cat_summary.to_string(index=False))
    print(f"\nSaved: {summary_csv} and {cat_csv}")

    # 3. Plots per base model
    for base_model, mdf in summary.groupby("base_model"):
        # Overall degradation curve
        plt.figure(figsize=(8, 5))
        for lang, label in LANG_LABELS.items():
            ldf = mdf[mdf["lang"] == lang].sort_values("quant")
            if not ldf.empty:
                plt.plot(ldf["quant"].astype(str), ldf["accuracy"], marker="o", linewidth=2, label=label)
        plt.title(f"Overall Quantization Degradation — {base_model}")
        plt.xlabel("Quantization Level")
        plt.ylabel("Accuracy (%)")
        plt.ylim(-5, 105)
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.legend()
        plt.tight_layout()
        p1 = os.path.join(RESULTS_DIR, f"{base_model}_degradation.png")
        plt.savefig(p1, dpi=200)
        plt.close()

        # Category 1x3 subplot
        fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), sharey=True)
        cmdf = cat_summary[cat_summary["base_model"] == base_model]
        for ax, cat in zip(axes, CATEGORIES):
            sub = cmdf[cmdf["category"] == cat]
            for lang, label in LANG_LABELS.items():
                ldf = sub[sub["lang"] == lang].sort_values("quant")
                if not ldf.empty:
                    ax.plot(ldf["quant"].astype(str), ldf["accuracy"], marker="o", linewidth=2, label=label)
            ax.set_title(cat.capitalize())
            ax.set_xlabel("Quantization")
            ax.set_ylim(-5, 105)
            ax.grid(True, linestyle="--", alpha=0.5)
            ax.tick_params(axis="x", rotation=25)
        axes[0].set_ylabel("Accuracy (%)")
        axes[-1].legend(loc="lower left")
        fig.suptitle(f"Category Degradation — {base_model}", fontsize=13)
        plt.tight_layout()
        p2 = os.path.join(RESULTS_DIR, f"{base_model}_category_degradation.png")
        plt.savefig(p2, dpi=200)
        plt.close()
        print(f"Saved plots: {p1}, {p2}")


if __name__ == "__main__":
    main()
