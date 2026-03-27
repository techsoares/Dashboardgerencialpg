# PGMais Dashboard — Como rodar localmente

## Pré-requisitos

- Python 3.11+
- Node.js 20+
- Docker Desktop

## 0. Configurar ambiente

```bash
# Copie o template e preencha suas credenciais
cp .env.example .env

# Valide o .env (mostra o que falta)
python verify_env.py
```

## 1. Terminal 1 — Redis

```bash
docker-compose up -d
```

## 2. Terminal 2 — Backend (FastAPI)

```bash
cd backend
source venv/Scripts/activate    # Windows Git Bash
# source venv/bin/activate      # Linux/Mac
uvicorn backend.main:app --port 9090 --reload
```

API disponível em: http://localhost:9090/docs

## 3. Terminal 3 — Frontend (React + Vite)

```bash
cd frontend
npm run dev
```

App disponível em: http://localhost:4000

## Mapa de portas

| Serviço  | Porta |
|----------|-------|
| Frontend | 4000  |
| Backend  | 9090  |
| Redis    | 6379  |

## Carga inicial do Jira

Após logar, dispare o sync via Swagger ou curl:

```bash
curl -X POST http://localhost:9090/api/admin/sync \
  -H "Authorization: Bearer SEU_JWT_AQUI"
```
