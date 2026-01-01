# main.py
from crypto import normalize, caesar_decrypt, vigenere_decrypt, vigenere_encrypt, ALPHABET
from scoring import score_text

# Fréquences approximatives FR (Chi²)
FREQ_FR = {
    "A": 0.0811, "B": 0.0090, "C": 0.0334, "D": 0.0367, "E": 0.1712, "F": 0.0107,
    "G": 0.0087, "H": 0.0074, "I": 0.0759, "J": 0.0061, "K": 0.0005, "L": 0.0546,
    "M": 0.0297, "N": 0.0709, "O": 0.0582, "P": 0.0252, "Q": 0.0136, "R": 0.0669,
    "S": 0.0795, "T": 0.0724, "U": 0.0631, "V": 0.0184, "W": 0.0003, "X": 0.0043,
    "Y": 0.0013, "Z": 0.0033,
}


def chi2_score(text: str) -> float:
    n = sum(1 for ch in text if "A" <= ch <= "Z")
    if n == 0:
        return float("inf")

    counts = {ch: 0 for ch in ALPHABET}
    for ch in text:
        if "A" <= ch <= "Z":
            counts[ch] += 1

    chi2 = 0.0
    for ch in ALPHABET:
        expected = FREQ_FR[ch] * n
        observed = counts[ch]
        if expected > 0:
            chi2 += (observed - expected) ** 2 / expected
    return chi2


def break_caesar(ciphertext: str, top_n: int = 5):
    candidates = []
    for shift in range(26):
        plain = caesar_decrypt(ciphertext, shift)
        sc, det = score_text(plain)
        candidates.append((sc, shift, plain, det))

    candidates.sort(key=lambda x: x[0], reverse=True)
    return candidates[:top_n]


def best_caesar_shift_for_column(col: str):
    # Pour Vigenère, on choisit le meilleur shift via Chi² sur la colonne
    best = None
    for shift in range(26):
        plain = caesar_decrypt(col, shift)
        chi2 = chi2_score(plain)
        if best is None or chi2 < best[0]:
            best = (chi2, shift, plain)
    return best  # (chi2, shift, plain)


def reduce_key(key: str) -> str:
    # ex: CLECLE -> CLE
    for p in range(1, len(key) + 1):
        if len(key) % p == 0 and key == key[:p] * (len(key) // p):
            return key[:p]
    return key


def refine_vigenere_key(ciphertext: str, key: str, passes: int = 2) -> str:
    # Local search: pour chaque position de clé, on teste les 26 lettres et garde la meilleure (score global)
    key = list(key)
    best_plain = vigenere_decrypt(ciphertext, "".join(key))
    best_score, _ = score_text(best_plain)

    for _ in range(passes):
        improved = False
        for i in range(len(key)):
            cur_best_score = best_score
            cur_best_letter = key[i]

            for cand in ALPHABET:
                if cand == key[i]:
                    continue
                trial_key = key[:]
                trial_key[i] = cand
                trial_plain = vigenere_decrypt(ciphertext, "".join(trial_key))
                trial_score, _ = score_text(trial_plain)

                if trial_score > cur_best_score:
                    cur_best_score = trial_score
                    cur_best_letter = cand
                    best_plain = trial_plain

            if cur_best_letter != key[i]:
                key[i] = cur_best_letter
                best_score = cur_best_score
                improved = True

        if not improved:
            break

    return "".join(key)


def break_vigenere(ciphertext: str, min_len=2, max_len=12, top_n=5):
    candidates = []
    letters_only = [ch for ch in ciphertext if ch in ALPHABET]
    if len(letters_only) < 40:
        return []

    for L in range(min_len, max_len + 1):
        cols = [""] * L
        for i, ch in enumerate(letters_only):
            cols[i % L] += ch

        key_shifts = []
        for c in cols:
            _, shift, _ = best_caesar_shift_for_column(c)
            key_shifts.append(shift)

        key = "".join(ALPHABET[s] for s in key_shifts)

        # Raffinage + réduction
        key = refine_vigenere_key(ciphertext, key, passes=2)
        key = reduce_key(key)

        plain = vigenere_decrypt(ciphertext, key)
        sc, det = score_text(plain)
        det = {**det, "tested_len": L, "key_len": len(key), "key": key, "method": "VIGENERE"}
        candidates.append((sc, key, plain, det))

    # Trier + dédoublonner
    candidates.sort(key=lambda x: x[0], reverse=True)

    seen = set()
    unique = []
    for sc, key, plain, det in candidates:
        sig = (key, plain)
        if sig in seen:
            continue
        seen.add(sig)
        unique.append((sc, key, plain, det))
        if len(unique) >= top_n:
            break

    return unique


def wrap_text(s: str, width: int = 80) -> str:
    words = s.split()
    lines, line = [], []
    cur = 0
    for w in words:
        if cur + len(w) + (1 if line else 0) > width:
            lines.append(" ".join(line))
            line = [w]
            cur = len(w)
        else:
            line.append(w)
            cur += len(w) + (1 if len(line) > 1 else 0)
    if line:
        lines.append(" ".join(line))
    return "\n".join(lines)


def explain_candidate(method: str, det: dict) -> str:
    parts = []
    if method == "CAESAR":
        parts.append("Type probable: César (26 décalages testés).")
    elif method == "VIGENERE":
        parts.append(
            f"Type probable: Vigenère (longueurs testées; retenue key_len={det.get('key_len')} "
            f"(testée={det.get('tested_len')})."
        )

    parts.append(
        f"Score={det.get('score')} | dict_ratio={det.get('dict_ratio')} (hits={det.get('dict_hits')}) | "
        f"ngram_hits={det.get('ngram_hits')} | pénalités rare={det.get('rare_penalty')}, junk={det.get('junk_penalty')}."
    )
    return " ".join(parts)


def final_decision(best_caesar, best_vig):
    if best_vig is None and best_caesar is None:
        return None
    if best_vig is None:
        sc, shift, plain, det = best_caesar
        return {"method": "CAESAR", "key_info": f"shift={shift}", "score": sc, "plain": plain, "details": det}
    if best_caesar is None:
        sc, key, plain, det = best_vig
        return {"method": "VIGENERE", "key_info": f"key={key}", "score": sc, "plain": plain, "details": det}

    if best_vig[0] >= best_caesar[0]:
        sc, key, plain, det = best_vig
        return {"method": "VIGENERE", "key_info": f"key={key}", "score": sc, "plain": plain, "details": det}
    else:
        sc, shift, plain, det = best_caesar
        return {"method": "CAESAR", "key_info": f"shift={shift}", "score": sc, "plain": plain, "details": det}


def confidence_label(det: dict) -> str:
    score = float(det.get("score", 0))
    dict_ratio = float(det.get("dict_ratio", 0))
    if score >= 120 and dict_ratio >= 0.60:
        return "ÉLEVÉE"
    if score >= 70 and dict_ratio >= 0.35:
        return "MOYENNE"
    return "FAIBLE"


if __name__ == "__main__":
    # ===== MODE TEST AUTO (dé-commente si tu veux générer un Vigenère) =====
    plaintext = normalize("CE PROJET EST UN TEST DE CRYPTANALYSE AUTOMATIQUE IL DOIT PRODUIRE UN TEXTE CLAIR TRES LISIBLE")
    test_key = "CLE"
    ciphertext = vigenere_encrypt(plaintext, test_key)
    print("CIPHERTEXT (TEST VIGENERE):", ciphertext)

    # ===== MODE MANUEL (dé-commente pour coller un vrai ciphertext) =====
    # ciphertext = normalize(input("Colle le texte chiffré (une ligne) : "))

    print("\n=== TOP 5 CÉSAR ===")
    top = break_caesar(ciphertext, top_n=5)
    for rank, (sc, shift, plain, det) in enumerate(top, start=1):
        print(f"\n#{rank}  shift={shift}  score={sc:.2f}  details={det}")
        print(plain[:250])

    print("\n=== TOP VIGENERE ===")
    top_vig = break_vigenere(ciphertext, 2, 12, top_n=5)
    if not top_vig:
        print("Note: Vigenère non testé (texte trop court / pas assez de lettres).")
    else:
        for rank, (sc, key, plain, det) in enumerate(top_vig, start=1):
            print(f"\n#{rank}  key={key}  score={sc:.2f}  details={det}")
            print(plain[:250])

    # ===== DECISION FINALE =====
    best_caesar = top[0] if top else None
    best_vig = top_vig[0] if top_vig else None
    decision = final_decision(best_caesar, best_vig)

    print("\n==============================")
    print("=== DECISION FINALE (AUTO) ===")
    print("==============================")

    if decision is None:
        print("Aucune solution exploitable.")
    else:
        d = decision["details"]
        conf = confidence_label(d)

        print(f"Confiance: {conf}")
        print(f"Solution retenue: {decision['method']} | {decision['key_info']} | score={decision['score']:.2f}")
        print("Justification:", explain_candidate(decision["method"], d))
        print("\n--- TEXTE CLAIR (meilleur candidat) ---")
        print(wrap_text(decision["plain"], width=80))
