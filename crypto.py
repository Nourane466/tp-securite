# crypto.py
import string
import unicodedata

ALPHABET = string.ascii_uppercase
A_ORD = ord("A")


def _deaccent(s: str) -> str:
    """Enleve les accents (É -> E, ç -> c, etc.)"""
    return "".join(
        c for c in unicodedata.normalize("NFD", s)
        if unicodedata.category(c) != "Mn"
    )


def normalize(text: str) -> str:
    """
    Normalise le texte:
    - met en majuscules
    - enleve accents
    - conserve A-Z et espaces
    - remplace le reste par espace
    """
    text = _deaccent(text).upper()
    out = []
    for ch in text:
        if "A" <= ch <= "Z":
            out.append(ch)
        else:
            out.append(" ")
    # compresser espaces
    return " ".join("".join(out).split())


def caesar_encrypt(plaintext: str, shift: int) -> str:
    """Chiffre avec Caesar"""
    res = []
    for ch in plaintext:
        if "A" <= ch <= "Z":
            idx = ord(ch) - A_ORD
            res.append(chr(A_ORD + ((idx + shift) % 26)))
        else:
            res.append(ch)
    return "".join(res)


def caesar_decrypt(ciphertext: str, shift: int) -> str:
    """Dechiffre avec Caesar"""
    res = []
    for ch in ciphertext:
        if "A" <= ch <= "Z":
            idx = ord(ch) - A_ORD
            res.append(chr(A_ORD + ((idx - shift) % 26)))
        else:
            res.append(ch)
    return "".join(res)


def vigenere_encrypt(plaintext: str, key: str) -> str:
    """Chiffre avec Vigenere"""
    key = "".join(c for c in key.upper() if "A" <= c <= "Z")
    if not key:
        return plaintext

    res = []
    j = 0
    for ch in plaintext:
        if "A" <= ch <= "Z":
            shift = ord(key[j % len(key)]) - A_ORD
            idx = ord(ch) - A_ORD
            res.append(chr(A_ORD + ((idx + shift) % 26)))
            j += 1
        else:
            res.append(ch)
    return "".join(res)


def vigenere_decrypt(ciphertext: str, key: str) -> str:
    """Dechiffre avec Vigenere"""
    key = "".join(c for c in key.upper() if "A" <= c <= "Z")
    if not key:
        return ciphertext

    res = []
    j = 0
    for ch in ciphertext:
        if "A" <= ch <= "Z":
            shift = ord(key[j % len(key)]) - A_ORD
            idx = ord(ch) - A_ORD
            res.append(chr(A_ORD + ((idx - shift) % 26)))
            j += 1
        else:
            res.append(ch)
    return "".join(res)