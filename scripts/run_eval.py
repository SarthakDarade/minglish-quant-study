import json
import time
import glob
import os
import re
import subprocess
import requests
import psutil

SERVER_BIN = "./llama.cpp/build/bin/llama-server"
DATASET_PATH = "data/benchmark.jsonl"
MODELS_DIR = "models"
RESULTS_DIR = "results"
PORT = 8080
BASE_URL = f"http://127.0.0.1:{PORT}"

os.makedirs(RESULTS_DIR, exist_ok=True)


def wait_for_server(timeout=180):
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = requests.get(f"{BASE_URL}/health", timeout=2)
            if r.status_code == 200 and r.json().get("status") == "ok":
                return True
        except Exception:
            pass
        time.sleep(1)
    raise RuntimeError("llama-server failed to become healthy within timeout.")


def extract_answer(text: str) -> str:
    matches = re.findall(r"answer\s*:\s*([^\n]+)", text, flags=re.IGNORECASE)
    if matches:
        return matches[-1].strip().strip("*`.\"'")
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    return lines[-1] if lines else ""


def load_completed(out_path):
    done = set()
    if os.path.exists(out_path):
        with open(out_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    done.add((rec["id"], rec["lang"]))
    return done


def start_server(model_path):
    proc = subprocess.Popen(
        [SERVER_BIN, "-m", model_path, "-c", "2048", "--host", "127.0.0.1", "--port", str(PORT)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    wait_for_server()
    return proc


def stop_server(proc):
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()


def run_model(model_path, dataset):
    model_name = os.path.splitext(os.path.basename(model_path))[0]
    out_path = os.path.join(RESULTS_DIR, f"{model_name}.jsonl")
    completed = load_completed(out_path)

    print(f"\n=== Starting {model_name} ({len(completed)}/{len(dataset)*3} already done) ===")
    if len(completed) >= len(dataset) * 3:
        print(f"Skipping {model_name} (already complete).")
        return

    proc = start_server(model_path)

    try:
        ps_proc = psutil.Process(proc.pid)
        peak_ram_mb = 0.0

        with open(out_path, "a", encoding="utf-8") as out_f:
            for item in dataset:
                for lang in ("en", "mr_dev", "mr_mix"):
                    if (item["id"], lang) in completed:
                        continue

                    payload = {
                        "temperature": 0.0,
                        "top_p": 1.0,
                        "seed": 42,
                        "max_tokens": 256,
                        "messages": [{"role": "user", "content": item[lang]}],
                    }

                    t0 = time.perf_counter()
                    try:
                        r = requests.post(
                            f"{BASE_URL}/v1/chat/completions",
                            json=payload,
                            timeout=300,
                        )
                        wall_ms = (time.perf_counter() - t0) * 1000.0
                        r.raise_for_status()
                        data = r.json()
                        timings = data.get("timings", {})
                        output_text = data["choices"][0]["message"]["content"].strip()
                        extracted = extract_answer(output_text)
                    except requests.exceptions.RequestException as e:
                        wall_ms = (time.perf_counter() - t0) * 1000.0
                        timings = {}
                        output_text = f"__TIMEOUT__: {e}"
                        extracted = ""
                        print(f"[{model_name}] {item['id']} ({lang}) TIMED OUT — restarting server...")
                        stop_server(proc)
                        proc = start_server(model_path)
                        ps_proc = psutil.Process(proc.pid)

                    rss_mb = ps_proc.memory_info().rss / (1024 * 1024)
                    peak_ram_mb = max(peak_ram_mb, rss_mb)

                    record = {
                        "model": model_name,
                        "id": item["id"],
                        "category": item["category"],
                        "lang": lang,
                        "ground_truth": item["ground_truth"],
                        "extracted_answer": extracted,
                        "output": output_text,
                        "prompt_n": timings.get("prompt_n"),
                        "predicted_n": timings.get("predicted_n"),
                        "prompt_ms": timings.get("prompt_ms"),
                        "predicted_per_second": timings.get("predicted_per_second"),
                        "wall_ms": round(wall_ms, 2),
                        "ram_mb": round(rss_mb, 2),
                        "peak_ram_mb": round(peak_ram_mb, 2),
                    }
                    out_f.write(json.dumps(record, ensure_ascii=False) + "\n")
                    out_f.flush()
                    print(f"[{model_name}] {item['id']} ({lang}) | tok={timings.get('prompt_n')} | ans={extracted[:30]!r}")

    finally:
        stop_server(proc)


def main():
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        dataset = [json.loads(line) for line in f if line.strip()]

    models = sorted(glob.glob(os.path.join(MODELS_DIR, "*.gguf")))
    if not models:
        raise FileNotFoundError(f"No .gguf files found in {MODELS_DIR}/")

    for model_path in models:
        run_model(model_path, dataset)

    print("\nAll models finished.")


if __name__ == "__main__":
    main()
