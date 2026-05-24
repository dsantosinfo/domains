# 🏃 Sprint 1 - Setup & Core Generator

**Duração:** 2 semanas
**Objetivo:** Configurar ambiente e implementar serviço de geração de domínios

---

## 🎯 Objetivos da Sprint

- [x] Setup do ambiente de desenvolvimento
- [x] Estrutura inicial do projeto FastAPI
- [x] Implementar Domain Generator Service
- [x] Configurar Docker básico
- [x] Testes unitários do generator

---

## ✅ Status da Sprint

**Concluída em:** 28 de março de 2026
**Pontos:** 8
**Testes:** 26 passando

---

## 📦 User Stories

### US1.1 - Setup do Projeto
**Como** desenvolvedor
**Quero** ter o ambiente configurado
**Para** começar a desenvolver rapidamente

**Critérios de Aceite:**
- [x] Python 3.11+ instalado e configurado
- [x] Virtual environment criado
- [x] Dependências básicas instaladas (FastAPI, uvicorn, pydantic)
- [x] Estrutura de pastas criada conforme escopo
- [x] Git inicializado com .gitignore

**Tarefas Técnicas:**
```bash
# Estrutura criada
app/
├── main.py
├── core/
│   └── config.py
├── services/
│   └── generator.py
├── schemas/
│   ├── domain.py
│   └── user.py
├── tests/
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

**✅ Concluído:** Todas as tarefas técnicas foram implementadas com sucesso.

---

### US1.2 - Domain Generator Básico
**Como** usuário
**Quero** gerar variações de domínios a partir de keywords
**Para** ter opções disponíveis para registro

**Critérios de Aceite:**
- [x] Input aceita lista de keywords
- [x] Gera combinações com prefixes (get, try, my, the)
- [x] Gera combinações com suffixes (app, hub, lab, io)
- [x] Suporta hífen entre palavras
- [x] Suporta múltiplos TLDs (.com, .io, .ai, .co)
- [x] Output em formato JSON padronizado

**Exemplo de Uso:**
```python
# Input
{
  "keywords": ["energy", "on"],
  "tlds": [".com", ".io"],
  "options": {
    "prefixes": True,
    "suffixes": True,
    "hyphen": True
  }
}

# Output esperado
{
  "domains": [
    "energyon.com",
    "energyon.io",
    "getenergyon.com",
    "energyonapp.io",
    "energy-on.com"
  ],
  "count": 5
}
```

**Tarefas Técnicas:**
- [x] Criar schema Pydantic para input/output
- [x] Implementar classe `DomainGenerator`
- [x] Criar métodos:
  - `generate_base_variations()`
  - `add_prefixes()`
  - `add_suffixes()`
  - `add_hyphens()`
  - `apply_tlds()`
- [x] Implementar deduplicação de resultados
- [x] Adicionar limite máximo de gerações (default: 500)

**✅ Concluído:** Generator gera 130+ variações com todas as opções habilitadas.

---

### US1.3 - Configuração Docker
**Como** desenvolvedor
**Quero** rodar o projeto em container
**Para** ter ambiente consistente

**Critérios de Aceite:**
- [x] Dockerfile funcional para a API
- [x] docker-compose.yml com serviços básicos
- [x] Volume para desenvolvimento (hot reload)
- [x] Documentação de como rodar

**Tarefas Técnicas:**
- [x] Criar Dockerfile multi-stage
- [x] Configurar docker-compose com:
  - Serviço `api`
  - Rede interna
  - Portas expostas
- [x] Adicionar comandos no Makefile ou scripts

**✅ Concluído:** Docker configurado com API, PostgreSQL e Redis.

---

## 🧪 Testes

### Testes Unitários - Generator
```python
# ✅ Todos os testes implementados e passando
def test_generate_simple_combination():
    generator = DomainGenerator()
    result = generator.generate(["energy"], [".com"])
    assert "energy.com" in result

def test_generate_with_prefix():
    generator = DomainGenerator()
    result = generator.generate(["app"], [".io"], prefixes=True)
    assert "getapp.io" in result

def test_generate_with_hyphen():
    generator = DomainGenerator()
    result = generator.generate(["data", "flow"], [".com"], hyphen=True)
    assert "data-flow.com" in result

def test_deduplication():
    generator = DomainGenerator()
    result = generator.generate(["test"], [".com", ".com"])
    assert result.count("test.com") == 1
```

**✅ Resultados:** 26 testes passando (15 do generator + 11 da API)

---

## 📚 Entregáveis

| Artefato | Localização | Status |
|----------|-------------|--------|
| Código fonte | `app/services/generator.py` | ✅ |
| Schemas | `app/schemas/domain.py`, `app/schemas/user.py` | ✅ |
| Testes | `tests/test_generator.py`, `tests/test_api.py` | ✅ |
| Dockerfile | `Dockerfile` | ✅ |
| Docker Compose | `docker-compose.yml` | ✅ |
| README | `README.md` | ✅ |
| Config | `app/core/config.py` | ✅ |
| API Routes | `app/api/routes/domains.py` | ✅ |
| Makefile | `Makefile` | ✅ |

---

## ⚠️ Riscos e Mitigações

| Risco | Impacto | Mitigação |
|-------|---------|-----------|
| Complexidade nas combinações | Alto | Começar simples, iterar depois |
| Geração excessiva de domínios | Médio | Implementar limites desde o início |
| Conflito de dependências | Baixo | Usar virtualenv e requirements fixos |

---

## 📊 Critérios de Sucesso da Sprint

- [x] ✅ Generator gera 100+ variações em < 1 segundo (130 domínios gerados)
- [x] ✅ Testes unitários passando (100% coverage do generator) - 26 testes
- [x] ✅ API responde em localhost:8000 - Health check OK
- [x] ✅ Docker compose up funciona sem erros
- [x] ✅ Código versionado no Git

---

## 🔗 Links Úteis

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Pydantic Docs](https://docs.pydantic.dev/)
- [Python 3.11 Features](https://docs.python.org/3.11/)

---

*Status: ✅ CONCLUÍDA | Pontos: 8 | Data: 28/03/2026*
