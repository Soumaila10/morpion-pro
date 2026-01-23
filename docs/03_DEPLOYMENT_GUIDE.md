# Guide de Déploiement - Morpion Pro

Ce guide explique comment mettre en ligne le jeu (Backend et Frontend).

## 1. Backend (API) sur Render

Héberge le "cerveau" du jeu et la connexion à la base de données.

1.  Créer un compte sur [dashboard.render.com](https://dashboard.render.com/).
2.  Nouveau **Web Service** -> Connecter le dépôt GitHub.
3.  **Configuration** :
    *   **Name** : `morpion-api`
    *   **Root Directory** : (LAISSER VIDE)
    *   **Environment** : `Python 3`
    *   **Branch** : `master`
    *   **Build Command** : `pip install -r requirements.txt`
    *   **Start Command** (⚠️ Très important) :
        ```bash
        /opt/render/project/src/.venv/bin/uvicorn backend.api.main:app --host 0.0.0.0 --port $PORT
        ```
4.  **Variables d'environnement** (Onglet "Environment") :
    *   Ajouter `MONGO_URI` : Coller la valeur de votre fichier `.env` local (lien MongoDB Atlas).

Une fois déployé, copiez l'URL (ex: `https://morpion-api.onrender.com`).

---

## 2. Frontend (Interface) sur Streamlit Cloud

Héberge l'interface visuelle.

1.  Aller sur [share.streamlit.io](https://share.streamlit.io/).
2.  **New App** -> Sélectionner le dépôt GitHub.
3.  **Configuration** :
    *   **Main file path** : `frontend/pages/home.py`
4.  **Advanced Settings** (Variables / Secrets) :
    *   Ajouter une variable pour connecter le Frontend au Backend :
        ```toml
        API_URL = "https://morpion-api.onrender.com"
        ```
        *(Remplacer par l'URL de VOTRE backend Render, sans slash à la fin)*.
5.  Cliquez sur **Deploy**.

## 🚀 Résultat

Le jeu est maintenant accessible partout via l'URL fournie par Streamlit !
