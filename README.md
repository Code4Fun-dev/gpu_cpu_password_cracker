# GPU/CPU Password Cracker Benchmark

> ⚠️ **Honesty note up front:** This project was **entirely AI-assisted** (generated and refactored with an AI pair-programmer). I treated the AI as a senior developer sitting next to me: it wrote the scaffolding, and **I** ran it, debugged it, fixed the bugs, and chose the features. The learning happened in the terminal, not in the code generator. I'm including this note because I believe transparency about *how* you build is more valuable than pretending you typed every line.

A Python tool that benchmarks how fast a CPU vs a GPU can crack password **hashes**, using `hashlib` for the CPU path and **Hashcat** (via `subprocess`) for the GPU path. Built to understand *why* GPUs dominate password cracking and *what* makes a password strong — entirely on my own machine, against hashes I generate myself.

---

## 🎯 What it does

1. You type a password → the script hashes it with **SHA-256** (simulating a leaked database).
2. You pick an **attack method**: Brute Force (mask) or Dictionary (wordlist).
3. You pick the **hardware**: CPU (pure Python) or GPU (Hashcat).
4. It cracks the hash and reports the time — so you can *feel* the difference.

## 📊 Benchmarks

**Test rig:** AMD Ryzen 5 8400F · NVIDIA RTX 5060 · 16 GB DDR5

| Run | Candidates | Result | Wall time | Hashcat speed |
|---|---|---|---|---|
| CPU brute-force `cat8` (len 4) | 94¹..⁴ | FOUND | 1.44 s | — |
| GPU mask `?a×4` | 81.45 M | Cracked | 3.19 s | 3.25 GH/s (22 ms compute) |
| GPU mask `?a×5` | 7.74 B | Exhausted | 5.96 s | 3.20 GH/s (54 ms compute) |
| CPU dictionary (full rockyou) | 14.34 M | not found | 8.95 s | — |
| GPU dictionary (full rockyou) | 14.34 M | Exhausted | 2.68 s | 38.6 MH/s |

### 1. CPU Baseline (Brute-force)
![CPU brute-force benchmark](benchmarks/cpu_brute.png)

### 2. GPU Brute-force (Mask Attack)
![GPU mask cracked](benchmarks/gpu_brute.png)

### 3. GPU Saturation (Exhausted Mask)
![GPU mask exhausted](benchmarks/gpu_mask_exhausted.png)

### 4. Dictionary Attack: CPU vs GPU
![CPU dictionary miss](benchmarks/cpu_dict_miss.png)
![GPU dictionary exhausted](benchmarks/gpu_dict_exhausted.png)

### 5. Proof of Concept (Dictionary Crack)
![GPU dictionary cracked](benchmarks/gpu_mask_cracked.png)

---

## 🧪 The Big Lesson: CPU vs GPU vs PCIe

On an **RTX 5060**, SHA-256:

| Attack | Throughput | Why |
|--------|-----------|-----|
| GPU Mask (`?a×5`) | **~3.20 GH/s** | Candidates generated *on* the GPU → fully saturated (99% util). |
| GPU Dictionary (rockyou) | **~38.6 MH/s** | Candidates fed from RAM over **PCIe** → GPU starves (22% util). |

**The ~84× difference** for the *same GPU*. The bottleneck wasn't compute — it was the data bus (`Host Generator + PCIe` in Hashcat's output). This is the single most important thing this project taught me: **throughput depends on where the guesses come from, not just how fast the chip is.**

Furthermore, in the dictionary test, the wall-time gap between CPU (8.95s) and GPU (2.68s) is only **~3.3×**. Why so small? Because both engines are starved by feeding 14M words. The CPU pays Python loop overhead; the GPU pays PCIe transfer + init overhead. If we look at *sustained throughput*, the GPU is actually **~24× faster**, but the raw compute time for the GPU was just **1.32 ms**. 

**Throughput ≠ latency.** On tiny tasks (like a 4-char mask), the GPU actually *loses* to Python (3.19s vs 1.44s) because of startup/autotune overhead. 

## 📚 Concepts demonstrated

- **Hashing** (SHA-256, one-way functions, why sites store hashes not plaintext)
- **Hash modes** (`-m 1400` SHA-256, `-m 0` MD5, `-m 1000` NTLM, `-m 22000` WPA)
- **Attack modes** (`-a 3` mask/brute force, `-a 0` dictionary, `-a 6` hybrid)
- **Hashcat masks** (`?a`, `?l`, `?d`, `?u`) and the `"?a" * length` Python trick
- **CPU vs GPU parallelism** (few fast cores vs thousands of slow cores)
- **`subprocess`** as a bridge between Python and a native C engine
- **`os.path` + `__file__`** for portable, non-hardcoded file paths
- **Password entropy** — why length beats complexity

## 🛠️ Requirements

- Python 3.10+
- [Hashcat](https://hashcat.net/hashcat/) (Windows binary) — set the path at the top of the script (or via the `HASHCAT_PATH` env var).
- `rockyou.txt` — the famous 2009 RockYou breach wordlist (~14M common passwords). Place it next to the script; the code auto-detects it via `os.path`.

## 🚀 Usage

```bash
python gpu_cpu_password_cracker.py
# Enter password → choose method (1=brute, 2=dict) → choose hardware (1=CPU, 2=GPU)
