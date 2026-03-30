# PROJET — POC GESTION DE STOCK AVEC MARGE (FIFO)

## OBJECTIF

Construire un Proof of Concept web permettant :

- d'ajouter des produits (lots avec prix d'achat)
- de vendre des produits
- de calculer automatiquement la marge
- d'afficher une explication claire du calcul

Le système doit être simple, lisible et démontrable à un client.

---

## CONTRAINTES TECHNIQUES

- Backend : Python avec FastAPI
- Frontend : HTML + Bootstrap (aucun framework JS complexe)
- Aucune base de données
- Stockage en mémoire uniquement (liste Python)
- Application dockerisable
- Code lisible et structuré

---

## LOGIQUE MÉTIER

Le système doit gérer les produits par LOTS.

Chaque lot contient :
- nom produit
- prix d'achat unitaire
- quantité restante

Lors d'une vente :

- appliquer FIFO (First In First Out)
- consommer les lots dans l'ordre d'entrée
- calculer :
  - coût total
  - revenu total
  - marge

---

## EXEMPLE DE RÉFÉRENCE

- Lot 1 : 10 unités à 6000
- Lot 2 : 8 unités à 8000

Vente : 12 unités à 10000

Résultat attendu :
- coût = (10×6000) + (2×8000)
- revenu = 12×10000
- marge = revenu - coût

---

## INTERFACE UTILISATEUR

Une seule page avec :

1. Formulaire "Ajouter un lot"
   - produit
   - prix d'achat
   - quantité

2. Formulaire "Vendre"
   - produit
   - quantité
   - prix de vente

3. Affichage :
   - liste des lots
   - résultat de la vente
   - explication du calcul

---

## COMPORTEMENT ATTENDU

- Pas de rechargement complexe
- UX simple et rapide
- Pas d'authentification
- Pas de multi-utilisateur

---

## STRUCTURE DU PROJET

- app.py (FastAPI)
- templates/index.html
- logique métier séparée (fonction FIFO)
- code clair, sans complexité inutile

---

## LIVRABLE ATTENDU

- code complet fonctionnel
- prêt à lancer avec uvicorn
- compatible docker (optionnel)