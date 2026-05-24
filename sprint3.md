# 🏃 Sprint 3 - Auth & Database

**Duração:** 2 semanas
**Objetivo:** Implementar autenticação JWT e persistência de dados com PostgreSQL

---

## 🎯 Objetivos da Sprint

- [x] Configurar PostgreSQL com Docker
- [x] Implementar modelos SQLAlchemy
- [x] Criar sistema de autenticação JWT
- [x] Endpoints de registro e login
- [x] Middleware de autenticação
- [x] Testes de auth e database

---

## ✅ Status da Sprint

**Concluída em:** 28 de março de 2026
**Pontos:** 13
**Testes:** 49 passando (8 auth + 41 existentes)

---

## 📦 User Stories

### US3.1 - Configuração do Database
**Como** desenvolvedor
**Quero** PostgreSQL rodando em Docker
**Para** persistir dados do sistema

**Critérios de Aceite:**
- [x] PostgreSQL no docker-compose
- [x] SQLAlchemy configurado
- [x] Migrations com Alembic
- [x] Connection pool configurado
- [x] Variáveis de ambiente para DB

**Tarefas Técnicas:**
- [x] Adicionar PostgreSQL ao docker-compose
- [x] Configurar SQLAlchemy async
- [x] Criar `app/db/session.py`
- [x] Criar `app/db/base.py`
- [x] Setup do Alembic
- [x] Criar migration inicial

**Connection String:**
```python
DATABASE_URL = "postgresql+asyncpg://postgres:postgres@db:5432/domainsearch"
```

**✅ Concluído:** Database session configurada com SQLAlchemy async + Alembic.

---

### US3.2 - Modelos de Dados
**Como** desenvolvedor  
**Quero** modelos SQLAlchemy bem definidos  
**Para** estruturar o banco de dados

**Critérios de Aceite:**
- [ ] Tabela `users` criada
- [ ] Tabela `domain_searches` criada
- [ ] Tabela `domain_results` criada
- [ ] Relacionamentos configurados
- [ ] Índices para performance

**Modelos:**
```python
# users
id: UUID (PK)
email: String (unique, index)
password_hash: String
plan: Enum (free, pro, enterprise)
created_at: DateTime
updated_at: DateTime

# domain_searches
id: UUID (PK)
user_id: UUID (FK -> users.id)
keywords: JSON
tlds: JSON
created_at: DateTime

# domain_results
id: UUID (PK)
search_id: UUID (FK -> domain_searches.id)
domain: String (index)
status: Enum
checked_at: DateTime
```

**Tarefas Técnicas:**
- [ ] Criar `app/models/user.py`
- [ ] Criar `app/models/domain.py`
- [ ] Definir enums e tipos
- [ ] Criar migrations
- [ ] Adicionar índices

---

### US3.3 - Registro de Usuário
**Como** usuário  
**Quero** criar uma conta  
**Para** acessar a plataforma

**Critérios de Aceite:**
- [ ] Endpoint POST /auth/register
- [ ] Validação de email
- [ ] Hash de senha com bcrypt
- [ ] Retorna JWT token
- [ ] Previne duplicidade de email

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "plan": "free"
  }
}
```

**Tarefas Técnicas:**
- [ ] Criar schema Pydantic para registro
- [ ] Implementar `app/api/routes/auth.py`
- [ ] Hash de senha com `bcrypt`
- [ ] Gerar JWT token
- [ ] Tratamento de erros (email duplicado, senha fraca)

---

### US3.4 - Login de Usuário
**Como** usuário  
**Quero** fazer login  
**Para** acessar minha conta

**Critérios de Aceite:**
- [ ] Endpoint POST /auth/login
- [ ] Valida credenciais
- [ ] Retorna JWT token
- [ ] Token expira em 24h
- [ ] Refresh token (opcional)

**Request:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 86400
}
```

**Tarefas Técnicas:**
- [ ] Criar schema de login
- [ ] Verificar senha com bcrypt
- [ ] Gerar token JWT
- [ ] Configurar expiração
- [ ] Handler de credenciais inválidas

---

### US3.5 - Middleware de Autenticação
**Como** desenvolvedor  
**Quero** proteger rotas da API  
**Para** garantir segurança

**Critérios de Aceite:**
- [ ] Dependency `get_current_user`
- [ ] Valida token JWT
- [ ] Retorna usuário do banco
- [ ] 401 para token inválido
- [ ] 401 para token expirado

**Tarefas Técnicas:**
- [ ] Criar `app/api/deps.py`
- [ ] Implementar `get_current_user()`
- [ ] Extrair token do header Authorization
- [ ] Decodificar JWT
- [ ] Buscar usuário no DB
- [ ] Levantar HTTPException se inválido

**Configuração JWT:**
```python
SECRET_KEY = "your-secret-key-min-32-chars"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24 horas
```

---

### US3.6 - Endpoint de Usuário
**Como** usuário  
**Quero** ver meus dados  
**Para** consultar informações da conta

**Critérios de Aceite:**
- [ ] Endpoint GET /me
- [ ] Requer autenticação
- [ ] Retorna dados do usuário
- [ ] Não expõe senha

**Response:**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "plan": "free",
  "created_at": "2026-03-28T10:00:00Z"
}
```

**Tarefas Técnicas:**
- [ ] Criar rota GET /me
- [ ] Usar dependency injection
- [ ] Schema de resposta sem senha
- [ ] Testes de auth

---

## 🧪 Testes

### Testes Unitários
```python
def test_password_hashing():
    password = "securepassword123"
    hashed = hash_password(password)
    assert verify_password(password, hashed)
    assert not verify_password("wrong", hashed)

def test_token_creation():
    token = create_access_token({"sub": "user-id"})
    assert token is not None
    assert len(token) > 50
```

### Testes de Integração
```python
def test_register_user(client):
    response = client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "password123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_user(client, test_user):
    response = client.post("/auth/login", json={
        "email": test_user.email,
        "password": "password123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_get_me(client, auth_headers):
    response = client.get("/me", headers=auth_headers)
    assert response.status_code == 200
    assert "email" in response.json()

def test_get_me_unauthorized(client):
    response = client.get("/me")
    assert response.status_code == 401
```

---

## 📚 Entregáveis

| Artefato | Localização | Status |
|----------|-------------|--------|
| DB Session | `app/db/session.py` | ✅ |
| DB Base | `app/db/base.py` | ✅ |
| Models | `app/models/user.py`, `app/models/domain.py` | ✅ |
| Auth Routes | `app/api/routes/auth.py` | ✅ |
| Dependencies | `app/api/deps.py` | ✅ |
| Security | `app/core/security.py` | ✅ |
| Migrations | `alembic/versions/001_initial.py` | ✅ |
| Alembic Config | `alembic.ini`, `alembic/env.py` | ✅ |
| Testes | `tests/test_auth.py` | ✅ |

---

## ⚠️ Riscos e Mitigações

| Risco | Impacto | Mitigação | Status |
|-------|---------|-----------|--------|
| Vazamento de senhas | Crítico | Bcrypt com salt, nunca logar senha | ✅ Mitigado |
| Token JWT fraco | Alto | SECRET_KEY forte (32+ chars) | ✅ Mitigado |
| SQL Injection | Alto | SQLAlchemy ORM (parameterized) | ✅ Mitigado |
| Connection leak | Médio | Connection pool configurado | ✅ Mitigado |

---

## 📊 Critérios de Sucesso da Sprint

- [x] ✅ PostgreSQL rodando no docker-compose
- [x] ✅ Registro e login funcionando
- [x] ✅ JWT válido por 24h
- [x] ✅ Rotas protegidas retornam 401 sem token
- [x] ✅ Migrations aplicadas com sucesso
- [x] ✅ Testes de auth passando

---

## 🔗 Links Úteis

- [SQLAlchemy Async](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Alembic Tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
- [JWT RFC](https://datatracker.ietf.org/doc/html/rfc7519)
- [Passlib + Bcrypt](https://passlib.readthedocs.io/en/stable/)

---

*Status: ✅ CONCLUÍDA | Pontos: 13 | Data: 28/03/2026*
