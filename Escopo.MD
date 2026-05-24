# 🚀 📦 Visão Geral do Produto

## 🧩 Nome DomainSearchAI 


## 🎯 Objetivo

Plataforma SaaS para:

* Gerar variações de domínios automaticamente
* Verificar disponibilidade (RDAP/WHOIS) em lote
* Sugerir nomes inteligentes (IA opcional)
* Exportar e integrar com APIs externas

---

# 🏗️ Arquitetura Geral

```mermaid id="ny7zjd"
graph TD
A[Frontend - React/Next] --> B[API FastAPI]
B --> C[Domain Generator Service]
B --> D[Domain Checker Service]
B --> E[Queue (Redis + Celery)]
D --> F[RDAP / WHOIS APIs]
B --> G[PostgreSQL]
B --> H[Auth (JWT)]
```

---

# ⚙️ Stack Tecnológica

## Backend

* **FastAPI**
* **Python 3.11+**
* **aiohttp / httpx**
* **Celery + Redis** (jobs pesados)
* **PostgreSQL**

## Infra

* Docker
* Nginx
* (opcional) Kubernetes / Railway / Fly.io

## Frontend (futuro)

* Next.js
* Tailwind

---

# 📦 Módulos do Sistema

## 1. Domain Generator Service

Responsável por criar variações:

### Inputs:

```json
{
  "keywords": ["energy", "on"],
  "tlds": [".com", ".io"],
  "options": {
    "prefixes": true,
    "suffixes": true,
    "hyphen": true
  }
}
```

### Outputs:

```json
{
  "domains": ["energyon.com", "getenergyon.io"]
}
```

---

## 2. Domain Checker Service

Verifica disponibilidade:

* RDAP (principal)
* WHOIS fallback
* DNS fallback (extra robustez)

### Status possíveis:

* AVAILABLE
* TAKEN
* PREMIUM (futuro)
* ERROR

---

## 3. Job Queue (essencial p/ SaaS)

Para evitar travamento:

* Processamento assíncrono
* Batch grande (1000+ domínios)
* Retry automático

---

## 4. Auth & Billing (SaaS)

* JWT Authentication
* Planos:

  * Free → limite 50 checks/dia
  * Pro → 1000/dia
  * Enterprise → ilimitado

---

## 5. Persistência

### Tabelas principais:

#### users

```sql
id
email
password_hash
plan
created_at
```

#### domain_searches

```sql
id
user_id
keywords
tlds
created_at
```

#### domain_results

```sql
id
search_id
domain
status
checked_at
```

---

# 🔌 API REST (FastAPI)

## 🔐 Auth

### POST /auth/register

### POST /auth/login

---

## 🔍 Domínios

### POST /domains/generate

Gera variações

```json
{
  "keywords": ["energy", "on"]
}
```

---

### POST /domains/check

Checa disponibilidade

```json
{
  "domains": ["energyon.com"]
}
```

---

### POST /domains/search (🔥 principal endpoint)

Pipeline completo:

```json
{
  "keywords": ["energy", "on"],
  "tlds": [".com", ".io"]
}
```

### Response:

```json
{
  "job_id": "abc123",
  "status": "processing"
}
```

---

### GET /domains/search/{job_id}

```json
{
  "status": "done",
  "results": [
    {"domain": "energyon.com", "status": "AVAILABLE"}
  ]
}
```

---

## 📊 Usuário

### GET /me/usage

```json
{
  "plan": "free",
  "used": 32,
  "limit": 50
}
```

---

# 🔄 Fluxo principal (core do SaaS)

1. Usuário envia keywords
2. API gera variações
3. Cria job assíncrono
4. Worker processa:

   * Checa RDAP
   * Salva resultados
5. Usuário consulta resultado

---

# 📁 Estrutura de Projeto

```bash id="efg74x"
app/
├── main.py
├── api/
│   ├── routes/
│   │   ├── domains.py
│   │   ├── auth.py
│   ├── deps.py
├── core/
│   ├── config.py
│   ├── security.py
├── services/
│   ├── generator.py
│   ├── checker.py
├── workers/
│   ├── celery_app.py
│   ├── tasks.py
├── models/
│   ├── user.py
│   ├── domain.py
├── schemas/
│   ├── domain.py
│   ├── user.py
├── db/
│   ├── session.py
│   ├── base.py
```

---

# ⚡ Estratégias importantes

## 🔥 Performance

* Batch requests (async)
* Limite de concorrência
* Cache de domínio (TTL)

---

## 🛡️ Anti-bloqueio

* Rotação de User-Agent
* Proxy pool (futuro)
* Retry com backoff

---

## 💰 Monetização

* Limite por plano
* Pay-per-check (opcional)
* API pública com key

---

# 🔐 Segurança

* Rate limit por IP/user
* JWT expiração curta
* Hash de senha (bcrypt)

---

# 📈 Roadmap (evolução)

## V1 (MVP)

✔ Generator
✔ Checker RDAP
✔ API REST
✔ Auth básico

---

## V2

* IA naming
* Score de branding
* Sugestão SEO

---

## V3

* Compra direta de domínio
* Monitoramento de expiração
* Alertas

---

# 💡 Diferencial competitivo

* Velocidade (async + fila)
* Geração inteligente (não só concat)
* API-first (plugável em qualquer produto)
* Escalável desde o início
