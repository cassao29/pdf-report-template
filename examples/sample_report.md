# Sistema de Análise de Risco

**Influence Mapping Platform**

| | |
|---|---|
| **Versão:** | 3.31.0 |
| **Data:** | Fevereiro 2026 |
| **Classificação:** | Documento Técnico para Parceiros |

---

## Sumário Executivo

O Influence Mapping implementa um sistema dual de análise de risco que combina:

1. **Análise Estrutural (Triggers)** — Padrões detectados em dados da Receita Federal
2. **Análise de Compliance** — Verificações contra listas de sanções e regulamentações

Esta abordagem híbrida permite identificar riscos tanto de natureza investigativa quanto regulatória, atendendo a diferentes perfis de usuários: jornalistas investigativos, analistas de compliance e equipes de due diligence.

---

## 1. Arquitetura do Sistema

### 1.1 Visão Geral

O sistema opera com um **Painel Unificado de Risco** que integra dois módulos principais:

| Módulo | Componente | Características |
|--------|------------|-----------------|
| **Triggers Estruturais** | calculator.py | 15 triggers configurados, dados RFB (68M empresas), clusters de endereço, operações policiais, CNAEs de risco |
| **Compliance / Sanções** | alert_engine.py | 13 regras definidas, listas OFAC/ONU/PEP, notícias negativas, padrões corporativos, sanções internacionais |

**Score Combinado:** 0 - 1000 pontos

### 1.2 Componentes Técnicos

| Componente | Arquivo | Função |
|------------|---------|--------|
| Risk Calculator | `apps/api/app/risk/calculator.py` | Calcula score baseado em triggers |
| Alert Engine | `apps/api/app/alerts/alert_engine.py` | Avalia regras de compliance |
| Cluster Detector | `apps/api/app/risk/clusters.py` | Detecta padrões de agrupamento |
| Frontend Panel | `apps/frontend/src/components/RiskAnalysisPanel.tsx` | UI unificada |

---

## 2. Sistema de Triggers (Análise Estrutural)

### 2.1 Conceito

Triggers são **indicadores de risco** detectados automaticamente a partir de padrões estruturais em dados públicos. São sinais que, isoladamente ou em conjunto, podem indicar situações que merecem investigação mais aprofundada.

### 2.2 Triggers Implementados

#### Críticos (100+ pontos)

| Trigger | Pontos | Descrição | Fonte |
|---------|--------|-----------|-------|
| `ALVO_OPERACAO` | 100 | Entidade é alvo direto de operação policial | Operações cadastradas |

#### Alto Risco (35-50 pontos)

| Trigger | Pontos | Descrição | Fonte |
|---------|--------|-----------|-------|
| `SOCIO_OPERACAO` | 50 | Sócio de empresa alvo de operação | Neo4j + Operações |
| `PEP` | 50 | Pessoa Politicamente Exposta | CGU / OSINT |
| `MULTIPLAS_PARTICIPACOES` | 45 | Sócio em >15 empresas | RFB |
| `PROCESSO_CRIMINAL` | 40 | Processo criminal ativo | OSINT |
| `CITADO_OPERACAO` | 40 | Citado em operação policial | Operações |
| `EMPRESA_INVESTIGADA` | 35 | Sócio de empresa investigada | Neo4j |
| `CITADO_ESCANDALO` | 35 | Citado em escândalo público | OSINT / News |

#### Risco Médio (15-25 pontos)

| Trigger | Pontos | Descrição | Fonte |
|---------|--------|-----------|-------|
| `CLUSTER_ENDERECO` | 25 | Mesmo endereço com >10 CNPJs | RFB + Clusters |
| `CNPJ_SUSPENSO_INAPTO` | 25 | Empresa com situação 03 ou 04 | RFB |
| `SOCIO_FALECIDO` | 20 | Sócio falecido ainda na empresa | RFB + Óbitos |
| `ALTA_ROTATIVIDADE` | 20 | Múltiplas alterações de QSA | RFB |
| `CNAE_RISCO` | 15 | CNAE em categoria de risco | RFB |

#### Risco Baixo (10 pontos)

| Trigger | Pontos | Descrição | Fonte |
|---------|--------|-----------|-------|
| `EMPRESA_BAIXADA` | 10 | Empresa encerrada (situação 01/08) | RFB |
| `CLUSTER_CONTADOR` | 10 | Mesmo contador com >6 empresas | RFB |

### 2.3 Classificação de Score

| Faixa | Nível | Cor | Interpretação |
|-------|-------|-----|---------------|
| 0 | Limpo | 🟢 Verde | Nenhum indicador de risco |
| 1-99 | Baixo | 🟡 Amarelo | Situações comuns, monitoramento básico |
| 100-299 | Médio | 🟠 Laranja | Merece atenção, verificação recomendada |
| 300-1000 | Alto | 🔴 Vermelho | Risco significativo, investigação necessária |

### 2.4 CNAEs de Risco Monitorados

| CNAE | Atividade |
|------|-----------|
| 2123-8 | Fabricação de medicamentos |
| 4771-7 | Comércio varejista de produtos farmacêuticos |
| 4773-3 | Comércio varejista de artigos médicos |
| 8630-5 | Atividades de atenção ambulatorial |
| 6491-3 | Sociedade de crédito imobiliário |
| 6492-1 | Outras atividades de crédito |
| 6499-9 | Outras atividades de serviços financeiros |
| 4512-9 | Comércio de veículos automotores |
| 4789-0 | Comércio varejista especializado |

---

## 3. Sistema de Compliance (Alertas)

### 3.1 Conceito

O sistema de alertas avalia entidades contra **regras de compliance** típicas de processos de due diligence e Know Your Customer (KYC). Foca em verificações obrigatórias para instituições reguladas.

### 3.2 Regras Implementadas

#### Críticas (600-800 pontos)

| Regra | Pontos | Categoria | Descrição |
|-------|--------|-----------|-----------|
| `OFAC_SDN_MATCH` | 800 | Sanções | Match na lista OFAC (EUA) |
| `UN_SANCTIONS_MATCH` | 700 | Sanções | Match na lista ONU |
| `OPERATION_TARGET` | 600 | Operação | Alvo de operação policial |

#### Alto Risco (250-500 pontos)

| Regra | Pontos | Categoria | Descrição |
|-------|--------|-----------|-----------|
| `MULTIPLE_SANCTIONS_SOURCES` | 500 | Sanções | Em múltiplas listas |
| `PEP_ACTIVE` | 400 | PEP | Cargo político atual |
| `PEP_RECENT` | 250 | PEP | Ex-PEP (últimos 5 anos) |
| `SHELL_COMPANY_PATTERN` | 250 | Corporativo | Padrão de empresa fachada |

#### Risco Médio (100-200 pontos)

| Regra | Pontos | Categoria | Descrição |
|-------|--------|-----------|-----------|
| `CLUSTER_HIGH_RISK` | 200 | Cluster | Membro de cluster suspeito |
| `RAPID_PARTNER_CHANGES` | 150 | Corporativo | 3+ mudanças QSA em 12 meses |
| `NEGATIVE_NEWS` | 100 | Notícias | Menções negativas na mídia |

#### Risco Baixo (20-50 pontos)

| Regra | Pontos | Categoria | Descrição |
|-------|--------|-----------|-----------|
| `SAME_ADDRESS_CLUSTER` | 50 | Cluster | Mesmo endereço >5 empresas |
| `INACTIVE_COMPANY` | 30 | Corporativo | Situação cadastral não ativa |
| `OLD_DATA` | 20 | Corporativo | Dados >2 anos sem atualização |

---

## 4. Status de Implementação

### 4.1 Funcionalidades Operacionais ✅

| Funcionalidade | Status | Cobertura |
|----------------|--------|-----------|
| Triggers RFB (situação, CNAE) | ✅ Funcional | 68M empresas |
| Clusters de endereço | ✅ Funcional | Detecção automática |
| Clusters de contador | ✅ Funcional | Detecção automática |
| Múltiplas participações | ✅ Funcional | Cálculo em tempo real |
| Operações policiais | ✅ Funcional | 9 casos cadastrados |
| UI unificada | ✅ Funcional | Tabs + score combinado |

### 4.2 Funcionalidades Parciais ⚠️

| Funcionalidade | Status | Pendência |
|----------------|--------|-----------|
| PEP (Pessoas Expostas) | ⚠️ Parcial | Depende de dados OSINT |
| Processos criminais | ⚠️ Parcial | Depende de dados OSINT |
| Notícias negativas | ⚠️ Parcial | Precisa sentiment analysis |

### 4.3 Funcionalidades Pendentes ❌

| Funcionalidade | Status | Requisito |
|----------------|--------|-----------|
| OFAC SDN | ❌ Não implementado | Integração com API OFAC |
| ONU Sanctions | ❌ Não implementado | Integração com API ONU |
| CEIS/CNEP Brasil | ❌ Não implementado | Integração com CGU |
| Sentiment Analysis | ❌ Não implementado | Modelo NLP ou API |

---

## 5. Roadmap de Integrações

### 5.1 Fontes de Dados Identificadas

#### Internacionais (Gratuitas)

| Fonte | Tipo | Formato | Atualização | URL |
|-------|------|---------|-------------|-----|
| OFAC SDN | Oficial EUA | XML, CSV | Diária | treasury.gov/ofac |
| ONU Consolidada | Oficial ONU | XML | Semanal | un.org/securitycouncil |
| OpenSanctions | Agregador | JSON | Diária | opensanctions.org |

#### Brasileiras (Oficiais)

| Fonte | Órgão | Formato | Dados | URL |
|-------|-------|---------|-------|-----|
| CEIS | CGU | JSON/API | Empresas Inidôneas | portaldatransparencia.gov.br |
| CNEP | CGU | JSON/API | Empresas Punidas | portaldatransparencia.gov.br |
| CEPIM | CGU | JSON/API | Entidades Impedidas | portaldatransparencia.gov.br |
| PEP | CGU | CSV/API | Pessoas Expostas | portaldatransparencia.gov.br |

### 5.2 Recomendação de Implementação

| Fase | Integração | Prioridade | Estimativa |
|------|------------|------------|------------|
| **Fase 1** | OpenSanctions (OFAC + ONU + EU + Brasil) | 🔴 Alta | 2-3 dias |
| **Fase 2** | CGU Portal Transparência (PEP + CEIS) | 🟠 Média | 3-4 dias |
| **Fase 3** | Sentiment Analysis | 🟡 Baixa | 5-7 dias |

---

## 6. Diferencial Competitivo

### 6.1 Triggers vs Compliance

| Aspecto | Sistema de Triggers | Sistema de Compliance |
|---------|--------------------|-----------------------|
| **Público-alvo** | Jornalistas, investigadores | Compliance officers, bancos |
| **Foco** | Padrões estruturais suspeitos | Obrigações regulatórias |
| **Dados** | RFB, operações, clusters | Listas internacionais, PEP |
| **Abordagem** | Investigativa | Preventiva |
| **Resultado** | Score de risco | Alertas de compliance |

### 6.2 Vantagens da Abordagem Unificada

1. **Visão 360°** — Combina análise investigativa e regulatória
2. **Score Único** — Facilita priorização e tomada de decisão
3. **Contexto Rico** — Triggers explicam o "porquê" do risco
4. **Escalável** — Arquitetura permite adicionar novas fontes
5. **Transparente** — Usuário entende cada componente do score

---

## 7. Métricas de Cobertura

### 7.1 Base de Dados Atual

| Métrica | Valor | Fonte |
|---------|-------|-------|
| Empresas brasileiras | 68.448.347 | RFB (Nov/2025) |
| Sócios | 26.906.090 | RFB |
| Operações cadastradas | 9 | Featured Cases |
| Conexões Neo4j | ~150M | Grafo societário |

### 7.2 Efetividade dos Triggers

| Trigger | Frequência | Notas |
|---------|------------|-------|
| EMPRESA_BAIXADA | ~30% | Comum, baixo peso (10pts) |
| MULTIPLAS_PARTICIPACOES | ~2% | Indicador forte quando >15 |
| CLUSTER_ENDERECO | ~5% | Detecta escritórios virtuais |
| CNAE_RISCO | ~8% | Setores específicos |

---

## 8. Considerações de Segurança

### 8.1 Privacidade

- Sistema não armazena dados de sanções localmente
- Consultas são feitas em tempo real via API
- Logs não incluem resultados de verificação
- Dados PEP são públicos (CGU)

### 8.2 Compliance

- Sistema é ferramenta de apoio, não decisão final
- Recomenda-se due diligence adicional para alertas críticos
- Documentação de consultas disponível para auditoria

---

## 9. Conclusão

O sistema de Análise de Risco do Influence Mapping oferece uma abordagem inovadora ao combinar análise estrutural (triggers) com verificações de compliance em uma interface unificada.

### Pontos Fortes Atuais

| Item | Status |
|------|--------|
| Cobertura completa de dados RFB (68M empresas) | ✅ |
| Detecção automática de clusters | ✅ |
| UI intuitiva com score explicável | ✅ |
| Arquitetura extensível | ✅ |

### Próximos Passos Prioritários

| Ação | Prioridade |
|------|------------|
| Integrar OpenSanctions (OFAC + ONU + Brasil) | 🎯 |
| Integrar CGU Portal Transparência (PEP + CEIS) | 🎯 |
| Implementar sentiment analysis para notícias | 🎯 |

Com essas integrações, o sistema atingirá cobertura completa das regras de compliance definidas, posicionando a plataforma como solução abrangente para análise de risco empresarial no Brasil.

---

**Documento preparado por:** Equipe Influence Mapping
**Contato:** infmap.dogfishtech.dev
**Última atualização:** Fevereiro 2026
