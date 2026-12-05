# Luna

Agent conversationnel sur Telegram avec **mémoire sémantique** (pgvector), personnalités multiples, **boucle d'amélioration des prompts** à partir des conversations, abonnement Stripe et interface web de pilotage.

Architecture en microservices FastAPI, orchestrée avec Docker Compose.

## Architecture

```mermaid
flowchart LR
    TG[Telegram] --> BOT[bot-service<br/>Node.js / Telegraf]
    BOT --> CHAT[chat-service :8001<br/>LangChain + LLM]
    CHAT --> MEM[memory-service :8002<br/>extraction + recherche vectorielle]
    CHAT --> PERS[personality-service :8003<br/>états des companions]
    BOT --> PAY[payment-service :8004<br/>Stripe]
    WEB[web :3000<br/>React + Vite] --> CHAT
    WEB --> MEM
    WEB --> TRAIN[training-service :8005<br/>analyse et prompts versionnés]
    MEM --> DB[(PostgreSQL + pgvector)]
    PERS --> DB
    PAY --> DB
    TRAIN --> DB
    CHAT --> DB
```

| Service | Rôle |
|---|---|
| `bot-service` | Interface Telegram : choix du companion, messages, passage premium |
| `chat-service` | Construit le contexte (mémoires, état du companion, 10 derniers messages) et appelle le LLM |
| `memory-service` | Décide quoi retenir, déduplique, stocke les embeddings et retrouve les souvenirs pertinents |
| `personality-service` | Humeur, niveau d'attachement et notes de relation par utilisateur et par companion |
| `training-service` | Analyse les conversations et propose des versions améliorées des prompts système |
| `payment-service` | Checkout Stripe, webhooks signés, statut premium |
| `web` | Interface de pilotage : chat, mémoires, statistiques, entraînement des prompts |

## Mémoire sémantique

1. **Extraction** : chaque message passe par un LLM qui décide s'il contient une information à retenir, la classe (préférence, émotion, fait, objectif, relation) et lui donne une importance de 1 à 3.
2. **Déduplication** : un souvenir n'est pas enregistré si un souvenir existant lui ressemble à plus de 92 % (similarité cosinus).
3. **Stockage** : embeddings `text-embedding-3-small` (1536 dimensions) dans PostgreSQL avec pgvector, index `ivfflat`.
4. **Rappel** : les souvenirs sont classés par `similarité × importance`, et seuls ceux au-dessus de 0,65 de similarité entrent dans le contexte.

Le contexte reste court : seuls les souvenirs utiles à la question en cours sont injectés, pas tout l'historique.

## Amélioration des prompts

Le `training-service` échantillonne les conversations récentes d'un companion (5 minimum), demande au LLM une analyse (points forts, axes d'amélioration) et un nouveau prompt système. La proposition est **enregistrée comme nouvelle version, inactive**. Elle ne s'applique qu'après validation depuis l'interface web, et on peut revenir au prompt d'origine à tout moment.

## Stack

- **Services** : Python, FastAPI, LangChain, OpenAI (`gpt-4o-mini`, `text-embedding-3-small`)
- **Bot** : Node.js, Telegraf
- **Données** : PostgreSQL 16 + pgvector
- **Paiement** : Stripe Checkout, webhooks vérifiés par signature
- **Web** : React 18, TypeScript, Vite, Tailwind
- **Infra** : Docker Compose

## Lancer en local

```bash
cp .env.example .env    # renseigner OPENAI_API_KEY, TELEGRAM_TOKEN, ENCRYPTION_KEY, clés Stripe de test
docker compose up --build
```

- Interface web : http://localhost:3000
- Documentation de chaque service : `http://localhost:800X/docs`

Générer une clé de chiffrement : `openssl rand -hex 32`. N'utilisez pas la valeur d'exemple de `.env.example`.

## Limites connues

Ce projet est un prototype. Avant toute mise en production :

- **Chiffrement non branché** : un module AES-256-GCM existe dans `bot-service/crypto.js`, mais les messages circulent et sont stockés en clair. Le chiffrement au repos de la table `conversations` reste à faire.
- **Pas d'authentification entre services** : les ports 8001 à 8005 ne doivent pas être exposés publiquement en l'état.
- **Historique de session en mémoire** dans `chat-service` : il est perdu au redémarrage et n'est pas partagé entre plusieurs instances.
- **Pas encore de tests automatisés.**
- Les dossiers `bot-server/` et `server/` contiennent la première version monolithique, conservée pour référence.

## Licence

ISC
