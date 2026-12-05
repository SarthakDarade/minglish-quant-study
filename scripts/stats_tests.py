import glob
import json
import math
import os
import re
import pandas as pd

RESULTS_DIR = "results"
QUANT_ORDER = ["Q8_0", "Q4_K_M", "Q3_K_M", "IQ3_XS", "Q2_K"]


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


def wilson_ci(k: int, n: int, z: float = 1.959964):
    if n == 0:
        return 0.0, 0.0
    p = k / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = (z * math.sqrt((p * (1 - p) + z**2 / (4 * n)) / n)) / denom
    return round(max(0.0, center - half) * 100, 2), round(min(1.0, center + half) * 100, 2)


def mcnemar_p(b: int, c: int) -> float:
    """Continuity-corrected McNemar's test p-value (two-sided)."""
    n_disc = b + c
    if n_disc == 0:
        return 1.0
    if abs(b - c) <= 1:
        return 1.0
    chi2 = ((abs(b - c) - 1) ** 2) / n_disc
    return math.erfc(math.sqrt(chi2 / 2.0))


def sig_stars(p: float) -> str:
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "ns"


def main():
    rows = []
    for path in sorted(glob.glob(os.path.join(RESULTS_DIR, "*.jsonl"))):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line)
                base_model, quant = parse_model_quant(rec["model"])
                ans = rec.get("extracted_answer", rec.get("output", ""))
                rows.append({
                    "base_model": base_model,
                    "quant": quant,
                    "lang": rec["lang"],
                    "id": rec["id"],
                    "correct": is_correct(ans, rec["ground_truth"]),
                })

    df = pd.DataFrame(rows)
    out_rows = []

    for (base_model, lang), grp in df.groupby(["base_model", "lang"]):
        q8_map = grp[grp["quant"] == "Q8_0"].set_index("id")["correct"].to_dict()

        for quant in QUANT_ORDER:
            sub = grp[grp["quant"] == quant]
            if sub.empty:
                continue
            n = len(sub)
            k = int(sub["correct"].sum())
            acc = round((k / n) * 100, 2)
            ci_lo, ci_hi = wilson_ci(k, n)

            if quant == "Q8_0":
                b = c = 0
                p_val = 1.0
                sig = "baseline"
            else:
                q_map = sub.set_index("id")["correct"].to_dict()
                common_ids = set(q8_map.keys()) & set(q_map.keys())
                # b: Q8 right, quant wrong | c: Q8 wrong, quant right
                b = sum(1 for i in common_ids if q8_map[i] == 1 and q_map[i] == 0)
                c = sum(1 for i in common_ids if q8_map[i] == 0 and q_map[i] == 1)
                p_val = mcnemar_p(b, c)
                sig = sig_stars(p_val)

            out_rows.append({
                "base_model": base_model,
                "quant": quant,
                "lang": lang,
                "acc_%": acc,
                "95%_CI": f"[{ci_lo}, {ci_hi}]",
                "q8_only(b)": b,
                "q_only(c)": c,
                "p_value": f"{p_val:.2e}" if p_val < 0.001 else f"{p_val:.4f}",
                "sig": sig,
            })

    res_df = pd.DataFrame(out_rows)
    out_csv = os.path.join(RESULTS_DIR, "stats_summary.csv")
    res_df.to_csv(out_csv, index=False)

    print("\n=== STATISTICAL SIGNIFICANCE (McNemar's Test vs Q8_0 + Wilson 95% CI) ===")
    print(res_df.to_string(index=False))
    print(f"\nSaved to {out_csv}")


if __name__ == "__main__":
    main()
