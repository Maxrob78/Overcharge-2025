# ⚡ Overcharge

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.0+-green.svg)
![Platform](https://img.shields.io/badge/Platform-PC-orange.svg)

**Overcharge** est un jeu de combat d'arène en 1v1 local, frénétique et tactique. Choisissez votre héros parmi 8 classes aux statistiques uniques, maîtrisez vos capacités spéciales et utilisez l'environnement à votre avantage pour terrasser votre adversaire.

---

## 🎮 Aperçu du Jeu

Le jeu se joue en plein écran avec une immersion totale :
* **Système de Tir Avancé** : Tirs classiques, tirs différés et tirs "Burst" dévastateurs en maintenant la touche de tir pendant 3 secondes.
* **Capacités de Classe** : Chaque skin possède ses propres avantages (Vitesse/Vie) et une capacité active unique.
* **Arsenal de Bonus** : Ramassez des power-ups sur le terrain (Lasers, Épées, Boucliers, Swaps de position).
* **Effets Visuels Premium** : Particules dynamiques, ondes de choc, halos néons et fonds animés avec écran de chargement progressif.

---

## 🛡️ Les Classes (Héros)

| Héros | Stats | Capacité Spéciale |
| :--- | :--- | :--- |
| **Classique** | Équilibré | Aucune (Standard) |
| **Creeper Vert** | +PV / -Vit | **Bouclier** (Protection temporaire) |
| **Futuriste Bleu**| -PV / +Vit | **Téléportation** courte portée |
| **Creeper Rose** | +PV / -Vit | **Soin** (Restaure 2 cœurs) |
| **Futuriste Rouge**| -PV / +Vit | **Double Tir** (Cadence doublée) |
| **Ninja Noir** | -PV / ++Vit | **Invisibilité** temporaire |
| **Soldat** | ++PV / --Vit | **Onde de choc** (Dégâts + Projection) |

---

## 🕹️ Commandes

### Joueur 1 (Bleu)
* **Déplacement** : `Z` `Q` `S` `D`
* **Tir / Charge** : `E` (Maintenir pour Burst)
* **Capacité Spéciale** : `A`
* **Activer Bouclier (Bonus)** : `R`

### Joueur 2 (Rouge)
* **Déplacement** : `Flèches Directionnelles`
* **Tir / Charge** : `CTRL Droit` (Maintenir pour Burst)
* **Capacité Spéciale** : `L`
* **Activer Bouclier (Bonus)** : `P`

---

## 🛠️ Installation

1.  **Prérequis** : Assurez-vous d'avoir Python installé.
2.  **Installation de Pygame** :
    ```bash
    pip install pygame
    ```
3.  **Lancement** :
    ```bash
    python main.py
    ```

> **Note** : Le jeu nécessite les dossiers `assets`, `sounds`, `images_bg` et `images_bg2` pour fonctionner correctement (non inclus dans ce script brut).

---

## ✨ Fonctionnalités Techniques
* **Moteur de particules** : Gestion des explosions, traînées de balles et débris.
* **Playlist Aléatoire** : Système de musique dynamique piochant dans une liste de pistes.
* **Système de Collision** : Gestion précise des masques pour les joueurs, les balles et les murs destructibles (laser).
* **UI Dynamique** : Barres de cooldown animées, inventaire de bonus et cœurs stylisés.

---
*Développé avec passion pour le gaming rétro et moderne.*
