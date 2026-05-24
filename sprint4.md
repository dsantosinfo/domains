# 🏃 Sprint 4 - Queue System (Celery + Redis)

**Duração:** 2 semanas  
**Objetivo:** Implementar sistema de filas assíncronas para processamento em batch

---

## 🎯 Objetivos da Sprint

- [ ] Configurar Redis no docker-compose
- [ ] Setup do Celery com FastAPI
- [ ] Criar tasks assíncronas
- [ ] Implementar job de verificação em batch
- [ ] Sistema de status de jobs
- [ ] Retry automático com backoff

---

## 📦 User Stories

### US4.1 - Configuração do Redis
**Como** desenvolvedor  
**Quero** Redis rodando em Docker  
**Para** usar como broker e backend do Celery

**Critérios de Aceite:**
- [ ] Redis no docker-compose
- [ ] Health check configurado
- [ ] Persistência opcional habilitada
- [ ] Variáveis de ambiente configuradas

**Tarefas Técnicas:**
- [ ] Adicionar Redis ao docker-compose
```yaml
redis:
  image: redis:7-alpine
  ports:
    - "6379:6379"
  volumes:
    - redis_data:/data
  command: redis-server --appendonly yes
```
- [ ] Configurar connection URL
- [ ] Testar conexão com `redis-py`

---

### US4.2 - Setup do Celery
**Como** desenvolvedor  
**Quero** Celery configurado  
**Para** processar jobs em background

**Critérios de Aceite:**
- [ ] Celery app inicializado
- [ ] Configurado com Redis broker
- [ ] Worker rodando em container separado
- [ ] Logging configurado

**Tarefas Técnicas:**
- [ ] Criar `app/workers/celery_app.py`
```python
from celery import Celery

celery_app = Celery(
    "domainsearch",
    broker="redis://redis:6379/0",
    backend="redis://redis:6379/0"
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)
```
- [ ] Criar `app/workers/tasks.py`
- [ ] Adicionar worker ao docker-compose

---

### US4.3 - Task de Check de Domínios
**Como** usuário  
**Quero** verificar múltiplos domínios em background  
**Para** não travar a API

**Critérios de Aceite:**
- [ ] Task `check_domains_task` criada
- [ ] Processa lista de domínios
- [ ] Salva resultados no banco
- [ ] Atualiza status do job
- [ ] Suporta 1000+ domínios

**Tarefas Técnicas:**
- [ ] Criar task assíncrona
```python
@celery_app.task(bind=True, max_retries=3)
def check_domains_task(self, domain_ids: List[str]):
    # Carregar domínios do DB
    # Checar disponibilidade
    # Salvar resultados
    # Atualizar status
    pass
```
- [ ] Implementar processamento em batch
- [ ] Adicionar progresso (% completado)
- [ ] Tratar falhas individuais

---

### US4.4 - Task de Search Completo
**Como** usuário  
**Quero** executar search completo (gerar + check)  
**Para** ter fluxo automatizado

**Critérios de Aceite:**
- [ ] Task `domain_search_task` criada
- [ ] Gera variações
- [ ] Verifica disponibilidade
- [ ] Salva search e resultados
- [ ] Notifica conclusão

**Tarefas Técnicas:**
- [ ] Criar task principal
```python
@celery_app.task(bind=True)
def domain_search_task(self, user_id: str, keywords: List[str], tlds: List[str]):
    # 1. Gerar domínios
    # 2. Verificar disponibilidade
    # 3. Salvar no DB
    # 4. Retornar job_id
    pass
```
- [ ] Integrar com DomainGenerator
- [ ] Integrar com DomainChecker
- [ ] Criar registro em `domain_searches`

---

### US4.5 - Sistema de Status de Jobs
**Como** usuário  
**Quero** consultar status do meu job  
**Para** saber quando está pronto

**Critérios de Aceite:**
- [ ] Tabela `jobs` ou status no search
- [ ] Status: PENDING, PROCESSING, DONE, FAILED
- [ ] Armazena resultado ou erro
- [ ] Progresso em porcentagem

**Modelo de Job:**
```python
class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"

class Job(Base):
    id: UUID (PK)
    user_id: UUID (FK)
    task_type: String
    status: JobStatus
    progress: Integer (0-100)
    result: JSON (nullable)
    error: String (nullable)
    created_at: DateTime
    completed_at: DateTime (nullable)
```

**Tarefas Técnicas:**
- [ ] Criar modelo `Job`
- [ ] Criar migrations
- [ ] Atualizar status durante task
- [ ] Endpoint para consultar status

---

### US4.6 - Retry com Backoff
**Como** desenvolvedor  
**Quero** retry automático em falhas  
**Para** aumentar confiabilidade

**Critérios de Aceite:**
- [ ] Max 3 retries por task
- [ ] Backoff exponencial (1min, 5min, 15min)
- [ ] Log de retries
- [ ] Marca como FAILED após max

**Tarefas Técnicas:**
- [ ] Configurar retry no Celery
```python
@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def check_domain_task(self, domain_id: str):
    try:
        # check logic
    except Exception as exc:
        raise self.retry(exc, countdown=2 ** self.request.retries * 60)
```
- [ ] Implementar backoff exponencial
- [ ] Logar tentativas
- [ ] Tratar falha permanente

---

### US4.7 - Worker em Docker
**Como** desenvolvedor  
**Quero** worker rodando em container  
**Para** escalar independentemente

**Critérios de Aceite:**
- [ ] Dockerfile do worker
- [ ] Serviço no docker-compose
- [ ] Logs centralizados
- [ ] Health check

**Tarefas Técnicas:**
- [ ] Criar `Dockerfile.worker`
- [ ] Adicionar ao docker-compose
```yaml
worker:
  build:
    context: .
    dockerfile: Dockerfile.worker
  command: celery -A app.workers.celery_app worker --loglevel=info
  depends_on:
    - redis
    - db
  volumes:
    - ./app:/app
```
- [ ] Configurar logging
- [ ] Testar processamento

---

## 🧪 Testes

### Testes Unitários
```python
def test_celery_config():
    assert celery_app.conf.broker_url == "redis://redis:6379/0"
    assert celery_app.conf.result_backend == "redis://redis:6379/0"

def test_task_retry_config():
    task = check_domains_task
    assert task.max_retries == 3
```

### Testes de Integração
```python
@pytest.mark.integration
def test_check_domains_task():
    # Criar domínios no DB
    # Disparar task
    # Aguardar processamento
    # Verificar resultados salvos
    pass

def test_job_status_update():
    # Criar job
    # Executar task
    # Verificar status mudou para DONE
    pass
```

---

## 📚 Entregáveis

| Artefato | Localização |
|----------|-------------|
| Celery App | `app/workers/celery_app.py` |
| Tasks | `app/workers/tasks.py` |
| Job Model | `app/models/job.py` |
| Docker Worker | `Dockerfile.worker` |
| Docker Compose | Atualizado com redis + worker |
| Testes | `tests/test_tasks.py` |

---

## ⚠️ Riscos e Mitigações

| Risco | Impacto | Mitigação |
|-------|---------|-----------|
| Redis cair | Crítico | Health check + restart automático |
| Task infinita | Alto | Timeout máximo configurado |
| Memory leak | Alto | Worker com auto-restart periódico |
| Perda de jobs | Alto | Result backend persistente |

---

## 📊 Critérios de Sucesso da Sprint

- [ ] ✅ Redis rodando no docker-compose
- [ ] ✅ Worker Celery processando tasks
- [ ] ✅ Job de 100 domínios em < 2 minutos
- [ ] ✅ Status atualizado corretamente
- [ ] ✅ Retry funcionando em falhas
- [ ] ✅ Logs do worker visíveis

---

## 🔗 Links Úteis

- [Celery Docs](https://docs.celeryq.dev/en/stable/)
- [Celery + FastAPI](https://testdriven.io/blog/fastapi-celery-redis/)
- [Redis Docs](https://redis.io/docs/)
- [Retry Patterns](https://docs.celeryq.dev/en/stable/userguide/tasks.html#retrying)

---

*Status: 📋 Pendente | Pontos: 13*
