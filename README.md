# 🚀 DomainSearchAI

Plataforma SaaS para geração e verificação de disponibilidade de domínios.

## ✨ Features

- 🔄 Geração automática de variações de domínios
- ✅ Verificação de disponibilidade (RDAP/WHOIS/DNS)
- ⚡ Processamento assíncrono em batch
- 🔐 Autenticação JWT
- 💳 Planos e billing (Free, Pro, Enterprise)
- 🎨 Frontend moderno com Next.js

## 🚀 Quick Start

### Pré-requisitos

- Python 3.11+
- Docker e Docker Compose

### Desenvolvimento

```bash
# Clonar repositório
git clone <repo-url>
cd domains

# Criar ambiente virtual
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Instalar dependências
pip install -r requirements.txt

# Rodar com Docker
docker-compose up -d

# Acessar API docs
http://localhost:8000/docs
```

## 📁 Estrutura do Projeto

```
app/
├── api/
│   ├── routes/
│   │   ├── domains.py
│   │   └── auth.py
│   └── deps.py
├── core/
│   ├── config.py
│   └── security.py
├── services/
│   ├── generator.py
│   └── checker.py
├── workers/
│   ├── celery_app.py
│   └── tasks.py
├── models/
│   ├── user.py
│   └── domain.py
├── schemas/
│   ├── domain.py
│   └── user.py
├── db/
│   ├── session.py
│   └── base.py
└── main.py
```

## 📦 Principais Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/auth/register` | Registrar usuário |
| POST | `/auth/login` | Login |
| POST | `/domains/generate` | Gerar variações de domínios |
| POST | `/domains/check` | Verificar disponibilidade |
| POST | `/domains/search` | Search completo (gerar + check) |
| GET | `/domains/search/{job_id}` | Consultar resultado do job |
| GET | `/me/usage` | Ver uso do plano |

## 🏗️ Arquitetura

- **Backend:** FastAPI + Python 3.11
- **Frontend:** Next.js 14 + TypeScript (Sprint 7)
- **Database:** PostgreSQL 15
- **Queue:** Celery + Redis
- **Auth:** JWT

## 📋 Planos

| Plano | Checks/dia | Batch Size | Preço |
|-------|------------|------------|-------|
| Free | 50 | 100 | $0 |
| Pro | 1000 | 500 | $29.99/mês |
| Enterprise | Ilimitado | 5000 | Sob consulta |

## 🧪 Testes

```bash
pytest --cov=app tests/
```

## 📄 License

MIT

## 🏃 Status do Desenvolvimento

### Sprint 1 - COMPLETA ✅

- [x] Setup do ambiente de desenvolvimento
- [x] Estrutura inicial do projeto FastAPI
- [x] Domain Generator Service implementado
- [x] Docker configurado
- [x] 26 testes unitários passando

### Sprint 2 - COMPLETA ✅

- [x] RDAP Checker implementado (20+ TLDs)
- [x] WHOIS Checker (fallback)
- [x] DNS Checker (última opção)
- [x] DomainChecker unificado com cache
- [x] Rate limiting e anti-bloqueio
- [x] 41 testes unitários passando

### Sprint 3 - COMPLETA ✅

- [x] PostgreSQL + SQLAlchemy async
- [x] Modelos: User, DomainSearch, DomainResult, Job
- [x] Alembic migrations configurado
- [x] Autenticação JWT (bcrypt + jose)
- [x] Endpoints: /auth/register, /auth/login, /auth/me, /auth/me/usage
- [x] Endpoints de domains protegidos com auth
- [x] 49 testes unitários passando

**Endpoints disponíveis:**
- `GET /` - Informações da API
- `GET /health` - Health check
- `POST /api/v1/auth/register` - Registrar usuário
- `POST /api/v1/auth/login` - Login
- `GET /api/v1/auth/me` - Dados do usuário
- `GET /api/v1/auth/me/usage` - Uso do plano
- `POST /api/v1/domains/generate` - Gerar variações (requer auth)
- `POST /api/v1/domains/check` - Verificar disponibilidade (requer auth)
- `POST /api/v1/domains/search` - Search completo (requer auth)
- `GET /api/v1/domains/search/{job_id}` - Consultar resultado (requer auth)

**Próxima sprint:** Sprint 4 - Queue System (Celery + Redis)
