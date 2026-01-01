# scoring.py
import re
from pathlib import Path

WORD_RE = re.compile(r"[A-Z]{2,}")

COMMON_NGRAMS = [
    "ES", "DE", "LE", "RE", "EN", "ON", "NT", "OU", "QU", "AI", "TE", "SE",
    "ENT", "QUE", "LES", "ION", "DES", "AIT", "EST", "POU", "PAR", "DAN"
]
# fallback minimal si words_fr.txt absent
FALLBACK_WORDS = {
    "LE","LA","LES","DE","DES","UN","UNE","ET","EST","EN","QUE","QUI","POUR",
    "DANS","PAS","SUR","AVEC","PLUS","NE","SE","CE","IL","ELLE","ON","NOUS",
    "VOUS","JE","TU","AU","AUX","DU","COMME","SON","SA","SES"
}
WORDS = set()
def load_words(path: str = "words_fr.txt") -> set[str]:
    p = Path(path)
    if not p.exists():
        return set(FALLBACK_WORDS)

    words = set()
    with p.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            w = line.strip().upper()
            if len(w) >= 2 and w.isalpha():
                words.add(w)
    return words


WORDS = load_words("words_fr.txt")


def score_text(text: str) -> tuple[float, dict]:
    t = text

    # 1) n-gram hits
    ngram_hits = sum(t.count(ng) for ng in COMMON_NGRAMS)

    # 2) dictionnaire
    words = WORD_RE.findall(t)
    if words:
        hits = sum(1 for w in words if w in WORDS)
        dict_ratio = hits / len(words)
    else:
        hits = 0
        dict_ratio = 0.0

    # 3) pénalités simples
    rare_penalty = sum(t.count(ch) for ch in ["W", "K", "X", "Q"])  # Q peut aider à détecter du faux FR
    junk_penalty = t.count("  ")

    # Poids (tu peux ajuster, mais ça marche bien en pratique)
    score = (2.0 * ngram_hits) + (120.0 * dict_ratio) + (0.2 * hits) - (1.5 * rare_penalty) - (0.5 * junk_penalty)

    details = {
        "ngram_hits": ngram_hits,
        "dict_hits": hits,
        "dict_ratio": round(dict_ratio, 3),
        "rare_penalty": rare_penalty,
        "junk_penalty": junk_penalty,
        "score": round(score, 2),
        "dict_size": len(WORDS),
    }
    return score, details
