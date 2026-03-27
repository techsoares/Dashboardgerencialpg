# 🧠 MEMÓRIA CENTRAL DO PROJETO (CONTEXTO GLOBAL)
# NOME: PGMais Dashboard Corporativo (Visão Empresa - v2)
# STATUS: Inicialização (Greenfield)

## 1. VISÃO GERAL DO PRODUTO
O PGMais Dashboard é uma aplicação web corporativa projetada para fornecer à Diretoria e Lideranças uma visão unificada do portfólio de clientes (ex: Itaú). O sistema cruza dados de diferentes Business Units (Projetos no Jira) em tempo real.
[cite_start]O propósito central da PGMais é construir, facilitar, otimizar e valorizar as relações entre pessoas [cite: 85, 86][cite_start], e o dashboard reflete o posicionamento "PGMais. tech, but people first."[cite: 304].

## 2. STACK TECNOLÓGICA (INFRAESTRUTURA EM NUVEM)
A aplicação foi desenhada para alta concorrência e processamento orientado a eventos, com deploy alvo em servidor na Nuvem:
* **Frontend:** React 19.2, Vite 7.3, CSS Modules, TanStack Query.
* **Componentes UI:** Permitido o uso de biblioteca Headless (ex: Radix, Shadcn/UI), com estilização estritamente sobrescrita pelo Brandguide da PGMais.
* **Backend:** FastAPI (Python 3.11+), modo estritamente assíncrono, Pydantic 2.7+ e SQLAlchemy 2.0+.
* **Banco de Dados & Realtime:** Supabase (PostgreSQL) com suporte a JSONB e extensão `pgvector` nativa. Utilização do `@supabase/supabase-js` para WebSockets no frontend.
* **Mensageria & Ingestão:** Redis (rodando via Docker). O backend recebe Jira Cloud Webhooks de projetos específicos e os enfileira no Redis para processamento por Workers.
* **Inteligência Artificial:** Claude Sonnet 4.6 via OpenRouter API. O LLM atua processando o contexto de 15 a 20 chamados ativos por cliente para gerar insights executivos.

## 3. REGRAS DE NEGÓCIO E SEGURANÇA (INFOSEC)
* **Autenticação Exclusiva:** O login é feito **obrigatoriamente** via Google Workspace SSO (OAuth2).
* **Validação de Domínio:** O backend deve bloquear qualquer tentativa de acesso que não possua e-mail finalizado em `@pgmais.com.br` ou `@ciclo.com.br`.
* **RBAC:** Inicialmente plano (sem distinção complexa de papéis), mas a estrutura do JWT e do Supabase deve ser concebida prevendo futuras segregações (ex: Diretor vs. Dev).
* **Ingestão Inicial:** É necessária a criação de um script de *Bulk Sync* para carga inicial dos chamados ativos do Jira antes de plugar a reatividade dos Webhooks em produção.

## 4. DIRETRIZES DE UX/UI (BRANDGUIDE)
O Design System deve refletir a identidade visual da PGMais, implementando suporte obrigatório a **Light Mode** e **Dark Mode** via Design Tokens (Variáveis CSS):
* [cite_start]**Cores Primárias:** Azul claro (HEX `#3559EB` / C80 M68 Y0 K0) [cite: 690, 692] [cite_start]e Azul escuro (HEX `#0120EB` / C89 M78 Y0 K0)[cite: 704, 706]. [cite_start]O azul transmite confiança, ordem e produtividade[cite: 689, 703].
* [cite_start]**Cores Secundárias:** Rosa (HEX `#FE70BD`) para modernidade e inovação [cite: 724, 727] [cite_start]e Cinza (HEX `#CCCCCC`) para equilíbrio[cite: 740, 746]. [cite_start]Nunca aplicar a marca PGMais totalmente nestas cores[cite: 736, 737].
* [cite_start]**Tipografia:** Uso exclusivo da família **Lato** (em todos os seus pesos) para a comunicação primária[cite: 1037, 1047].
* [cite_start]**Iconografia:** Ícones devem ser em *outline* (traçado) com espessura rigorosa de **6pt**[cite: 1117].
* [cite_start]**Comportamento Dark Mode:** Em fundos escuros, os ícones em *outline* devem usar preenchimento em degradê (do azul claro para o cinza) para garantir contraste[cite: 1152].
* [cite_start]**Formas Geométricas:** Uso de elipses, meias elipses e linhas retas[cite: 1175]. [cite_start]Proibido o uso de sombras (drop shadows) ou efeitos 3D nos elementos complementares[cite: 1213, 1218].
* [cite_start]**Tom de Voz:** A comunicação do dashboard (e da IA) deve ser clara, amigável, direta e segura, preferencialmente na primeira pessoa do plural ("nós somos") ou no feminino ("a PGMais")[cite: 230, 231, 233, 238].

## 5. WORKFLOW DE DESENVOLVIMENTO (AGENTES E SKILLS)
Este projeto é desenvolvido através de *Agentic Workflow* no VS Code via Claude Code, utilizando as ferramentas do ecossistema `anthropics/skills`.
* **Memória Global:** O plugin `claude-man` é o guardião deste arquivo. Qualquer decisão arquitetural nova deve ser persistida por ele.
* **Orquestração (Gstack):** Utilize as skills do `Gstack` (24 comandos, 6 skills) para alternar entre as personas de Eng Manager, Release Manager e CEO para coordenar entregas e gargalos.
* **Code Review (QA):** O agente de QA (`qa_engineer.md`) deve utilizar obrigatoriamente o plugin de Code Review que invoca **4 agentes paralelos** para inspecionar performance, manutenibilidade, testabilidade e *edge cases* em cada Pull Request/Feature.
* **Auditoria (InfoSec):** O agente de Segurança (`infosec.md`) deve utilizar a skill de **Security Guidance** para blindar webhooks, validar sanitização de inputs e verificar vazamentos na lógica do Google SSO.