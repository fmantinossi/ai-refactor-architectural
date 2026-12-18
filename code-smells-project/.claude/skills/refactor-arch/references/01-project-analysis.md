# 01 — Heurísticas de Análise de Projeto (Fase 1)

Objetivo: descobrir stack, banco, domínio e arquitetura **a partir de evidências no código**, sem assumir a tecnologia.

## 1. Detecção de linguagem

| Evidência | Linguagem |
|---|---|
| `*.py`, `requirements.txt`, `pyproject.toml`, `Pipfile` | Python |
| `*.js`/`*.mjs`/`*.cjs`, `package.json` | JavaScript (Node.js) |
| `*.ts`, `tsconfig.json` | TypeScript |
| `*.java`, `pom.xml`, `build.gradle` | Java |
| `*.cs`, `*.csproj` | C# / .NET |
| `*.go`, `go.mod` | Go |
| `*.rb`, `Gemfile` | Ruby |
| `*.php`, `composer.json` | PHP |

Conte arquivos por extensão: `find . -type f \( -name "*.py" -o -name "*.js" ... \) -not -path "*/node_modules/*" -not -path "*/.git/*" -not -path "*/venv/*"`. A linguagem predominante vence.

## 2. Detecção de framework e versão

Leia o manifesto de dependências (versão exata) **e** confirme pelos imports no código.

| Import / dependência | Framework |
|---|---|
| `from flask import`, `flask==` | Flask |
| `from fastapi import`, `fastapi` | FastAPI |
| `django`, `manage.py`, `settings.py` | Django |
| `require('express')`, `"express"` | Express |
| `@nestjs/` | NestJS |
| `org.springframework` | Spring Boot |
| `gin-gonic/gin` | Gin (Go) |
| `Rails`, `config/routes.rb` | Rails |

Dependências auxiliares relevantes: ORM (`flask_sqlalchemy`, `sqlalchemy`, `sequelize`, `typeorm`, `prisma`), CORS, validação (`marshmallow`, `pydantic`, `joi`, `zod`), auth (`jwt`, `passport`, `bcrypt`).

## 3. Detecção de banco de dados

- Strings de conexão: `sqlite:///`, `sqlite3.connect`, `new sqlite3.Database`, `postgres://`, `mysql://`, `mongodb://`, `createConnection`.
- Arquivos `.db`/`.sqlite` no projeto; `:memory:` indica banco em memória (dados perdidos ao reiniciar).
- Tabelas: procure `CREATE TABLE`, classes que herdam de `db.Model`/`Model`, `@Entity`, `Schema(`. Liste os nomes.
- Acesso: SQL cru (`cursor.execute`, `db.run/get/all`) vs ORM (`Model.query`, `session.`).

## 4. Detecção de domínio

Derive do vocabulário: nomes de rotas, tabelas, modelos e funções (`produtos/pedidos/usuarios` → e-commerce; `tasks/categories` → gerenciador de tarefas; `courses/enrollments/payments` → LMS com checkout). Descreva em uma linha com as entidades principais.

## 5. Mapeamento de arquitetura atual

Responda objetivamente:

1. **Entry point:** qual arquivo cria o app e sobe o servidor (`app.run`, `app.listen`, `main`).
2. **Camadas existentes:** há pastas/arquivos separados para models, routes/views, controllers, services, utils, config?
3. **Onde ficam:** rotas, regras de negócio, acesso a dados, validação, configuração, tratamento de erro.
4. **Classificação** (use uma):
   - *Monolítica sem camadas:* tudo (rotas + SQL + regras) em 1–4 arquivos.
   - *Camadas misturadas:* arquivos separados por nome mas com responsabilidades vazando (ex.: `models.py` com regra de negócio, controller com SQL).
   - *Parcialmente em camadas:* já existe `models/routes/services/utils`, mas rotas contêm lógica de negócio/queries, config hardcoded etc.
   - *Em camadas:* separação real; reporte só melhorias pontuais.
5. **Estado global:** variáveis de módulo mutáveis (conexão de banco, cache, contadores).

## 6. Como iniciar e testar

Descubra: comando de start (`python app.py`, `npm start`), porta, variáveis necessárias, se precisa de seed, e a lista de endpoints (leia as rotas). Se houver `README.md`, `api.http` ou testes, use-os como contrato de comportamento.

## 7. Métricas

- `Source files`: apenas código-fonte (sem lockfile, db, docs, `.claude/`).
- `Lines`: soma de `wc -l` dos arquivos-fonte. Use números reais.
