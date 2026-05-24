# 🏃 Sprint 6 - Billing & Planos

**Duração:** 2 semanas  
**Objetivo:** Implementar sistema de planos, limites e billing

---

## 🎯 Objetivos da Sprint

- [ ] Definir estrutura de planos
- [ ] Implementar limites por plano
- [ ] Sistema de upgrade de plano
- [ ] Integração com Stripe (opcional)
- [ ] Webhooks de pagamento
- [ ] Dashboard de billing

---

## 📦 User Stories

### US6.1 - Estrutura de Planos
**Como** produto  
**Quero** definir planos claros  
**Para** segmentar usuários

**Critérios de Aceite:**
- [ ] Plano Free definido
- [ ] Plano Pro definido
- [ ] Plano Enterprise definido
- [ ] Limites claros por plano
- [ ] Preços configurados

**Definição de Planos:**
```python
class PlanType(str, Enum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"

PLAN_LIMITS = {
    PlanType.FREE: {
        "daily_checks": 50,
        "batch_size": 100,
        "api_access": False,
        "support": "community"
    },
    PlanType.PRO: {
        "daily_checks": 1000,
        "batch_size": 500,
        "api_access": True,
        "support": "email"
    },
    PlanType.ENTERPRISE: {
        "daily_checks": -1,  # ilimitado
        "batch_size": 5000,
        "api_access": True,
        "support": "dedicated"
    }
}

PLAN_PRICES = {
    PlanType.FREE: 0,
    PlanType.PRO: 29.99,  # USD/mês
    PlanType.ENTERPRISE: "custom"
}
```

**Tarefas Técnicas:**
- [ ] Criar enum `PlanType`
- [ ] Definir constantes de limites
- [ ] Criar schema de resposta de planos
- [ ] Endpoint GET /plans (público)

---

### US6.2 - Limites por Plano
**Como** usuário  
**Quero** ter limites claros no meu plano  
**Para** saber o que posso usar

**Critérios de Aceite:**
- [ ] Validação de daily_checks
- [ ] Validação de batch_size
- [ ] Bloqueio ao exceder limite
- [ ] Mensagem de upgrade
- [ ] Reset diário do contador

**Tarefas Técnicas:**
- [ ] Criar service `app/services/usage_tracker.py`
```python
class UsageTracker:
    async def get_daily_usage(self, user_id: str) -> int
    async def increment_usage(self, user_id: str, count: int) -> bool
    async def check_limit(self, user_id: str, requested: int) -> bool
    async def reset_daily_usage(self)
```
- [ ] Middleware de verificação de limite
- [ ] Exception `LimitExceededError`
- [ ] Job diário para reset (cron)

**Resposta de Limite Excedido:**
```json
{
  "detail": {
    "code": "LIMIT_EXCEEDED",
    "message": "Daily limit exceeded. Upgrade to Pro for more checks.",
    "current_plan": "free",
    "daily_limit": 50,
    "used_today": 50,
    "upgrade_url": "/billing/upgrade"
  }
}
```

---

### US6.3 - Upgrade de Plano
**Como** usuário  
**Quero** fazer upgrade do meu plano  
**Para** ter mais recursos

**Critérios de Aceite:**
- [ ] Endpoint POST /billing/upgrade
- [ ] Aceita plano desejado
- [ ] Valida plano atual
- [ ] Processa upgrade
- [ ] Atualiza limite imediatamente

**Request:**
```json
{
  "plan": "pro"
}
```

**Response:**
```json
{
  "success": true,
  "previous_plan": "free",
  "new_plan": "pro",
  "effective_date": "2026-03-28T10:00:00Z",
  "next_billing_date": "2026-04-28"
}
```

**Tarefas Técnicas:**
- [ ] Criar rota POST /billing/upgrade
- [ ] Validar downgrade (permitir?)
- [ ] Atualizar plano no DB
- [ ] Log de mudança de plano
- [ ] Email de confirmação (opcional)

---

### US6.4 - Integração com Stripe
**Como** usuário  
**Quero** pagar com cartão de crédito  
**Para** assinar plano Pro

**Critérios de Aceite:**
- [ ] Stripe configurado
- [ ] Checkout session criada
- [ ] Redirecionamento para Stripe
- [ ] Callback de sucesso
- [ ] Tratamento de falha

**Tarefas Técnicas:**
- [ ] Instalar `stripe` package
- [ ] Configurar Stripe keys
- [ ] Criar produtos no Stripe
- [ ] Endpoint POST /billing/checkout
```python
@router.post("/billing/checkout")
async def create_checkout_session(
    plan: PlanType,
    current_user: User = Depends(get_current_user)
):
    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[{
            "price": STRIPE_PRICE_IDS[plan],
            "quantity": 1,
        }],
        mode="subscription",
        success_url=f"{FRONTEND_URL}/billing/success?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{FRONTEND_URL}/billing/cancel",
        metadata={"user_id": str(current_user.id)}
    )
    return {"checkout_url": session.url}
```
- [ ] Salvar subscription_id no DB

---

### US6.5 - Webhooks do Stripe
**Como** sistema  
**Quero** receber webhooks de pagamento  
**Para** atualizar assinaturas automaticamente

**Critérios de Aceite:**
- [ ] Endpoint POST /billing/webhook
- [ ] Verifica signature do Stripe
- [ ] Handle `checkout.session.completed`
- [ ] Handle `customer.subscription.updated`
- [ ] Handle `invoice.payment_failed`
- [ ] Idempotência

**Tarefas Técnicas:**
- [ ] Criar rota de webhook
```python
@router.post("/billing/webhook")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None)
):
    payload = await request.body()
    try:
        event = stripe.Webhook.construct_event(
            payload, stripe_signature, WEBHOOK_SECRET
        )
    except:
        raise HTTPException(400, "Invalid signature")
    
    if event.type == "checkout.session.completed":
        await handle_checkout_completed(event.data.object)
    elif event.type == "customer.subscription.updated":
        await handle_subscription_updated(event.data.object)
    
    return {"status": "ok"}
```
- [ ] Handlers para cada evento
- [ ] Atualizar plano do usuário
- [ ] Log de webhooks recebidos

---

### US6.6 - Dashboard de Billing
**Como** usuário  
**Quero** ver meu status de billing  
**Para** gerenciar minha assinatura

**Critérios de Aceite:**
- [ ] Endpoint GET /billing/status
- [ ] Retorna plano atual
- [ ] Retorna próximo billing
- [ ] Retorna histórico de pagamentos
- [ ] Link para cancelar

**Response:**
```json
{
  "current_plan": "pro",
  "status": "active",
  "current_period_start": "2026-03-01",
  "current_period_end": "2026-03-31",
  "cancel_at_period_end": false,
  "payment_method": {
    "brand": "visa",
    "last4": "4242"
  },
  "invoices": [
    {
      "id": "inv_123",
      "date": "2026-03-01",
      "amount": 29.99,
      "status": "paid"
    }
  ]
}
```

**Tarefas Técnicas:**
- [ ] Criar endpoint GET /billing/status
- [ ] Buscar subscription do Stripe
- [ ] Format response
- [ ] Endpoint POST /billing/cancel
- [ ] Manter acesso até fim do período

---

### US6.7 - API Key para Enterprise
**Como** usuário Enterprise  
**Quero** uma API key  
**Para** integrar com meus sistemas

**Critérios de Aceite:**
- [ ] Gerar API key única
- [ ] Endpoint para criar/revogar keys
- [ ] Auth via header X-API-Key
- [ ] Rate limit por API key
- [ ] Logs de uso por key

**Tarefas Técnicas:**
- [ ] Criar tabela `api_keys`
```python
class APIKey(Base):
    id: UUID (PK)
    user_id: UUID (FK)
    key: String (unique, hashed)
    name: String
    created_at: DateTime
    revoked_at: DateTime (nullable)
    last_used_at: DateTime (nullable)
```
- [ ] Endpoint POST /api-keys
- [ ] Endpoint GET /api-keys
- [ ] Endpoint DELETE /api-keys/{id}
- [ ] Dependency `get_current_user_by_api_key`
- [ ] Hash de keys (como senhas)

---

## 🧪 Testes

### Testes Unitários
```python
def test_plan_limits():
    assert PLAN_LIMITS[PlanType.FREE]["daily_checks"] == 50
    assert PLAN_LIMITS[PlanType.PRO]["daily_checks"] == 1000
    assert PLAN_LIMITS[PlanType.ENTERPRISE]["daily_checks"] == -1

def test_usage_tracker():
    tracker = UsageTracker()
    assert await tracker.check_limit(user_free, 50) == True
    assert await tracker.check_limit(user_free, 51) == False
```

### Testes de Integração
```python
def test_upgrade_plan(client, auth_headers):
    response = client.post("/billing/upgrade", json={
        "plan": "pro"
    }, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["new_plan"] == "pro"

def test_limit_exceeded(client, auth_headers, maxed_user):
    response = client.post("/domains/check", json={
        "domains": ["test.com"]
    }, headers=auth_headers)
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == "LIMIT_EXCEEDED"

@pytest.mark.integration
def test_stripe_webhook(client):
    payload = create_test_event("checkout.session.completed")
    signature = create_stripe_signature(payload)
    response = client.post("/billing/webhook", 
                          json=payload,
                          headers={"Stripe-Signature": signature})
    assert response.status_code == 200
```

---

## 📚 Entregáveis

| Artefato | Localização |
|----------|-------------|
| Planos Config | `app/core/plans.py` |
| Usage Tracker | `app/services/usage_tracker.py` |
| Billing Routes | `app/api/routes/billing.py` |
| Stripe Integration | `app/services/stripe_service.py` |
| API Keys Model | `app/models/api_key.py` |
| Webhooks | `app/api/webhooks/stripe.py` |
| Testes | `tests/test_billing.py` |

---

## ⚠️ Riscos e Mitigações

| Risco | Impacto | Mitigação |
|-------|---------|-----------|
| Webhook não chega | Alto | Retry do Stripe + idempotência |
| Usuário burla limite | Alto | Validação server-side + cache |
| Stripe fora do ar | Médio | Fallback para upgrade manual |
| Vazamento de API key | Alto | Hash + rotação fácil |

---

## 📊 Critérios de Sucesso da Sprint

- [ ] ✅ 3 planos configurados e funcionais
- [ ] ✅ Limites sendo validados corretamente
- [ ] ✅ Upgrade de plano instantâneo
- [ ] ✅ Stripe checkout funcionando (modo teste)
- [ ] ✅ Webhooks atualizando assinaturas
- [ ] ✅ API keys geradas e validadas

---

## 🔗 Links Úteis

- [Stripe Docs](https://stripe.com/docs)
- [Stripe Webhooks](https://stripe.com/docs/webhooks)
- [Stripe Test Cards](https://stripe.com/docs/testing#cards)
- [Subscription API](https://stripe.com/docs/api/subscriptions)

---

*Status: 📋 Pendente | Pontos: 13*
