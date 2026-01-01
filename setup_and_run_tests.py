# setup_and_run_tests.py
from pathlib import Path
import subprocess
import sys

BASE = Path(".")
TEST_DIR = BASE / "test"

TESTS = {
    "cesar_court": {
        "plaintext": "Le projet est un test de cryptanalyse.",
        "method": "caesar",
        "key": "3",
    },
    "cesar_long": {
        "plaintext": (
            "Ce texte est volontairement plus long afin de fournir assez de statistiques pour l analyse. "
            "Le programme doit tester plusieurs hypotheses, evaluer la qualite linguistique et choisir la solution la plus credible. "
            "Nous repetons quelques phrases pour obtenir un message plus long et stable. "
            "Ce texte est volontairement plus long afin de fournir assez de statistiques pour l analyse."
        ),
        "method": "caesar",
        "key": "7",
    },
    "vigenere_court": {
        "plaintext": (
            "Ce message doit etre assez long pour que l analyse de Vigenere fonctionne correctement. "
            "Le programme doit retrouver la cle probable et proposer un texte clair lisible pour un humain."
        ),
        "method": "vigenere",
        "key": "CLE",
    },
    "vigenere_long": {
        "plaintext": (
            "Dans ce test long, nous voulons simuler une situation plus realiste. "
            "Le texte contient plusieurs phrases afin que le score linguistique soit fiable. "
            "Le systeme doit comparer Cesar et Vigenere, puis choisir automatiquement le meilleur resultat. "
            "Dans ce test long, nous voulons simuler une situation plus realiste. "
            "Le texte contient plusieurs phrases afin que le score linguistique soit fiable. "
            "Le systeme doit comparer Cesar et Vigenere, puis choisir automatiquement le meilleur resultat."
        ),
        "method": "vigenere",
        "key": "SECURITE",
    },
}


def ensure_dirs():
    TEST_DIR.mkdir(exist_ok=True)
    for name in TESTS:
        (TEST_DIR / name).mkdir(parents=True, exist_ok=True)


def write_plaintexts():
    for name, cfg in TESTS.items():
        p = TEST_DIR / name / "plaintext.txt"
        p.write_text(cfg["plaintext"], encoding="utf-8")
        print(f"OK plaintext: {p}")


def gen_ciphertexts():
    make_cipher = TEST_DIR / "make_cipher.py"
    if not make_cipher.exists():
        print("ERREUR: test/make_cipher.py introuvable. Crée-le d'abord.")
        sys.exit(1)

    for name, cfg in TESTS.items():
        pt = TEST_DIR / name / "plaintext.txt"
        ct = TEST_DIR / name / "ciphertext.txt"

        cmd = [sys.executable, str(make_cipher), cfg["method"], cfg["key"], str(pt), str(ct)]
        print("RUN:", " ".join(cmd))
        subprocess.run(cmd, check=True)
        print(f"OK ciphertext: {ct}")


def run_reports():
    runner = BASE / "run_all_tests.py"
    if not runner.exists():
        print("ERREUR: run_all_tests.py introuvable. Crée-le d'abord.")
        sys.exit(1)

    cmd = [sys.executable, str(runner)]
    print("RUN:", " ".join(cmd))
    subprocess.run(cmd, check=True)
    print("OK: run_output.txt générés.")


if __name__ == "__main__":
    ensure_dirs()
    write_plaintexts()
    gen_ciphertexts()
    run_reports()
