# 🏃 Sprint 5 - API REST Completa

**Duração:** 2 semanas  
**Objetivo:** Implementar todos os endpoints da API REST conforme especificação

---

## 🎯 Objetivos da Sprint

- [ ] Endpoint POST /domains/generate
- [ ] Endpoint POST /domains/check
- [ ] Endpoint POST /domains/search (principal)
- [ ] Endpoint GET /domains/search/{job_id}
- [ ] Endpoint GET /me/usage
- [ ] Documentação OpenAPI/Swagger
- [ ] Validações e error handling

---

## 📦 User Stories

### US5.1 - Endpoint POST /domains/generate
**Como** usuário  
**Quero** gerar variações de domínios  
**Para** ter opções para verificar

**Critérios de Aceite:**
- [ ] Endpoint protegido (requer auth)
- [ ] Aceita keywords e opções
- [ ] Retorna lista de domínios gerados
- [ ] Limite máximo de 500 domínios
- [ ] Response em < 500ms

**Request:**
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

**Response:**
```json
{
  "domains": [
    "energyon.com",
    "energyon.io",
    "getenergyon.com",
    "energyonapp.io",
    "energy-on.com"
  ],
  "count": 5,
  "limit_reached": false
}
```

**Tarefas Técnicas:**
- [ ] Criar rota em `app/api/routes/domains.py`
- [ ] Schema Pydantic de input
- [ ] Schema Pydantic de output
- [ ] Integrar com DomainGenerator
- [ ] Adicionar validações
- [ ] Testes de API

---

### US5.2 - Endpoint POST /domains/check
**Como** usuário  
**Quero** verificar disponibilidade de domínios  
**Para** saber quais posso registrar

**Critérios de Aceite:**
- [ ] Endpoint protegido (requer auth)
- [ ] Aceita lista de domínios (max 100)
- [ ] Retorna status de cada domínio
- [ ] Timeout de 30s para batch
- [ ] Rate limiting por usuário

**Request:**
```json
{
  "domains": ["energyon.com", "getenergy.io"]
}
```

**Response:**
```json
{
  "results": [
    {
      "domain": "energyon.com",
      "status": "AVAILABLE",
      "method": "RDAP"
    },
    {
      "domain": "getenergy.io",
      "status": "TAKEN",
      "method": "RDAP"
    }
  ],
  "count": 2,
  "checked_at": "2026-03-28T10:00:00Z"
}
```

**Tarefas Técnicas:**
- [ ] Criar endpoint /domains/check
- [ ] Validar lista de domínios
- [ ] Limitar a 100 domínios por request
- [ ] Processar assincronamente (async/await)
- [ ] Atualizar contador de uso do usuário
- [ ] Tratar timeouts

---

### US5.3 - Endpoint POST /domains/search 🔥
**Como** usuário  
**Quero** executar search completo  
**Para** gerar e verificar em um passo

**Critérios de Aceite:**
- [ ] Endpoint protegido (requer auth)
- [ ] Cria job assíncrono
- [ ] Retorna job_id imediatamente
- [ ] Dispara task Celery
- [ ] Limite baseado no plano do usuário

**Request:**
```json
{
  "keywords": ["energy", "on"],
  "tlds": [".com", ".io"]
}
```

**Response:**
```json
{
  "job_id": "abc123-def456",
  "status": "pending",
  "estimated_time": 30
}
```

**Tarefas Técnicas:**
- [ ] Criar endpoint principal /domains/search
- [ ] Validar input do usuário
- [ ] Verificar limite do plano
- [ ] Criar registro de job
- [ ] Disparar `domain_search_task.delay()`
- [ ] Retornar job_id

---

### US5.4 - Endpoint GET /domains/search/{job_id}
**Como** usuário  
**Quero** consultar resultado do meu job  
**Para** ver domínios disponíveis

**Critérios de Aceite:**
- [ ] Endpoint protegido (requer auth)
- [ ] Retorna status do job
- [ ] Se DONE, retorna resultados
- [ ] Se PROCESSING, retorna progresso
- [ ] Se FAILED, retorna erro

**Response (DONE):**
```json
{
  "job_id": "abc123",
  "status": "done",
  "progress": 100,
  "results": [
    {
      "domain": "energyon.com",
      "status": "AVAILABLE"
    },
    {
      "domain": "getenergy.io",
      "status": "TAKEN"
    }
  ],
  "summary": {
    "total": 50,
    "available": 35,
    "taken": 15
  },
  "completed_at": "2026-03-28T10:05:00Z"
}
```

**Response (PROCESSING):**
```json
{
  "job_id": "abc123",
  "status": "processing",
  "progress": 45,
  "message": "Checking domains..."
}
```

**Tarefas Técnicas:**
- [ ] Criar endpoint GET /domains/search/{job_id}
- [ ] Buscar job no banco
- [ ] Verificar permissão (dono do job)
- [ ] Retornar status apropriado
- [ ] Calcular summary dos resultados

---

### US5.5 - Endpoint GET /me/usage
**Como** usuário  
**Quero** ver meu uso atual  
**Para** saber meu limite do plano

**Critérios de Aceite:**
- [ ] Endpoint protegido (requer auth)
- [ ] Retorna plano do usuário
- [ ] Retorna domínios verificados hoje
- [ ] Retorna limite do plano
- [ ] Retorna reset time

**Response:**
```json
{
  "user_id": "uuid",
  "email": "user@example.com",
  "plan": "free",
  "used": 32,
  "limit": 50,
  "remaining": 18,
  "reset_at": "2026-03-29T00:00:00Z"
}
```

**Tarefas Técnicas:**
- [ ] Criar endpoint GET /me/usage
- [ ] Contar checks do dia no DB
- [ ] Buscar limite do plano
- [ ] Calcular remaining
- [ ] Calcular reset time (meia-noite UTC)

---

### US5.6 - Validações e Error Handling
**Como** desenvolvedor  
**Quero** tratar erros corretamente  
**Para** dar boa experiência ao usuário

**Critérios de Aceite:**
- [ ] HTTP 400 para input inválido
- [ ] HTTP 401 para não autenticado
- [ ] HTTP 403 para limite excedido
- [ ] HTTP 404 para job não encontrado
- [ ] HTTP 429 para rate limit
- [ ] HTTP 500 para erro interno
- [ ] Mensagens de erro claras

**Formato de Erro:**
```json
{
  "detail": {
    "code": "LIMIT_EXCEEDED",
    "message": "You have exceeded your daily limit of 50 checks",
    "remaining": 0,
    "reset_at": "2026-03-29T00:00:00Z"
  }
}
```

**Tarefas Técnicas:**
- [ ] Criar exception handlers customizados
- [ ] Definir códigos de erro
- [ ] Implementar middleware de erro
- [ ] Logar erros para debugging
- [ ] Não expor detalhes internos

---

### US5.7 - Documentação OpenAPI
**Como** desenvolvedor/consumidor  
**Quero** documentação da API  
**Para** saber como usar os endpoints

**Critérios de Aceite:**
- [ ] Swagger UI em /docs
- [ ] ReDoc em /redoc
- [ ] Schemas documentados
- [ ] Exemplos de request/response
- [ ] Tags organizadas
- [ ] Descrição de endpoints

**Tarefas Técnicas:**
- [ ] Configurar OpenAPI metadata
```python
app = FastAPI(
    title="DomainSearchAI",
    description="SaaS para busca e verificação de domínios",
    version="1.0.0"
)
```
- [ ] Adicionar tags em cada rota
- [ ] Documentar schemas com exemplos
- [ ] Adicionar descrições nos endpoints
- [ ] Testar Swagger UI

---

## 🧪 Testes

### Testes de API
```python
def test_generate_domains(client, auth_headers):
    response = client.post("/domains/generate", json={
        "keywords": ["test"],
        "tlds": [".com"]
    }, headers=auth_headers)
    assert response.status_code == 200
    assert "domains" in response.json()

def test_check_domains(client, auth_headers):
    response = client.post("/domains/check", json={
        "domains": ["test.com"]
    }, headers=auth_headers)
    assert response.status_code == 200
    assert "results" in response.json()

def test_search_creates_job(client, auth_headers):
    response = client.post("/domains/search", json={
        "keywords": ["test"],
        "tlds": [".com"]
    }, headers=auth_headers)
    assert response.status_code == 200
    assert "job_id" in response.json()

def test_get_job_status(client, auth_headers, created_job):
    response = client.get(f"/domains/search/{created_job.id}", headers=auth_headers)
    assert response.status_code == 200
    assert "status" in response.json()

def test_get_usage(client, auth_headers, test_user):
    response = client.get("/me/usage", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["plan"] == test_user.plan

def test_unauthorized_access(client):
    response = client.get("/me/usage")
    assert response.status_code == 401
```

---

## 📚 Entregáveis

| Artefato | Localização |
|----------|-------------|
| Domain Routes | `app/api/routes/domains.py` |
| Auth Routes | `app/api/routes/auth.py` (Sprint 3) |
| Schemas | `app/schemas/domain.py`, `app/schemas/job.py` |
| Exceptions | `app/core/exceptions.py` |
| Testes API | `tests/test_api_domains.py` |
| OpenAPI Config | `app/main.py` |

---

## ⚠️ Riscos e Mitigações

| Risco | Impacto | Mitigação |
|-------|---------|-----------|
| API lenta | Alto | Async + cache + profiling |
| Jobs travando | Alto | Timeout + health check |
| Rate limit burlado | Médio | Validar por IP + usuário |
| Erros vazando | Médio | Exception handlers globais |

---

## 📊 Critérios de Sucesso da Sprint

- [ ] ✅ Todos os endpoints implementados
- [ ] ✅ Swagger UI acessível e documentado
- [ ] ✅ Testes de API passando (>90% coverage)
- [ ] ✅ Error handling consistente
- [ ] ✅ Rate limiting funcionando
- [ ] ✅ Performance < 500ms (exceto search async)

---

## 🔗 Links Úteis

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [OpenAPI Spec](https://swagger.io/specification/)
- [Pydantic Advanced](https://docs.pydantic.dev/latest/concepts/validators/)
- [HTTP Status Codes](https://http.cat/)

---

*Status: 📋 Pendente | Pontos: 13*
