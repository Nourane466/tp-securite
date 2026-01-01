# 🔐 Système de Cryptanalyse Automatique

**Projet:** P1-C1 - Breaking the Code  
**Cours:** Sécurité Informatique - 3LI ESSTHS  
**Année:** 2025/2026

---

## 📋 Description

Système intelligent de cryptanalyse automatique capable de déchiffrer des messages sans connaissance préalable de la clé. Le programme détecte automatiquement le type de chiffrement (César ou Vigenère) et propose les meilleures solutions.

---

## 📦 Structure du Projet

```
projet_cryptanalyse/
│
├── crypto.py              # Fonctions de chiffrement/déchiffrement
├── scoring.py             # Système de scoring linguistique
├── main.py                # Programme principal
├── build_words_fr.py      # Construction du dictionnaire (optionnel)
├── words_fr.txt           # Dictionnaire français (optionnel)
└── README.md              # Cette documentation
```

---

## 🚀 Installation et Utilisation

### Prérequis
- Python 3.6+
- Aucune dépendance externe nécessaire!

### Utilisation Rapide

```bash
# Lancer le programme
python main.py
```

Le programme fonctionne en deux modes:

**Mode 1: Test automatique (par défaut)**
- Lance une démonstration avec un message Vigenère pré-défini
- Affiche tous les candidats César et Vigenère
- Choisit automatiquement la meilleure solution

**Mode 2: Analyse manuelle**
- Dans `main.py`, décommente la ligne:
```python
ciphertext = normalize(input("Colle le texte chiffré : "))
```
- Lance le programme et colle ton message chiffré

---

## 🔬 Fonctionnalités

### 1. Détection Automatique
Le système calcule l'**Indice de Coïncidence** pour déterminer le type:
- IC > 0.06 → **César** (mono-alphabétique)
- IC < 0.06 → **Vigenère** (poly-alphabétique)

### 2. Attaque César
- Test exhaustif des 26 décalages possibles
- Scoring basé sur:
  - N-grammes français courants
  - Mots du dictionnaire
  - Fréquence des lettres rares

### 3. Attaque Vigenère
- **Analyse Kasiski** pour trouver la longueur de clé
- **Chi² par colonne** pour reconstituer la clé
- **Raffinement local** pour améliorer la clé
- **Réduction** de clés répétées (CLECLE → CLE)

### 4. Scoring Composite
Chaque candidat reçoit un score basé sur:
```
Score = (2 × n-grammes) + (120 × dict_ratio) + (0.2 × dict_hits) 
        - (1.5 × rare_penalty) - (0.5 × junk_penalty)
```

### 5. Confiance
- **ÉLEVÉE**: score ≥ 120, dict_ratio ≥ 60%
- **MOYENNE**: score ≥ 70, dict_ratio ≥ 35%
- **FAIBLE**: score < 70 ou dict_ratio < 35%

---

## 📚 Modules

### crypto.py
Fonctions de base pour le chiffrement:
- `normalize(text)` - Normalise le texte (majuscules, sans accents)
- `caesar_encrypt(text, shift)` - Chiffre avec César
- `caesar_decrypt(text, shift)` - Déchiffre avec César
- `vigenere_encrypt(text, key)` - Chiffre avec Vigenère
- `vigenere_decrypt(text, key)` - Déchiffre avec Vigenère

### scoring.py
Évaluation linguistique:
- `score_text(text)` - Calcule le score composite
- `load_words(path)` - Charge le dictionnaire français
- Variables:
  - `COMMON_NGRAMS` - N-grammes français courants
  - `FALLBACK_WORDS` - Dictionnaire minimal intégré

### main.py
Programme principal:
- `break_caesar(ciphertext)` - Attaque César
- `break_vigenere(ciphertext)` - Attaque Vigenère
- `final_decision(best_caesar, best_vig)` - Choix automatique
- `confidence_label(details)` - Calcul de confiance

---

## 🧪 Exemples de Sortie

### Exemple César (shift=3)

```
=== TOP 5 CÉSAR ===

#1  shift=3  score=145.20
Aperçu: LE PROJET EST UN TEST DE CRYPTANALYSE...

=== DECISION FINALE (AUTO) ===
Confiance: ÉLEVÉE
Solution retenue: CAESAR | shift=3 | score=145.20
```

### Exemple Vigenère (key=CLE)

```
=== TOP VIGENERE ===

#1  key=CLE  score=178.40
Aperçu: CE PROJET EST UN TEST DE CRYPTANALYSE AUTOMATIQUE...

=== DECISION FINALE (AUTO) ===
Confiance: ÉLEVÉE
Solution retenue: VIGENERE | key=CLE | score=178.40
```

---

## 🎬 Guide pour la Vidéo (3-6 minutes)

### Structure recommandée:

**1. Introduction (30s)**
- Présentation du projet
- Objectif: cryptanalyse automatique

**2. Architecture du code (1min)**
- Montrer les 3 modules: crypto, scoring, main
- Expliquer le rôle de chaque fichier

**3. Démonstration César (1min)**
- Lancer le programme avec un message César
- Montrer les 5 meilleurs candidats
- Expliquer le scoring

**4. Démonstration Vigenère (1.5min)**
- Message Vigenère plus complexe
- Expliquer l'analyse par colonnes
- Montrer le raffinement de clé

**5. Code en détail (1.5min)**
- Fonction `break_caesar()` - force brute
- Fonction `break_vigenere()` - analyse Kasiski + Chi²
- Fonction `score_text()` - évaluation linguistique
- Fonction `final_decision()` - choix automatique

**6. Conclusion (30s)**
- Résumé des techniques utilisées
- Importance de la cryptographie moderne

---

## 🔧 Options Avancées

### Dictionnaire Personnalisé

Si tu veux utiliser un dictionnaire plus complet:

1. Télécharge un dictionnaire Hunspell (ex: `fr_FR.dic`)
2. Construis `words_fr.txt`:
```bash
python build_words_fr.py fr_FR.dic words_fr.txt
```

Le programme utilisera automatiquement ce dictionnaire s'il existe.

### Ajuster les Paramètres

Dans `main.py`, tu peux modifier:
```python
# Nombre de candidats à afficher
top = break_caesar(ciphertext, top_n=5)

# Longueurs de clé Vigenère à tester
top_vig = break_vigenere(ciphertext, min_len=2, max_len=12)

# Nombre de passes de raffinement
key = refine_vigenere_key(ciphertext, key, passes=2)
```

---

## 📊 Méthodologie Technique

### 1. Indice de Coïncidence (IC)
```
IC = Σ(fi × (fi - 1)) / (n × (n - 1))
```
- Français: IC ≈ 0.074
- Aléatoire: IC ≈ 0.038

### 2. Test Chi²
```
χ² = Σ((Observé - Attendu)² / Attendu)
```
Compare les fréquences aux fréquences du français.

### 3. Analyse Kasiski
- Cherche des répétitions dans le texte chiffré
- Calcule les distances entre répétitions
- Trouve les diviseurs communs = longueurs de clé probables

### 4. Raffinement Local
Pour chaque position de la clé:
- Teste les 26 lettres possibles
- Garde celle qui améliore le score global
- Répète jusqu'à convergence

---

## 💡 Points Clés pour l'Explication

**Pourquoi ça marche?**
1. Les langues naturelles ont des **patterns statistiques**
2. Le chiffrement simple **préserve ces patterns**
3. On peut **mesurer** ces patterns avec des scores
4. La **vraie solution** aura le meilleur score

**Limites:**
- Nécessite un texte d'au moins 50-100 caractères
- Ne fonctionne qu'avec César et Vigenère
- Les chiffrements modernes (AES, RSA) sont immunisés

**Forces:**
- Automatique (pas d'intervention manuelle)
- Intelligent (choisit la bonne méthode)
- Robuste (plusieurs métriques de scoring)
- Expliqué (justification de chaque décision)

---

## 📝 Concepts Utilisés

- ✅ Analyse de fréquences
- ✅ Indice de Coïncidence
- ✅ Test du Chi-carré
- ✅ Méthode de Kasiski
- ✅ Scoring composite
- ✅ Recherche locale
- ✅ Réduction de clé

---

## 🎓 Critères du Projet Satisfaits

✅ **Tester plusieurs hypothèses** - 26 shifts César + multiples longueurs Vigenère  
✅ **Évaluer la qualité linguistique** - Système de scoring composite  
✅ **Sélectionner automatiquement** - Fonction `final_decision()`  
✅ **Automatisation complète** - Un seul appel, tout est calculé  
✅ **Logique de décision** - Comparaison César vs Vigenère  
✅ **Code structuré** - Modules séparés, commentaires clairs
---

## 👨‍💻 Auteur

**NOURANEABDELLAH**  
LI3TD3TP6 - ESSTHS

---