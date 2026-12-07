---
title: mon-workflows-worker
emoji: ⚙️
colorFrom: indigo
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
short_description: Worker Mistral Workflows du chat mon-app
---

# mon-workflows-worker

Worker auto-hébergé pour le workflow durable `assistant_gemini` (chat mon-app).

- `DEPLOYMENT_NAME` (variable Space) : nom du déploiement à servir.
- `MISTRAL_API_KEY`, `GEMINI_API_KEY` (secrets Space).

Le serveur HTTP sur `:7860` répond `ok` et garde le worker supervisé.
