import hashlib
import subprocess
import time
import itertools
import string
import os
import shutil
import gzip

# ============================================================
# CONFIG
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_WORDLIST = os.path.join(SCRIPT_DIR, "rockyou.txt")
POTFILE = os.path.join(SCRIPT_DIR, "crack.pot")
MAX_CPU_LENGTH = 4  # Pure-Python brute force above this is impractical


def find_wordlist():
    """Return rockyou.txt or rockyou.txt.gz if present, else None."""
    for candidate in (DEFAULT_WORDLIST, DEFAULT_WORDLIST + ".gz"):
        if os.path.exists(candidate):
            return candidate
    return None


def find_hashcat():
    """Locate hashcat via PATH, falling back to the common Windows install path."""
    in_path = shutil.which("hashcat")
    if in_path:
        return in_path
    windows_default = r"C:\hashcat\hashcat-8.1.0\hashcat.exe"
    if os.path.exists(windows_default):
        return windows_default
    return None


# ============================================================
# CORE
# ============================================================
def generate_hash(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def cpu_brute_force(target_hash, max_length=4):
    if max_length > MAX_CPU_LENGTH:
        print(f"[-] Refusing: CPU brute force above {MAX_CPU_LENGTH} chars is impractical.")
        print(f"    Use the GPU path, or lower the length to <= {MAX_CPU_LENGTH}.")
        return None

    chars = string.ascii_letters + string.digits + string.punctuation
    print(f"[*] CPU brute-force for hash: {target_hash}")
    print(f"[*] Space: length 1..{max_length}, {len(chars)} chars per position")
    start_time = time.time()

    for length in range(1, max_length + 1):
        for combo in itertools.product(chars, repeat=length):
            guess = "".join(combo)
            if generate_hash(guess) == target_hash:
                elapsed = time.time() - start_time
                print(f"\n[+] PASSWORD FOUND (CPU): {guess}")
                print(f"[+] Time taken: {elapsed:.4f} seconds")
                return guess

    print("[-] Password not found in CPU search space.")
    return None


def cpu_dictionary_attack(target_hash, wordlist_path):
    print(f"[*] CPU dictionary attack with {wordlist_path}...")
    start_time = time.time()
    try:
        opener = gzip.open if wordlist_path.endswith(".gz") else open
        with opener(wordlist_path, "rt", encoding="utf-8", errors="ignore") as f:
            for line in f:
                guess = line.strip()
                if generate_hash(guess) == target_hash:
                    elapsed = time.time() - start_time
                    print(f"\n[+] PASSWORD FOUND (CPU): {guess}")
                    print(f"[+] Time taken: {elapsed:.4f} seconds")
                    return guess
    except FileNotFoundError:
        print(f"[-] Wordlist not found: {wordlist_path}")
        return None

    elapsed = time.time() - start_time
    print("[-] Password not found in wordlist.")
    print(f"[+] Time taken: {elapsed:.4f} seconds")
    return None


def gpu_attack_with_hashcat(target_hash, attack_mode, payload):
    print("\n" + "=" * 50)
    print("[*] GPU attack via Hashcat...")
    print("[*] Monitor GPU: Task Manager (Win), nvidia-smi, or radeontop.")

    hashcat_path = find_hashcat()
    if not hashcat_path:
        print("[-] Hashcat not found.")
        print("    Install it (https://hashcat.net/hashcat/) and ensure it's on PATH,")
        print("    then re-run.")
        return None

    command = [
        hashcat_path,
        "-m", "1400",           # raw SHA-256
        "-a", str(attack_mode), # 0=wordlist, 3=brute-force mask
        target_hash,
        payload,
        "--potfile-path", POTFILE,
        "--force",              # needed on some drivers; masks real OpenCL errors
    ]
    print(f"[*] Command: {' '.join(command)}")

    start_time = time.time()
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=3600)
    except FileNotFoundError:
        print("[-] Hashcat binary could not be executed. Check install/permissions.")
        return None
    except subprocess.TimeoutExpired:
        print("[-] Hashcat timed out after 1 hour.")
        return None

    elapsed = time.time() - start_time
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print("Errors/Warnings:", result.stderr)

    # Hashcat writes cracks to the potfile, not stdout — query it after the run.
    try:
        show = subprocess.run(
            [hashcat_path, "-m", "1400", "--show", target_hash,
             "--potfile-path", POTFILE],
            capture_output=True, text=True, timeout=60
        )
        if show.stdout.strip():
            print("\n[+] Hashcat cracked it:")
            print(show.stdout)
        else:
            print("\n[-] Hashcat did not find the password in this run.")
    except Exception as e:
        print(f"[!] Could not query potfile: {e}")

    print(f"\n[+] GPU attack finished in {elapsed:.4f} seconds.")
    return None


# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    print("=" * 50)
    print("GPU/CPU Password Cracker Benchmark")
    print("Educational use only — test only passwords you own.")
    print("=" * 50)

    detected = find_wordlist()
    if detected:
        print(f"[*] Auto-detected wordlist: {detected}")
    else:
        print(f"[!] No wordlist found. Place rockyou.txt or rockyou.txt.gz at:")
        print(f"    {DEFAULT_WORDLIST}")
        print(f"[!] Dictionary attacks will fail until you add it.")

    secret_password = input("\nEnter a secret password to test (empty = 'cat8'): ")
    if not secret_password:
        secret_password = "cat8"
        print("[*] Using default test password 'cat8'.")
    target_hash = generate_hash(secret_password)
    print(f"[*] Target hash (SHA-256): {target_hash}")

    print("\nSelect attack method:")
    print("1. Brute force (every combination)")
    print("2. Dictionary attack (rockyou.txt)")
    method_choice = input("Enter 1 or 2: ").strip()

    print("\nSelect hardware:")
    print("1. CPU (pure Python — great for learning, slow)")
    print("2. GPU (Hashcat — great for benchmarking, needs hashcat installed)")
    hardware_choice = input("Enter 1 or 2: ").strip()

    if method_choice == "1":
        try:
            length = int(input("Password length to brute-force (recommended 1-4): "))
            if length < 1:
                raise ValueError
        except ValueError:
            print("[-] Invalid length.")
        else:
            mask = "?a" * length
            if hardware_choice == "1":
                cpu_brute_force(target_hash, max_length=length)
            elif hardware_choice == "2":
                gpu_attack_with_hashcat(target_hash, attack_mode="3", payload=mask)
            else:
                print("[-] Invalid hardware choice.")
    elif method_choice == "2":
        print(f"\n[*] Suggested wordlist: {DEFAULT_WORDLIST}")
        override = input("Enter to use that path, or type a different path: ").strip()
        wordlist_path = override if override else DEFAULT_WORDLIST
        if not os.path.exists(wordlist_path):
            print(f"[-] Wordlist not found at {wordlist_path}. Skipping.")
        elif hardware_choice == "1":
            cpu_dictionary_attack(target_hash, wordlist_path)
        elif hardware_choice == "2":
            gpu_attack_with_hashcat(target_hash, attack_mode="0", payload=wordlist_path)
        else:
            print("[-] Invalid hardware choice.")
    else:
        print("[-] Invalid method choice.")
        