import hashlib
import subprocess
import time
import itertools
import string
import os  # NEW: We need this to find files automatically

# ============================================================
# AUTO-DETECT THE WORDLIST
# ============================================================
# This is the magic line. __file__ is the path of THIS script.
# os.path.dirname() strips the filename, leaving the folder.
# os.path.join() glues the folder + "rockyou.txt" together safely.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_WORDLIST = os.path.join(SCRIPT_DIR, "rockyou.txt")

# Check if the file actually exists so we can warn the user
if not os.path.exists(DEFAULT_WORDLIST):
    print(f"[!] Warning: rockyou.txt not found at {DEFAULT_WORDLIST}")
    print(f"[!] Dictionary attacks will fail until you add it.")

def generate_hash(password):
    """
    Difficult concept: Hashing.
    We use SHA-256 to turn a plain text password into a secure hash.
    """
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def cpu_brute_force(target_hash, max_length=4):
    """
    Pure Python CPU brute-forcer.
    WARNING: Keep max_length small (4 or 5) or it will take hours!
    """
    chars = string.ascii_letters + string.digits + string.punctuation 
    
    print(f"[*] Starting CPU brute-force for hash: {target_hash}")
    start_time = time.time()
    
    for length in range(1, max_length + 1):
        for combo in itertools.product(chars, repeat=length):
            guess = ''.join(combo)
            if generate_hash(guess) == target_hash:
                elapsed = time.time() - start_time
                print(f"\n[+] PASSWORD FOUND (CPU): {guess}")
                print(f"[+] Time taken: {elapsed:.4f} seconds")
                return guess
                
    print("[-] Password not found in CPU search space.")
    return None

def cpu_dictionary_attack(target_hash, wordlist_path):
    """
    Pure Python CPU dictionary attack.
    Reads a text file line by line and checks the hash.
    """
    print(f"[*] Starting CPU Dictionary Attack with {wordlist_path}...")
    start_time = time.time()
    
    try:
        with open(wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                guess = line.strip()
                if generate_hash(guess) == target_hash:
                    elapsed = time.time() - start_time
                    print(f"\n[+] PASSWORD FOUND (CPU): {guess}")
                    print(f"[+] Time taken: {elapsed:.4f} seconds")
                    return guess
    except FileNotFoundError:
        print("[-] Error: Wordlist file not found! Check your path.")
        return None
        
    print("[-] Password not found in wordlist.")
    return None

def gpu_attack_with_hashcat(target_hash, attack_mode, payload):
    """
    Uses Python's 'subprocess' to tell Hashcat to use the GPU.
    """
    print("\n" + "="*50)
    print("[*] Starting GPU attack using Hashcat...")
    print("[*] Watch your GPU usage in Task Manager!")
    
    hashcat_path = r"C:\hashcat\hashcat-8.1.0\hashcat.exe"
    
    command = [
        hashcat_path, 
        "-m", "1400",
        "-a", attack_mode,
        target_hash, 
        payload, 
        "--force"
    ]
    
    start_time = time.time()
    result = subprocess.run(command, capture_output=True, text=True)
    
    elapsed = time.time() - start_time
    
    print(result.stdout)
    if result.stderr:
        print("Errors/Warnings:", result.stderr)
        
    print(f"\n[+] GPU Attack finished in {elapsed:.4f} seconds.")

if __name__ == "__main__":
    print("="*50)
    print("GPU/CPU Password Cracker Benchmark")
    print(f"[*] Auto-detected wordlist: {DEFAULT_WORDLIST}")
    print("="*50)

    # 1. User generates the password
    secret_password = input("\nEnter a secret password to test: ")
    if not secret_password:
        secret_password = "cat8" 
        
    target_hash = generate_hash(secret_password)
    print(f"[*] Target Hash (SHA-256) generated: {target_hash}")

    # 2. Choose Attack Method
    print("\nSelect Attack Method:")
    print("1. Brute Force (Try every combination)")
    print("2. Dictionary Attack (Use rockyou.txt)")
    method_choice = input("Enter 1 or 2: ")

    # 3. Choose Hardware
    print("\nSelect Hardware:")
    print("1. CPU (Pure Python - Good for learning logic)")
    print("2. GPU (Hashcat - Good for benchmarking)")
    hardware_choice = input("Enter 1 or 2: ")

    # 4. Execute based on choices
    if method_choice == "1": # BRUTE FORCE
        try:
            length = int(input("Enter password length to brute-force (e.g., 4): "))
            mask = "?a" * length 
            
            if hardware_choice == "1":
                print("\n[!] WARNING: CPU brute force is very slow. Keep length under 5!")
                cpu_brute_force(target_hash, max_length=length)
            elif hardware_choice == "2":
                gpu_attack_with_hashcat(target_hash, attack_mode="3", payload=mask)
            else:
                print("[-] Invalid hardware choice.")
                
        except ValueError:
            print("[-] Invalid length. Please enter a whole number.")

    elif method_choice == "2": # DICTIONARY
        # NEW: We show the user the auto-detected path, but they can override it
        print(f"\n[*] Using wordlist: {DEFAULT_WORDLIST}")
        override = input("Press Enter to use it, or type a different path: ")
        wordlist_path = override if override else DEFAULT_WORDLIST
        
        if wordlist_path:
            if hardware_choice == "1":
                cpu_dictionary_attack(target_hash, wordlist_path)
            elif hardware_choice == "2":
                gpu_attack_with_hashcat(target_hash, attack_mode="0", payload=wordlist_path)
            else:
                print("[-] Invalid hardware choice.")
        else:
            print("[-] No wordlist provided. Skipping.")
    else:
        print("[-] Invalid method choice.")
        