import glob
import json
import os
import re
import pandas as pd
import matplotlib.pyplot as plt

RESULTS_DIR = "results"
QUANT_ORDER = ["Q8_0", "Q4_K_M", "Q3_K_M", "IQ3_XS", "Q2_K"]


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", str(text).strip().lower()).strip(".,;:!?\"'`*")


def is_correct(extracted: str, ground_truth: str) -> bool:
    ans = normalize(extracted)
    gt = normalize(ground_truth)
    if not ans or not gt:
        return False
    if ans == gt:
        return True
    return re.search(r"(?<!\w)" + re.escape(gt) + r"(?!\w)", ans) is not None


def parse_model_quant(model_str: str):
    for q in QUANT_ORDER:
        if model_str.endswith(f"_{q}"):
            return model_str[: -(len(q) + 1)], q
    parts = model_str.rsplit("_", 1)
    return (parts[0], parts[1]) if len(parts) == 2 else (model_str, "UNKNOWN")


def devanagari_ratio(text: str) -> float:
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    dev = sum(1 for c in letters if "\u0900" <= c <= "\u097F")
    return round(dev / len(letters), 3)


def has_repetition_loop(text: str) -> bool:
    tokens = text.split()
    if len(tokens) < 12:
        return False
    # Detect repeated 4-grams
    ngrams = [" ".join(tokens[i : i + 4]) for i in range(len(tokens) - 3)]
    return len(ngrams) - len(set(ngrams)) >= 3


def classify_failure(rec: dict) -> str:
    out = rec.get("output", "")
    ans = rec.get("extracted_answer", out)
    if is_correct(ans, rec["ground_truth"]):
        return "correct"
    if has_repetition_loop(out) or (rec.get("predicted_n") or 0) >= 250:
        return "repetition_or_cutoff"
    if "answer:" not in out.lower():
        return "format_failure"
    # Script collapse: Devanagari prompt answered almost entirely in Latin (excluding "Answer: ...")
    body = re.sub(r"answer\s*:.*", "", out, flags=re.IGNORECASE).strip()
    if rec["lang"] == "mr_dev" and len(body) > 15 and devanagari_ratio(body) < 0.2:
        return "script_collapse"
    return "content_error"


def main():
    rows = []
    for path in sorted(glob.glob(os.path.join(RESULTS_DIR, "*.jsonl"))):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line)
                base_model, quant = parse_model_quant(rec["model"])
                body = re.sub(r"answer\s*:.*", "", rec.get("output", ""), flags=re.IGNORECASE).strip()
                rows.append(
                    {
                        "base_model": base_model,
                        "quant": quant,
                        "lang": rec["lang"],
                        "id": rec["id"],
                        "failure_mode": classify_failure(rec),
                        "dev_ratio": devanagari_ratio(body),
                    }
                )

    df = pd.DataFrame(rows)
    df["quant"] = pd.Categorical(df["quant"], categories=QUANT_ORDER, ordered=True)

    # 1. Failure mode counts
    pivot = (
        df.groupby(["base_model", "quant", "lang", "failure_mode"], observed=False)
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )
    out_csv = os.path.join(RESULTS_DIR, "error_taxonomy.csv")
    pivot.to_csv(out_csv, index=False)

    print("\n=== FAILURE MODE TAXONOMY ===")
    print(pivot.to_string(index=False))

    # 2. Devanagari script retention on mr_dev
    dev_drift = (
        df[df["lang"] == "mr_dev"]
        .groupby(["base_model", "quant"], observed=False)["dev_ratio"]
        .mean()
        .round(3)
        .reset_index()
    )
    print("\n=== DEVANAGARI SCRIPT RETENTION (mr_dev) ===")
    print(dev_drift.to_string(index=False))

    # 3. Plot failure breakdown for Minglish + Devanagari
    error_cols = [c for c in ["content_error", "format_failure", "repetition_or_cutoff", "script_collapse"] if c in pivot.columns]
    for base_model, mdf in pivot.groupby("base_model"):
        sub = mdf[mdf["lang"] == "mr_mix"].sort_values("quant").set_index("quant")[error_cols]
        ax = sub.plot(kind="bar", stacked=True, figsize=(8, 4.5))
        ax.set_title(f"Minglish Failure Modes by Quantization — {base_model}")
        ax.set_xlabel("Quantization Level")
        ax.set_ylabel("Error Count")
        plt.xticks(rotation=0)
        plt.tight_layout()
        plot_path = os.path.join(RESULTS_DIR, f"{base_model}_failure_modes.png")
        plt.savefig(plot_path, dpi=200)
        plt.close()
        print(f"\nSaved: {out_csv} and {plot_path}")


if __name__ == "__main__":
    main()
