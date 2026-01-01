# build_words_fr.py
import sys
import unicodedata
import re
A2Z = re.compile(r"^[A-Z]{2,}$")
def deaccent(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", s)
        if unicodedata.category(c) != "Mn"
    )

def clean_word(w: str) -> str:
    w = w.strip()
    if not w:
        return ""
    # hunspell: "mot/FLAGS"
    if "/" in w:
        w = w.split("/", 1)[0]
    w = deaccent(w).upper()
    # garder uniquement lettres
    w = "".join(c for c in w if "A" <= c <= "Z")
    return w

def main(dic_path: str, out_path: str):
    words = set()
    with open(dic_path, "r", encoding="utf-8", errors="ignore") as f:
        first = True
        for line in f:
            if first:
                first = False
                # première ligne = nombre de mots (souvent), on l'ignore
                continue
            w = clean_word(line)
            if w and A2Z.match(w):
                words.add(w)

    with open(out_path, "w", encoding="utf-8") as out:
        for w in sorted(words):
            out.write(w + "\n")

    print(f"OK: {len(words)} mots écrits dans {out_path}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: py build_words_fr.py <chemin_dic> <words_fr.txt>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
