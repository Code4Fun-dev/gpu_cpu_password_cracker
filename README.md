# GPU/CPU Password Cracker Benchmark

> ⚠️ **Honesty note up front:** This project was **entirely AI-assisted** (generated
> and refactored with an AI pair-programmer). I treated the AI as a senior developer
> sitting next to me: it wrote the scaffolding, and **I** ran it, debugged it, fixed
> the bugs, and chose the features. The learning happened in the terminal, not in the
> code generator. I'm including this note because I believe transparency about *how*
> you build is more valuable than pretending you typed every line.

A Python tool that benchmarks how fast a CPU vs a GPU can crack password **hashes**,
using `hashlib` for the CPU path and **Hashcat** (via `subprocess`) for the GPU path.
Built to understand *why* GPUs dominate password cracking and *what* makes a password
strong — entirely on my own machine, against hashes I generate myself.

---

## 🎯 What it does

1. You type a password → the script hashes it with **SHA-256** (simulating a leaked
   database).
2. You pick an **attack method**: Brute Force (mask) or Dictionary (wordlist).
3. You pick the **hardware**: CPU (pure Python) or GPU (Hashcat).
4. It cracks the hash and reports the time — so you can *feel* the difference.

## 🧪 The big lesson: CPU vs GPU vs PCIe

On an **RTX 5060**, SHA-256:

| Attack | Candidates | Throughput | Why |
|--------|-----------|-----------|-----|
| Mask (8 lowercase) | ~208 billion | **~3.16 GH/s** | Candidates generated *on* the GPU → fully saturated |
| Dictionary (rockyou) | ~14.3 million | **~2.9 MH/s** | Candidates fed from RAM over **PCIe** → GPU *starves* |

A **1000× difference** for the *same GPU*. The bottleneck wasn't compute — it was the
data bus (`Host Generator + PCIe` in Hashcat's output). This is the single most
important thing this project taught me: **throughput depends on where the guesses come
from, not just how fast the chip is.**

## 📚 Concepts demonstrated

- **Hashing** (SHA-256, one-way functions, why sites store hashes not plaintext)
- **Hash modes** (`-m 1400` SHA-256, `-m 0` MD5, `-m 1000` NTLM, `-m 22000` WPA)
- **Attack modes** (`-a 3` mask/brute force, `-a 0` dictionary, `-a 6` hybrid)
- **Hashcat masks** (`?a`, `?l`, `?d`, `?u`) and the `"?a" * length` Python trick
- **CPU vs GPU parallelism** (few fast cores vs thousands of slow cores)
- **`subprocess`** as a bridge between Python and a native C++ engine
- **`os.path` + `__file__`** for portable, non-hardcoded file paths
- **Password entropy** — why length beats complexity

## 🛠️ Requirements

- Python 3.10+
- [Hashcat](https://hashcat.net/hashcat/) (Windows binary) — set the path at the top
  of the script (or via the `HASHCAT_PATH` env var).
- `rockyou.txt` — the famous 2009 RockYou breach wordlist (~14M common passwords).
  Place it next to the script; the code auto-detects it via `os.path`.

## 🚀 Usage

```bash
python gpu_cpu_password_cracker.py
# Enter password → choose method (1=brute, 2=dict) → choose hardware (1=CPU, 2=GPU)
