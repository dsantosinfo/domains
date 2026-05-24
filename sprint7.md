# 🏃 Sprint 7 - Frontend MVP (Next.js)

**Duração:** 2 semanas  
**Objetivo:** Criar interface web moderna e funcional com Next.js

---

## 🎯 Objetivos da Sprint

- [ ] Setup do Next.js com TypeScript
- [ ] Configurar Tailwind CSS
- [ ] Página de landing
- [ ] Dashboard do usuário
- [ ] Interface de search de domínios
- [ ] Página de billing
- [ ] Autenticação no frontend

---

## 📦 User Stories

### US7.1 - Setup do Next.js
**Como** desenvolvedor  
**Quero** Next.js configurado  
**Para** desenvolver o frontend

**Critérios de Aceite:**
- [ ] Next.js 14+ com App Router
- [ ] TypeScript configurado
- [ ] Tailwind CSS instalado
- [ ] ESLint + Prettier
- [ ] Estrutura de pastas organizada

**Tarefas Técnicas:**
- [ ] Criar app com `create-next-app`
```bash
npx create-next-app@latest frontend --typescript --tailwind --eslint
```
- [ ] Configurar aliases (`@/components`, `@/lib`)
- [ ] Criar estrutura base
```
frontend/
├── app/
│   ├── (auth)/
│   │   ├── login/
│   │   └── register/
│   ├── dashboard/
│   ├── search/
│   ├── billing/
│   ├── layout.tsx
│   └── page.tsx
├── components/
│   ├── ui/
│   ├── domain/
│   └── layout/
├── lib/
│   ├── api.ts
│   └── auth.ts
└── hooks/
```
- [ ] Configurar variáveis de ambiente
- [ ] Adicionar ao docker-compose (dev)

---

### US7.2 - Landing Page
**Como** visitante  
**Quero** ver uma landing page atraente  
**Para** entender o produto

**Critérios de Aceite:**
- [ ] Hero section com CTA
- [ ] Features/benefícios
- [ ] Pricing cards
- [ ] Footer com links
- [ ] Responsivo (mobile-first)
- [ ] Performance > 90 no Lighthouse

**Seções:**
```
1. Header (logo + nav + login/register)
2. Hero ("Encontre domínios disponíveis em segundos")
3. Features (Geração IA, Check em batch, API)
4. How it works (3 passos)
5. Pricing (3 cards: Free, Pro, Enterprise)
6. CTA final
7. Footer
```

**Tarefas Técnicas:**
- [ ] Criar componente `HeroSection`
- [ ] Criar componente `FeatureCard`
- [ ] Criar componente `PricingCard`
- [ ] Criar layout responsivo
- [ ] Otimizar imagens (next/image)
- [ ] Adicionar animações sutis (Framer Motion)

---

### US7.3 - Login/Register
**Como** usuário  
**Quero** fazer login/cadastro  
**Para** acessar a plataforma

**Critérios de Aceite:**
- [ ] Formulário de login
- [ ] Formulário de registro
- [ ] Validação de campos
- [ ] Feedback de erro
- [ ] Redirecionamento após login
- [ ] Persistir token (localStorage)

**Tarefas Técnicas:**
- [ ] Criar página `/login`
- [ ] Criar página `/register`
- [ ] Componentes de formulário
- [ ] Validação com Zod ou Yup
- [ ] Integração com API auth
- [ ] Context de autenticação
- [ ] Protected routes

**Exemplo de Auth Context:**
```tsx
// lib/auth-context.tsx
const AuthContext = createContext({})

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  
  const login = async (email, password) => {
    const response = await api.post('/auth/login', { email, password })
    localStorage.setItem('token', response.data.access_token)
    setUser(response.data.user)
  }
  
  const logout = () => {
    localStorage.removeItem('token')
    setUser(null)
  }
  
  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}
```

---

### US7.4 - Dashboard
**Como** usuário  
**Quero** um dashboard  
**Para** ver minhas searches recentes

**Critérios de Aceite:**
- [ ] Sidebar de navegação
- [ ] Header com user info
- [ ] Cards de resumo (usage)
- [ ] Lista de searches recentes
- [ ] Botão "Nova Search"
- [ ] Loading states

**Tarefas Técnicas:**
- [ ] Criar layout do dashboard
- [ ] Componente `Sidebar`
- [ ] Componente `DashboardHeader`
- [ ] Componente `UsageCard`
- [ ] Componente `RecentSearches`
- [ ] Fetch de dados da API
- [ ] Skeleton loading

**Estrutura do Dashboard:**
```tsx
┌─────────────────────────────────────┐
│ Sidebar │  Header                   │
│         ├───────────────────────────┤
│ - Home  │  Usage: 32/50 checks      │
│ - Search│  Plan: Free               │
│ - Billing│                          │
│         │  Recent Searches          │
│         │  ┌─────────────────────┐  │
│         │  │ energy, on - 28/03 │  │
│         │  │ ai, startup - 27/03│  │
│         │  └─────────────────────┘  │
└─────────────────────────────────────┘
```

---

### US7.5 - Search de Domínios 🔥
**Como** usuário  
**Quero** buscar domínios  
**Para** encontrar opções disponíveis

**Critérios de Aceite:**
- [ ] Input de keywords (multipla)
- [ ] Seleção de TLDs (checkboxes)
- [ ] Opções avançadas (prefix, suffix, hyphen)
- [ ] Botão de search
- [ ] Polling de status do job
- [ ] Resultados em tabela
- [ ] Filtros (available/taken)
- [ ] Exportar resultados (CSV)

**Tarefas Técnicas:**
- [ ] Criar página `/search`
- [ ] Componente `KeywordInput` (tags input)
- [ ] Componente `TLDSelector`
- [ ] Componente `SearchOptions`
- [ ] Componente `JobStatus` (progress bar)
- [ ] Componente `ResultsTable`
- [ ] Polling hook
- [ ] Export CSV function

**Exemplo de Polling:**
```tsx
// hooks/use-job-polling.ts
function useJobPolling(jobId: string) {
  const [job, setJob] = useState(null)
  
  useEffect(() => {
    const poll = async () => {
      const { data } = await api.get(`/domains/search/${jobId}`)
      setJob(data)
      
      if (data.status === 'done') {
        clearInterval(interval)
      }
    }
    
    poll()
    const interval = setInterval(poll, 2000)
    
    return () => clearInterval(interval)
  }, [jobId])
  
  return job
}
```

**Resultados:**
```tsx
┌────────────────────────────────────────┐
│ Domain           │ Status    │ Action  │
├────────────────────────────────────────┤
│ energyon.com     │ ✅ Available│ Copy  │
│ getenergy.io     │ ❌ Taken   │ -      │
│ energy-on.com    │ ✅ Available│ Copy  │
└────────────────────────────────────────┘
```

---

### US7.6 - Página de Billing
**Como** usuário  
**Quero** gerenciar meu plano  
**Para** fazer upgrade ou cancelar

**Critérios de Aceite:**
- [ ] Mostrar plano atual
- [ ] Cards de planos disponíveis
- [ ] Botão de upgrade
- [ ] Histórico de pagamentos
- [ ] Status da assinatura
- [ ] Botão de cancelar

**Tarefas Técnicas:**
- [ ] Criar página `/billing`
- [ ] Componente `CurrentPlan`
- [ ] Componente `PlanComparison`
- [ ] Componente `PaymentHistory`
- [ ] Integração com Stripe checkout
- [ ] Feedback de upgrade

---

### US7.7 - Componentes UI Reutilizáveis
**Como** desenvolvedor  
**Quero** componentes UI  
**Para** acelerar desenvolvimento

**Critérios de Aceite:**
- [ ] Button (variants: primary, secondary, outline)
- [ ] Input (com error state)
- [ ] Card
- [ ] Badge/Tag
- [ ] Modal
- [ ] Toast notifications
- [ ] Loading spinner

**Tarefas Técnicas:**
- [ ] Criar `components/ui/Button.tsx`
- [ ] Criar `components/ui/Input.tsx`
- [ ] Criar `components/ui/Card.tsx`
- [ ] Criar `components/ui/Badge.tsx`
- [ ] Criar `components/ui/Modal.tsx`
- [ ] Integrar com `react-hot-toast` ou `sonner`
- [ ] Documentar com Storybook (opcional)

---

## 🧪 Testes

### Testes de Componentes
```tsx
describe('KeywordInput', () => {
  it('adiciona keyword ao pressionar Enter', () => {
    render(<KeywordInput />)
    fireEvent.change(input, { target: { value: 'test' } })
    fireEvent.keyDown(input, { key: 'Enter' })
    expect(screen.getByText('test')).toBeInTheDocument()
  })
})

describe('ResultsTable', () => {
  it('mostra status AVAILABLE em verde', () => {
    const results = [{ domain: 'test.com', status: 'AVAILABLE' }]
    render(<ResultsTable results={results} />)
    expect(screen.getByText('Available')).toHaveClass('text-green-600')
  })
})
```

---

## 📚 Entregáveis

| Artefato | Localização |
|----------|-------------|
| App Next.js | `frontend/` |
| Landing Page | `frontend/app/page.tsx` |
| Dashboard | `frontend/app/dashboard/page.tsx` |
| Search Page | `frontend/app/search/page.tsx` |
| Components UI | `frontend/components/ui/` |
| Auth Context | `frontend/lib/auth-context.tsx` |
| API Client | `frontend/lib/api.ts` |
| Hooks | `frontend/hooks/` |

---

## ⚠️ Riscos e Mitigações

| Risco | Impacto | Mitigação |
|-------|---------|-----------|
| CORS issues | Alto | Configurar backend corretamente |
| Token expirando | Médio | Refresh token + redirect |
| Polling excessivo | Médio | Intervalo de 2-5s + cleanup |
| Mobile quebrado | Alto | Testar desde o início |

---

## 📊 Critérios de Sucesso da Sprint

- [ ] ✅ Landing page responsiva e bonita
- [ ] ✅ Login/register funcionando
- [ ] ✅ Dashboard com dados reais
- [ ] ✅ Search de domínios completa
- [ ] ✅ Resultados em tempo real
- [ ] ✅ Billing page funcional
- [ ] ✅ Performance > 80 no Lighthouse

---

## 🔗 Links Úteis

- [Next.js Docs](https://nextjs.org/docs)
- [Tailwind CSS](https://tailwindcss.com/docs)
- [shadcn/ui](https://ui.shadcn.com/) (componentes prontos)
- [Framer Motion](https://www.framer.com/motion/)
- [React Hot Toast](https://react-hot-toast.com/)

---

*Status: 📋 Pendente | Pontos: 13*
