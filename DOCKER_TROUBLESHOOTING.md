# 🐛 Docker Troubleshooting

## Erro: ModuleNotFoundError: No module named 'app'

Este erro ocorre quando o Docker não consegue encontrar o módulo `app`.

### Soluções Aplicadas

1. **PYTHONPATH configurado** no Dockerfile e docker-compose.yml
2. **Entrypoint script** que adiciona `/app` ao sys.path
3. **Estrutura de pastas** corrigida

### Como Rodar

#### Opção 1: Docker Compose (Recomendado)

```bash
# Build e run
docker-compose up --build

# Ou com worker
docker-compose --profile full up --build
```

#### Opção 2: Docker Build Manual

```bash
# Build da imagem
docker build -t domainsearchai:latest .

# Run do container
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/domainsearch \
  -e REDIS_URL=redis://localhost:6379/0 \
  domainsearchai:latest
```

#### Opção 3: Desenvolvimento Local (Sem Docker)

```bash
# Instalar dependências
pip install -r requirements.txt

# Rodar diretamente
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Ou usar Makefile
make dev
```

### Verificando se está funcionando

```bash
# Health check
curl http://localhost:8000/health

# Deve retornar:
# {"status":"healthy","version":"1.0.0"}
```

### Logs do Docker

```bash
# Ver logs
docker-compose logs -f api

# Ver logs do worker
docker-compose logs -f worker
```

### Rebuild Forçado

Se houver problemas de cache:

```bash
# Rebuild sem cache
docker-compose build --no-cache

# Limpar volumes (cuidado: apaga dados do banco!)
docker-compose down -v
```

### Arquivos Modificados

| Arquivo | Mudança |
|---------|---------|
| `Dockerfile` | Adicionado entrypoint.sh, PYTHONPATH |
| `docker-compose.yml` | PYTHONPATH nas env vars |
| `entrypoint.sh` | Script de inicialização |
| `__init__.py` | Package identifier |

### Problemas Comuns

#### 1. Volume montado incorretamente

**Problema:** `./app:/app` sobrescreve `/app`

**Solução:** Usar `./app:/app/app` ou remover volumes

#### 2. PYTHONPATH não configurado

**Problema:** Python não encontra módulo `app`

**Solução:** `ENV PYTHONPATH=/app` no Dockerfile

#### 3. Working Directory errado

**Problema:** WORKDIR não configurado

**Solução:** `WORKDIR /app` no Dockerfile

### Testando Localmente Primeiro

Sempre teste localmente antes de rodar no Docker:

```bash
# Teste local
python -c "from app.main import app; print('OK')"

# Deve imprimir: OK
```
