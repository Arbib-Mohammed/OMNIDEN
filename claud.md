# 📖 Guide de l'Architecture Omniden (claud.md)

Ce document a pour but de vous aider (toi et tes camarades) à comprendre rapidement la structure du projet Omniden et comment les différentes pièces s'assemblent. C'est l'endroit parfait pour commencer de développer ou intégrer l'interface utilisateur.

## 🏗️ Structure Globale
Le projet **Omniden** est séparé en deux dossiers principaux :
1. **`backend/`** : L'API et la logique de recherche (Python + FastAPI).
2. **`frontend/`** : L'interface utilisateur Web (Next.js + React + TailwindCSS).

---

## 🐍 Backend (Python / FastAPI)

L'architecture du backend suit des principes modulaires et propres, facilitant le changement des différentes APIs (comme changer Gemini par OpenAI si besoin).

### Le Cœur : Le Pipeline de Recherche
Toute la magie de la recherche s'opère dans `backend/src/controllers/search_orchestrator.py`. Le processus (`run_pipeline`) se divise en 3 étapes :

1. **Recherche (Exa Provider)** : On cherche les URLs liées à la requête de l'utilisateur (via l'API Exa).
2. **Scraping (Firecrawl Provider)** : On parcourt en parallèle ces URLs pour en extraire le contenu en Markdown structuré. 
3. **Extraction (Gemini Provider)** : On envoie tout le texte récolté à l'Intelligence Artificielle (Gemini) à travers un Prompt spécifique pour qu'il extraie les fiches "Produits" (Titre, prix, monnaie, source).

### Répertoires clés du Backend :
- **`src/main.py`** : Le point d'entrée de l'application FastAPI.
- **`src/controllers/`** : Gère la logique business (comme le `search_orchestrator.py`).
- **`src/providers/`** : Contient les implémentations des services externes.
  - `search/` -> Exa
  - `scraper/` -> Firecrawl
  - `llm/` -> Gemini
  - `factory.py` -> Patron de conception pour instancier les services de manière centralisée.
- **`src/models/`** : Définition des structures de données.
  - `schemas/product.py` -> Modèle du produit renvoyé par Gemini via Pydantic (utilisé pour un formatage strict des réponses).
- **`src/helpers/`** : Fichiers utiles (Configuration centralisée, Prompts pour les LLMs).

---

## ⚛️ Frontend (Next.js / React)

L'UI utilise le framework Next.js et Tailwind CSS pour les styles. C'est ici que vous pourrez créer le design basique pour tester l'application pour de vrai.

### Répertoires clés du Frontend :
- **`src/app/page.tsx`** : La page d'accueil principale de l'application Web.
- **`src/components/`** : Les futurs composants de l'interface (la barre de recherche, la carte pour un produit, etc.).
- **`src/services/`** : C'est là que vous devrez ajouter les fonctions pour appeler l'API FastAPI (Ex: `fetchProducts(query)`).
- **`tailwind.config.js`** : Configuration du design et des couleurs standard pour le CSS global.

---

## 🚀 Prochaine étape : Tester le Pipeline depuis le Frontend (Design basique)

Pour réaliser l'UI basique que tu veux tester :
1. Crée un champ texte (input) et un bouton "Chercher" dans le fichier `frontend/src/app/page.tsx`.
2. Relie ce bouton à un appel réseau (`fetch`) qui va taper sur ton serveur FastAPI (par exemple, sur une route définie dans `routes/search.py`).
3. Récupère la liste des produits (`Product[]`) et affiche-les avec une petite grille `<div className="grid...">`.

## Commandes pour le lancement (Rappel) :
* **Backend** : `uvicorn src.main:app --reload`
* **Frontend** : `npm run dev` (depuis le dossier `frontend`)
