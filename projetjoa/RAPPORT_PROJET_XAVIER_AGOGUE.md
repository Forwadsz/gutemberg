# Rapport de projet – Catalogue de médias  
**Auteur : Xavier Agogué**

---

## Nom du projet  
**MediaJoa** – Plateforme de catalogue de médias (vidéos & ebooks) avec authentification et API REST.

---

## Sommaire  

1. Contexte du projet  
2. Choix des technologies  
3. Problématique Azure et changement d’architecture  
4. Tableau comparatif des technologies  
5. Refonte de l’authentification et changement de service  
6. Diagramme de séquence  
7. Diagramme de cas d’utilisation (use cases)  
8. Diagramme d’utilisation (déploiement / composants)  
9. Démo  
10. Conclusion  

---

## 1. Contexte du projet  

Le projet s’inscrit dans le cadre du cours d’**architectures logicielles et cloud** (CFA INSTA). L’objectif est de concevoir et réaliser une application web avec :  

- Un **backend** exposant une API REST ;  
- Un **frontend** consommant cette API ;  
- Une **authentification** gérée par un service managé ou une solution cloud ;  
- L’utilisation d’**au moins deux services** (dont un dédié à l’authentification).  

Le domaine retenu est un **catalogue de médias** (type MediaOnDemand) : les utilisateurs authentifiés peuvent consulter une liste de contenus (vidéos, ebooks) avec titre, type et description.  

---

## 2. Choix des technologies  

- **Frontend :** Angular (SPA), hébergé en local sur `localhost:4200`.  
- **Backend :** API REST Django (Django REST Framework), port 8001.  
- **Authentification :** Supabase (Auth) – connexion par email / mot de passe, JWT.  
- **Base de données :** SQLite côté Django pour les médias ; Supabase pour les utilisateurs et la délivrance des tokens.  

Ces choix permettent de répondre aux exigences du sujet tout en simplifiant le déploiement et la gestion des comptes (pas de compte Azure/Microsoft requis pour les utilisateurs finaux).  

---

## 3. Problématique Azure et changement d’architecture  

**Problème rencontré :**  
Une première version du projet utilisait **Microsoft Entra ID (Azure AD)** pour l’authentification et une **API ASP.NET Core** en backend. Plusieurs difficultés sont apparues :  

- **Contraintes de tenant :** les comptes personnels (ex. @gmail.com) n’étaient pas autorisés dans l’annuaire Azure configuré (« Mon organisation uniquement »), ce qui bloquait une partie des tests et des démonstrations.  
- **Complexité de mise en œuvre :** configuration des redirections, des scopes et de la validation des tokens côté .NET et Angular (MSAL) plus lourde pour un projet de cette durée.  
- **Alignement avec l’écosystème du groupe :** besoin de pouvoir faire tester l’application à des utilisateurs sans leur demander un compte Azure.  

**Décision :**  
Il a été décidé de **changer d’architecture** :  

- **Abandon d’Azure AD** pour l’auth utilisateur.  
- **Abandon du backend .NET** pour cette livraison.  
- **Adoption de Supabase** pour l’authentification (email/mot de passe, JWT).  
- **Adoption de Django** pour l’API REST et la persistance des médias.  

Les **classes et composants d’authentification** ont donc été refaits : plus de MSAL ni de `[Authorize]` côté .NET ; à la place, un client Supabase côté Angular et une classe d’authentification JWT Supabase côté Django.  

---

## 4. Tableau comparatif des technologies  

| Critère              | Azure AD + .NET (1re version)     | Supabase + Django (version actuelle) |
|----------------------|------------------------------------|--------------------------------------|
| **Auth**             | Microsoft Entra ID (OAuth2/OIDC)   | Supabase Auth (email/mot de passe, JWT) |
| **Gestion des users**| Comptes Azure / annuaire entreprise| Dashboard Supabase, inscription libre |
| **Backend**          | ASP.NET Core Web API (C#)          | Django REST Framework (Python)       |
| **Base de données**  | En mémoire ou Azure SQL            | SQLite (dev) / possible Postgres Supabase |
| **Frontend**         | Angular + MSAL                     | Angular + client Supabase            |
| **Complexité config**| Élevée (tenant, scopes, redirects) | Plus faible (clé + URL Supabase)     |
| **Utilisateurs finaux** | Comptes Microsoft ou annuaire   | Tout email (inscription Supabase)    |

---

## 5. Refonte de l’authentification et changement de service  

**Côté frontend (Angular) :**  

- Suppression des packages et de la configuration **MSAL** (`@azure/msal-angular`, `@azure/msal-browser`, `auth-config.ts`).  
- Intégration du **client Supabase** (`supabase-config.ts`) avec l’URL du projet et la clé anon.  
- **Nouvelle logique de connexion :** formulaire email + mot de passe, appel à `supabase.auth.signInWithPassword()`, récupération du **session / access_token**.  
- Envoi du **JWT** dans l’en-tête `Authorization: Bearer <token>` pour chaque requête vers l’API Django.  

**Côté backend (Django) :**  

- **Nouvelle classe d’authentification :** `SupabaseJWTAuthentication` (module `media.auth`).  
- Récupération du **Bearer token** dans la requête, vérification de la signature via les **clés JWKS** exposées par Supabase (`/auth/v1/.well-known/jwks.json`).  
- Si le JWT est valide, association d’un utilisateur factice (`SupabaseUser`) à la requête et accès autorisé aux vues protégées.  
- **Configuration Django :** `SUPABASE_URL` (et optionnellement `SUPABASE_JWT_SECRET`) dans un fichier `.env` ; DRF configuré avec `DEFAULT_AUTHENTICATION_CLASSES` et `IsAuthenticated`.  

**Changement de service :**  
Le « service d’authentification » exigé par le sujet est désormais **Supabase** (Auth + délivrance des JWT) à la place de Microsoft Entra ID.  

---

## 6. Diagramme de séquence  

**Connexion utilisateur et accès au catalogue**

```
Utilisateur    Angular (Front)    Supabase Auth    API Django
    |                |                   |                |
    |-- Saisie email/mdp -->             |                |
    |                |-- signInWithPassword() ---------->|
    |                |                   |-- vérif user  |
    |                |<-- session + JWT -----------------|
    |                |                   |                |
    |                |-- GET /api/MediaItems/             |
    |                |   Header: Bearer <JWT> ---------->|
    |                |                   |                |-- vérif JWT (JWKS)
    |                |                   |                |-- requête BDD
    |                |<-- 200 + JSON [médias] -----------|
    |<-- Affichage catalogue -----|                |
```

*À reproduire dans PowerPoint sous forme de diagramme de séquence (lifelines : Utilisateur, Angular, Supabase, Django ; messages comme ci-dessus).*

---

## 7. Diagramme de cas d’utilisation (use cases)  

**Acteur principal :** Utilisateur authentifié.  

**Cas d’utilisation :**  

- **S’authentifier** – L’utilisateur saisit son email et son mot de passe ; le système vérifie les identifiants auprès de Supabase et ouvre une session (JWT).  
- **Consulter le catalogue** – L’utilisateur accède à la liste des médias (titres, types, descriptions) après connexion.  
- **Se déconnecter** – L’utilisateur clique sur « Se déconnecter » ; la session Supabase est fermée et l’accès au catalogue est restreint.  

*À illustrer dans PowerPoint par un diagramme de cas d’utilisation (acteur « Utilisateur », trois bulles : S’authentifier, Consulter le catalogue, Se déconnecter, reliées à l’acteur).*

---

## 8. Diagramme d’utilisation (déploiement / composants)  

**Vue d’ensemble des composants et de leur utilisation :**  

- **Navigateur** : exécute l’application Angular (SPA).  
- **Angular** : affiche l’interface (connexion, catalogue), appelle Supabase Auth et l’API Django avec le JWT.  
- **Supabase (cloud)** : gère l’authentification (email/mot de passe) et délivre les JWT.  
- **API Django** : reçoit les requêtes HTTP avec le Bearer token, valide le JWT via Supabase (JWKS), interroge la base SQLite (médias) et renvoie les réponses JSON.  

*À représenter dans PowerPoint sous forme de schéma (par exemple blocs : Utilisateur → Navigateur → Angular ; Angular → Supabase ; Angular → API Django ; API Django → Base de données).*

---

## 9. Démo  

**Scénario de démonstration proposé :**  

1. Ouvrir l’application (front Angular, ex. `http://localhost:4200`).  
2. **Écran de connexion** : affichage du formulaire email / mot de passe.  
3. Saisir les identifiants d’un utilisateur créé dans Supabase Auth.  
4. Après connexion : affichage du **catalogue** (liste de médias en cartes : Film 1, Ebook 1, etc.).  
5. Montrer le bouton **Se déconnecter** et l’effet de la déconnexion (retour à l’écran de connexion).  

**Prérequis pour la démo :**  
- Backend Django lancé sur le port 8001.  
- Frontend Angular lancé (ex. `ng serve --open`).  
- Au moins un utilisateur de test configuré dans Supabase (Authentication → Users).  

---

## 10. Conclusion  

Le projet **MediaJoa** permet de mettre en œuvre une architecture **frontend (Angular) / backend (Django) / service d’authentification (Supabase)**.  

La première approche avec **Azure AD et .NET** a été abandonnée en raison des contraintes de tenant et de la complexité de configuration. Le passage à **Supabase et Django** a permis de :  

- Simplifier l’authentification pour les utilisateurs finaux (email/mot de passe, sans compte Microsoft).  
- Réutiliser une seule stack (Angular + Supabase + Django) pour le front, l’auth et l’API.  
- Conserver une **sécurité** correcte (JWT vérifiés côté API via les clés JWKS Supabase).  

Les objectifs du cours (API REST, authentification via un service externe, au moins deux « services ») sont atteints avec Supabase (Auth) et l’API Django (plus la base de données).  

**Pistes d’évolution :** déploiement sur un hébergeur (ex. Render, Railway, Vercel), ajout de fonctionnalités (recherche, filtres, détail d’un média, gestion des rôles), ou passage à une base PostgreSQL (ex. Supabase) pour la production.  

---

*Document rédigé pour le projet MediaJoa – Xavier Agogué.*
