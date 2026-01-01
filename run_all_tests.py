# run_all_tests.py
from pathlib import Path
import main  # on réutilise tes fonctions de main.py


TESTS = [
    ("cesar_court", Path("test/cesar_court/ciphertext.txt")),
    ("cesar_long", Path("test/cesar_long/ciphertext.txt")),
    ("vigenere_court", Path("test/vigenere_court/ciphertext.txt")),
    ("vigenere_long", Path("test/vigenere_long/ciphertext.txt")),
]


def format_top_caesar(top):
    out = []
    out.append("=== TOP 5 CÉSAR ===")
    for rank, (sc, shift, plain, det) in enumerate(top, start=1):
        out.append(f"\n#{rank}  shift={shift}  score={sc:.2f}  details={det}")
        out.append(plain[:250])
    return "\n".join(out)


def format_top_vigenere(top_vig):
    out = []
    out.append("=== TOP VIGENERE ===")
    if not top_vig:
        out.append("Note: Vigenère non testé (texte trop court / pas assez de lettres).")
        return "\n".join(out)

    for rank, (sc, key, plain, det) in enumerate(top_vig, start=1):
        out.append(f"\n#{rank}  key={key}  score={sc:.2f}  details={det}")
        out.append(plain[:250])
    return "\n".join(out)


def format_decision(top, top_vig):
    best_caesar = top[0] if top else None
    best_vig = top_vig[0] if top_vig else None
    decision = main.final_decision(best_caesar, best_vig)

    out = []
    out.append("==============================")
    out.append("=== DECISION FINALE (AUTO) ===")
    out.append("==============================")

    if decision is None:
        out.append("Aucune solution exploitable.")
        return "\n".join(out)

    d = decision["details"]
    conf = main.confidence_label(d)
    out.append(f"Confiance: {conf}")
    out.append(f"Solution retenue: {decision['method']} | {decision['key_info']} | score={decision['score']:.2f}")
    out.append("Justification: " + main.explain_candidate(decision["method"], d))
    out.append("\n--- TEXTE CLAIR (meilleur candidat) ---")
    out.append(main.wrap_text(decision["plain"], width=80))
    return "\n".join(out)


def run_one(name: str, ct_path: Path):
    if not ct_path.exists():
        return f"[ERREUR] Fichier introuvable: {ct_path}"

    raw = ct_path.read_text(encoding="utf-8", errors="ignore")
    ciphertext = main.normalize(raw)

    top = main.break_caesar(ciphertext, top_n=5)
    top_vig = main.break_vigenere(ciphertext, 2, 12, top_n=5)

    out = []
    out.append(f"=== TEST: {name} ===")
    out.append("")
    out.append("CIPHERTEXT (extrait):")
    out.append(ciphertext[:300] + ("..." if len(ciphertext) > 300 else ""))
    out.append("")
    out.append(format_top_caesar(top))
    out.append("")
    out.append(format_top_vigenere(top_vig))
    out.append("")
    out.append(format_decision(top, top_vig))
    out.append("")

    return "\n".join(out)


def main_run():
    base = Path(".")
    for name, ct_path in TESTS:
        report = run_one(name, ct_path)
        out_path = base / f"test/{name}/run_output.txt"
        # ensure output directory exists
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report, encoding="utf-8")
        print(f"OK: {out_path}")


if __name__ == "__main__":
    main_run()
