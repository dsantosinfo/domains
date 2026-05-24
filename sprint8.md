# 🏃 Sprint 8 - Polimento & Deploy

**Duração:** 2 semanas  
**Objetivo:** Preparar para produção, otimizar e deploy

---

## 🎯 Objetivos da Sprint

- [ ] Otimização de performance
- [ ] Segurança em produção
- [ ] CI/CD pipeline
- [ ] Deploy em produção
- [ ] Monitoramento e logs
- [ ] Documentação final
- [ ] Backup e recovery

---

## 📦 User Stories

### US8.1 - Otimização de Performance
**Como** usuário  
**Quero** a plataforma rápida  
**Para** ter boa experiência

**Critérios de Aceite:**
- [ ] API response < 200ms (cache hits)
- [ ] Frontend LCP < 2.5s
- [ ] Bundle size otimizado
- [ ] Imagens otimizadas (WebP)
- [ ] Cache configurado

**Tarefas Técnicas:**
- [ ] Profiling da API
```python
# Adicionar middleware de timing
@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    process_time = time.time() - start
    response.headers["X-Process-Time"] = str(process_time)
    return response
```
- [ ] Otimizar queries do banco (índices)
- [ ] Configurar cache headers
- [ ] Lazy loading no frontend
- [ ] Code splitting (Next.js)
- [ ] Compressão gzip/brotli

**Checklist de Performance:**
- [ ] Database indexes criados
- [ ] Query optimization (N+1 checks)
- [ ] Redis cache para resultados
- [ ] CDN para estáticos
- [ ] Image optimization (next/image)

---

### US8.2 - Segurança em Produção
**Como** usuário  
**Quero** meus dados seguros  
**Para** confiar na plataforma

**Critérios de Aceite:**
- [ ] HTTPS forçado
- [ ] Headers de segurança
- [ ] CORS configurado
- [ ] Rate limiting ativo
- [ ] SQL injection prevenido
- [ ] XSS prevenido

**Tarefas Técnicas:**
- [ ] Configurar HTTPS (certificado SSL)
- [ ] Security headers middleware
```python
@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response
```
- [ ] CORS origins específicas
- [ ] Rate limiting com `slowapi`
- [ ] Sanitizar inputs
- [ ] Environment variables seguras

**Configuração CORS:**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://domainsearchai.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

### US8.3 - CI/CD Pipeline
**Como** desenvolvedor  
**Quero** deploy automatizado  
**Para** entregar rápido e seguro

**Critérios de Aceite:**
- [ ] Tests rodam no push
- [ ] Build automatizado
- [ ] Deploy em staging
- [ ] Deploy em produção (manual trigger)
- [ ] Rollback fácil

**Tarefas Técnicas:**
- [ ] Criar `.github/workflows/ci.yml`
```yaml
name: CI/CD

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: pytest --cov=app tests/
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build Docker image
        run: docker build -t domainsearchai:latest .
      - name: Push to registry
        run: echo "Push to your registry"

  deploy-staging:
    needs: build
    if: github.ref == 'refs/heads/develop'
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to staging
        run: echo "Deploy to staging"

  deploy-prod:
    needs: build
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment: production
    steps:
      - name: Deploy to production
        run: echo "Deploy to production"
```
- [ ] Configurar environments (staging, production)
- [ ] Secrets no GitHub
- [ ] Auto-deploy em staging
- [ ] Manual approval para produção

---

### US8.4 - Deploy em Produção
**Como** DevOps  
**Quero** deploy confiável  
**Para** plataforma no ar

**Critérios de Aceite:**
- [ ] Docker em produção
- [ ] PostgreSQL gerenciado
- [ ] Redis gerenciado
- [ ] Nginx reverse proxy
- [ ] SSL/HTTPS
- [ ] Health checks

**Opções de Deploy:**

**Opção A: Railway/Render (Recomendado para MVP)**
```yaml
# railway.toml
[build]
builder = "DOCKERFILE"

[deploy]
healthcheckPath = "/health"
healthcheckTimeout = 100
restartPolicyType = "ON_FAILURE"
```

**Opção B: VPS + Docker**
```bash
# docker-compose.prod.yml
version: '3.8'
services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
  
  api:
    build: .
    environment:
      - DATABASE_URL=postgresql://...
      - REDIS_URL=redis://...
    depends_on:
      - db
      - redis
  
  worker:
    build: .
    command: celery -A app.workers.celery_app worker
    depends_on:
      - redis
  
  db:
    image: postgres:15
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_PASSWORD=${DB_PASSWORD}
  
  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

**Tarefas Técnicas:**
- [ ] Escolher provedor (Railway, Render, Fly.io, ou VPS)
- [ ] Configurar variáveis de ambiente
- [ ] Setup de banco de dados
- [ ] Configurar domínio
- [ ] SSL com Let's Encrypt
- [ ] Testar deploy

---

### US8.5 - Monitoramento e Logs
**Como** desenvolvedor  
**Quero** monitorar a plataforma  
**Para** detectar problemas rápido

**Critérios de Aceite:**
- [ ] Logs estruturados
- [ ] Health check endpoint
- [ ] Métricas de performance
- [ ] Alertas de erro
- [ ] Uptime monitoring

**Tarefas Técnicas:**
- [ ] Configurar logging
```python
import structlog

structlog.configure(
    processors=[
        structlog.processors.JSONRenderer()
    ],
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
)

logger = structlog.get_logger()
```
- [ ] Endpoint `/health`
```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": await check_db(),
        "redis": await check_redis(),
        "celery": await check_celery()
    }
```
- [ ] Integração com Sentry (erros)
- [ ] Uptime monitoring (UptimeRobot, Pingdom)
- [ ] Dashboard de métricas (Grafana opcional)

**Sentry Setup:**
```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn=SENTRY_DSN,
    integrations=[FastApiIntegration()],
    traces_sample_rate=1.0,
)
```

---

### US8.6 - Backup e Recovery
**Como** administrador  
**Quero** backups automáticos  
**Para** recuperar dados se necessário

**Critérios de Aceite:**
- [ ] Backup diário do PostgreSQL
- [ ] Backup do Redis (se persistente)
- [ ] Retenção de 30 dias
- [ ] Teste de restore
- [ ] Backup em cloud (S3, GCS)

**Tarefas Técnicas:**
- [ ] Script de backup
```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump $DATABASE_URL > backup_$DATE.sql
aws s3 cp backup_$DATE.sql s3://$BUCKET/backups/
# Delete backups older than 30 days
find /backups -mtime +30 -delete
```
- [ ] Cron job diário
- [ ] Upload para S3/GCS
- [ ] Documentar processo de restore
- [ ] Testar restore em staging

---

### US8.7 - Documentação Final
**Como** desenvolvedor/usuário  
**Quero** documentação completa  
**Para** usar e manter o projeto

**Critérios de Aceite:**
- [ ] README.md completo
- [ ] API documentation atualizada
- [ ] Setup instructions
- [ ] Contributing guidelines
- [ ] Changelog

**Tarefas Técnicas:**
- [ ] Atualizar README.md
```markdown
# DomainSearchAI

## Quick Start
1. Clone repositório
2. `docker-compose up -d`
3. Acesse http://localhost:8000/docs

## Features
- Geração de domínios
- Check de disponibilidade
- API REST
- Dashboard

## Tech Stack
- Backend: FastAPI, Python 3.11
- Frontend: Next.js 14, TypeScript
- Database: PostgreSQL 15
- Queue: Celery + Redis
```
- [ ] Criar CHANGELOG.md
- [ ] Documentar variáveis de ambiente
- [ ] API examples no README
- [ ] Adicionar badges

---

## 🧪 Testes Finais

### Testes de Carga
```python
# tests/load_test.py
import asyncio
import aiohttp

async def stress_test():
    async with aiohttp.ClientSession() as session:
        tasks = []
        for i in range(100):
            task = check_domain(session, f"test{i}.com")
            tasks.append(task)
        await asyncio.gather(*tasks)

# Executar e medir:
# - Requests por segundo
# - Error rate
# - Latência média/p95/p99
```

### Checklist de Produção
- [ ] Todos os testes passando
- [ ] Linting sem erros
- [ ] Secrets configuradas
- [ ] Domínio configurado
- [ ] SSL ativo
- [ ] Backups agendados
- [ ] Monitoramento ativo
- [ ] Logs centralizados

---

## 📚 Entregáveis

| Artefato | Localização |
|----------|-------------|
| CI/CD Config | `.github/workflows/` |
| Docker Compose Prod | `docker-compose.prod.yml` |
| Nginx Config | `nginx.conf` |
| Backup Script | `scripts/backup.sh` |
| README Final | `README.md` |
| Changelog | `CHANGELOG.md` |
| Health Check | `app/api/routes/health.py` |

---

## ⚠️ Riscos e Mitigações

| Risco | Impacto | Mitigação |
|-------|---------|-----------|
| Downtime no deploy | Alto | Blue-green ou rolling deploy |
| Dados corrompidos | Crítico | Backup testado + rollback plan |
| Performance ruim | Alto | Load testing prévio |
| Segurança | Crítico | Security audit + headers |

---

## 📊 Critérios de Sucesso da Sprint

- [ ] ✅ Plataforma em produção acessível
- [ ] ✅ HTTPS funcionando
- [ ] ✅ CI/CD pipeline automatizado
- [ ] ✅ Monitoramento ativo
- [ ] ✅ Backups agendados
- [ ] ✅ Documentação completa
- [ ] ✅ Load test aprovado (100 req/s)

---

## 🚀 Pós-Lançamento

### Próximos Passos (V2)
- [ ] IA naming suggestions
- [ ] Brand score
- [ ] API pública
- [ ] Integrações (Namecheap, GoDaddy)
- [ ] Monitoramento de expiração

### Métricas para Acompanhar
- DAU/MAU
- Conversion rate (free → pro)
- API response time
- Error rate
- Uptime %

---

## 🔗 Links Úteis

- [Railway Docs](https://docs.railway.app/)
- [Render Docs](https://render.com/docs)
- [Sentry](https://docs.sentry.io/)
- [Let's Encrypt](https://letsencrypt.org/)
- [GitHub Actions](https://docs.github.com/en/actions)

---

*Status: 📋 Pendente | Pontos: 13*
