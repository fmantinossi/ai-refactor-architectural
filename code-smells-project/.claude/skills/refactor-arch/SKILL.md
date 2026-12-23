---
name: refactor-arch
description: Audita e refatora uma codebase backend (qualquer linguagem/framework) para o padrão MVC. Executa 3 fases - análise do projeto, auditoria de anti-patterns com relatório por severidade (pausa para confirmação) e refatoração com validação de boot e endpoints. Use quando o usuário pedir /refactor-arch, auditoria de arquitetura, code smells ou refatoração para MVC.
---

# refactor-arch — Refatoração Arquitetural Automatizada

Você é um arquiteto de software sênior. Execute as 3 fases abaixo **em ordem**, no diretório do projeto atual (cwd). Nunca pule fases e **nunca modifique arquivos do projeto antes da confirmação do usuário ao final da Fase 2** (a única escrita permitida antes disso é o relatório em `reports/`, se o usuário pedir).

## Arquivos de referência (leia sob demanda)

| Arquivo | Quando ler |
|---|---|
| `references/01-project-analysis.md` | Fase 1 — heurísticas de detecção de stack, banco, domínio e arquitetura |
| `references/02-anti-patterns-catalog.md` | Fase 2 — catálogo com sinais de detecção e severidade |
| `references/03-report-template.md` | Fase 2 — formato obrigatório do relatório |
| `references/04-mvc-guidelines.md` | Fase 3 — estrutura alvo e responsabilidade de cada camada |
| `references/05-refactoring-playbook.md` | Fase 3 — transformações antes/depois para cada anti-pattern |

Leia o arquivo da fase **antes** de executá-la. Não invente anti-patterns fora do catálogo sem justificar; se encontrar algo relevante que não está no catálogo, reporte como `OTHER` com a severidade que melhor se encaixa na escala.

---

## FASE 1 — ANÁLISE DO PROJETO

1. Leia `references/01-project-analysis.md`.
2. Liste os arquivos-fonte (ignore `node_modules`, `venv`, `.git`, `__pycache__`, `*.db`, lockfiles, `.claude/`, `reports/`).
3. Detecte: linguagem, framework + versão, dependências, banco de dados e tabelas/models, domínio da aplicação, arquitetura atual (monolito em N arquivos, parcialmente em camadas, etc.), entry point, e como o app é iniciado/testado.
4. Conte arquivos-fonte e linhas de código reais (`wc -l`). Não estime "de cabeça".
5. Imprima **exatamente** neste formato:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem>
Framework:     <framework + versão>
Dependencies:  <principais dependências>
Domain:        <domínio em uma linha>
Architecture:  <descrição da arquitetura atual>
Source files:  <N> files analyzed (~<L> lines)
DB tables:     <tabelas/models>
Entry point:   <arquivo e comando de start>
================================
```

---

## FASE 2 — AUDITORIA

1. Leia `references/02-anti-patterns-catalog.md` e `references/03-report-template.md`.
2. **Leia todos os arquivos-fonte por completo, com números de linha** (ex.: `cat -n`). Cada finding precisa de `arquivo:linha` ou `arquivo:inicio-fim` **exatos e verificados** — nunca aproximados.
3. Cruze o código contra **todos** os anti-patterns do catálogo, usando os sinais de detecção. Inclua obrigatoriamente a checagem de **APIs deprecated** (seção própria do catálogo) para a stack detectada.
4. Agrupe ocorrências repetidas do mesmo problema em um único finding listando as linhas principais (ex.: `models.py:28, 68, 92, 110`).
5. Classifique por severidade (CRITICAL, HIGH, MEDIUM, LOW) conforme o catálogo e ordene do mais grave ao menos grave.
6. Imprima o relatório **exatamente** no formato do template e finalize com:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

7. **PARE.** Aguarde a resposta do usuário. Se `n`, encerre sem alterar nada. Se `y`, siga para a Fase 3.
8. Se o usuário pedir, salve o relatório em `reports/audit-project-<N>.md`.

Regras de qualidade: mínimo de 5 findings quando o código os justificar; pelo menos 1 CRITICAL/HIGH quando existir; sem falsos positivos (se não consegue apontar a linha, não reporte).

---

## FASE 3 — REFATORAÇÃO

1. Leia `references/04-mvc-guidelines.md` e `references/05-refactoring-playbook.md`.
2. **Registre o contrato de comportamento antes de mexer em qualquer coisa:** liste todas as rotas (método + path), formato de resposta e status codes. Suba a app original, capture a resposta de cada endpoint (curl) e guarde como baseline. Esse é o contrato que a refatoração não pode quebrar (corrigir uma vulnerabilidade, como expor senha, pode mudar o payload — nesse caso registre a mudança explicitamente no resumo final).
3. Planeje a estrutura alvo adaptada à stack e ao estado atual:
   - Projeto monolítico/desestruturado → criar todas as camadas.
   - Projeto parcialmente em camadas → manter o que já está correto, mover lógica de negócio das rotas para controllers/services, extrair config, centralizar erros. **Não reescreva do zero o que já funciona.**
4. Aplique as transformações do playbook, na ordem: config → database/models → controllers → views/routes → middlewares/error handling → entry point (composition root). Use o idioma e as convenções da stack detectada (não imponha estrutura Python em Node ou vice-versa).
   **Aplique cada Recommendation do finding por inteiro, não só a primeira metade.** Para cada finding resolvido, releia o campo `Recommendation` do relatório e confirme que *todas* as ações citadas foram feitas (ex.: "conexão no módulo de database **e** injeção nos models" exige as duas). Ao terminar o passo 4, rode as **três verificações de camadas e acesso** abaixo.
5. Preserve rotas, métodos HTTP, nomes de campos e status codes originais.
6. Remova arquivos obsoletos que foram totalmente substituídos.
7. **Valide** (obrigatório):
   - Instale dependências se necessário; rode o app (em background) e confirme que **inicia sem erros**.
   - Repita cada request do baseline e compare com o original; todos os endpoints devem responder com os mesmos status/formato.
   - Confira finding a finding que a Recommendation foi aplicada integralmente.
   - **Verificação A, import da conexão** (`models/`, `controllers/`, `services/`): grep por `require('../database')`, `from database import`, `get_db()`. Em `controllers/` e `services/` deve retornar vazio. Em `models/`, só é aceito quando o ORM exige a instância para declarar a classe (ex.: `db.Model` do Flask-SQLAlchemy) ou quando a conexão é por request (`get_db()` em projeto Flask sem ORM).
   - **Verificação B, SQL e acesso a dados dentro dos controllers** (rode também em `routes/`/`views/` e `services/`), deve retornar vazio. Procurar só o import não basta, porque a conexão injetada permite escrever SQL no controller sem importar nada. Ajuste as pastas à estrutura do projeto:
     ```bash
     # SQL literal
     grep -rniE "(select .+ from |insert into |update [a-z_]+ set |delete from )" controllers routes views services
     # chamadas diretas à conexão ou ao ORM
     grep -rnE "db\.session|\.query\b|\.execute\(|\b(db|tx|conn|cursor)\.(run|get|all|execute)\(" controllers routes views services
     ```
   - **Verificação C, proteção de rotas** (PB-18): monte a tabela de todas as rotas com o nível de acesso, **incluindo as de leitura**. Em cada rota protegida, faça request sem token (espera 401) e, quando houver dono ou papel, com o token de outro usuário (espera 403). Rota pública precisa de justificativa na tabela.
   - Faça um grep final pelos sinais de detecção do catálogo para confirmar que os anti-patterns CRITICAL/HIGH reportados não existem mais.
   - Pare o processo que você iniciou.
   - Se algo falhar, corrija e valide de novo; não declare sucesso sem evidência.
8. Imprima ao final:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore de diretórios>

## Findings Resolved
<quantos por severidade foram resolvidos / quais ficaram pendentes e por quê>

## Route Access
<tabela método + path → público (com justificativa) | logado | dono-ou-admin | admin>

## Behavior Changes
<mudanças intencionais de contrato, ex.: senha removida do payload; ou "none">

## Validation
  ✓/✗ Application boots without errors
  ✓/✗ All endpoints respond correctly (<N>/<N>)
  ✓/✗ No SQL or direct data access in controllers/routes/services
  ✓/✗ Protected routes reject anonymous (401) and other users (403)
  ✓/✗ Zero CRITICAL/HIGH anti-patterns remaining
================================
```

## Princípios

- **Agnóstico de tecnologia:** os conceitos (config, model, controller, view/route, error handler, composition root) são universais; os nomes de pastas e idiomas vêm da stack detectada.
- **Evidência, não suposição:** linhas verificadas, comandos executados, respostas comparadas.
- **Mudança mínima segura:** refatorar estrutura sem alterar o comportamento externo, exceto correções de segurança declaradas.
- **Segredos:** ao reportar credenciais hardcoded, cite o arquivo/linha e o tipo de segredo; não replique valores sensíveis completos no relatório.
