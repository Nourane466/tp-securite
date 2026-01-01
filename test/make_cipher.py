# test/make_cipher.py
import sys
from pathlib import Path

# Ajoute le dossier parent (racine du projet) au chemin Python
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from crypto import normalize, vigenere_encrypt, ALPHABET


def caesar_encrypt(text: str, shift: int) -> str:
    out = []
    for ch in text:
        if ch in ALPHABET:
            out.append(ALPHABET[(ALPHABET.index(ch) + shift) % 26])
        else:
            out.append(ch)
    return "".join(out)


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print("Usage:")
        print("  py make_cipher.py caesar <shift> <plaintext.txt> <ciphertext.txt>")
        print("  py make_cipher.py vigenere <KEY> <plaintext.txt> <ciphertext.txt>")
        sys.exit(1)

    method = sys.argv[1].lower()
    key_or_shift = sys.argv[2]
    in_path = Path(sys.argv[3])
    out_path = Path(sys.argv[4])

    raw = in_path.read_text(encoding="utf-8", errors="ignore")
    pt = normalize(raw)

    if method == "caesar":
        shift = int(key_or_shift)
        ct = caesar_encrypt(pt, shift)
    elif method == "vigenere":
        ct = vigenere_encrypt(pt, key_or_shift)
    else:
        raise SystemExit("Méthode inconnue: caesar ou vigenere")

    out_path.write_text(ct, encoding="utf-8")
    print("OK. Ciphertext écrit dans:", out_path)
