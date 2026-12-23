# 04 — Guidelines de Arquitetura MVC (Fase 3)

Padrão alvo para APIs backend. Em uma API JSON, a **View** é a camada de apresentação: definição de rotas + serialização da resposta (JSON). Os nomes de pastas se adaptam à stack, mas as responsabilidades são fixas.

## Estrutura alvo (adapte à stack)

```
<projeto>/
├── <entry point>                 # composition root (app.py / src/app.js)
└── src/                          # (ou raiz do pacote, conforme convenção)
    ├── config/                   # settings: lê env vars, defaults seguros
    ├── database/                 # conexão, criação de schema, seed
    ├── models/                   # entidades + acesso a dados (queries)
    ├── controllers/              # fluxo da requisição, regras de negócio
    ├── views/ (routes/)          # mapeamento URL→controller, serialização
    ├── middlewares/              # error handler, auth, logging
    └── utils/ (validators, constants)
```

Python/Flask: `config/settings.py`, `database/connection.py`, `models/*.py`, `controllers/*.py`, `views/*_routes.py` (Blueprints), `middlewares/error_handler.py`, `app.py` com `create_app()`.
Node/Express: `src/config/index.js`, `src/database/index.js`, `src/models/*.js`, `src/controllers/*.js`, `src/routes/*.js`, `src/middlewares/errorHandler.js`, `src/app.js`.

## Responsabilidades por camada

### Config
- Única fonte de configuração. Lê **variáveis de ambiente** com defaults seguros para dev; nenhum segredo literal.
- Exporta: porta, debug, URL/arquivo do banco, chaves, CORS origins, constantes de negócio (limiares, listas válidas).

### Models (Model)
- Representam entidades e **encapsulam todo acesso a dados** (queries parametrizadas/ORM).
- Retornam objetos/dicionários de domínio; não conhecem HTTP (`request`, `res`, status codes).
- Serialização (`to_dict`/`toJSON`) fica aqui e é reutilizada (sem payload montado à mão).
- Regras **intrínsecas da entidade** (ex.: `is_overdue()`, `check_password()`) podem viver no model.
- Operações multi-etapa usam transação.

### Controllers (Controller)
- Orquestram o caso de uso: recebem dados já extraídos da requisição, validam, chamam models/services, aplicam regras de negócio, decidem o resultado.
- Contêm a **lógica de negócio** (cálculo de total/desconto, transição de status, regras de estoque). Se a regra for grande/reutilizável, extraia para `services/` chamado pelo controller.
- Não montam SQL, não conhecem detalhes de conexão e não chamam a conexão nem o ORM diretamente, mesmo quando a recebem por injeção: pedem a operação ao model.
- Lançam exceções de domínio (`NotFoundError`, `ValidationError`) em vez de montar respostas de erro repetidas; o error handler centralizado converte em HTTP.
- Dependências (db, serviços) recebidas por injeção (parâmetro/construtor/factory). Models e controllers nunca importam o módulo de conexão; só o composition root o faz.

### Views / Routes (View)
- Declaram **URL + método HTTP → função do controller**. Extraem dados do request (body, params, query) e devolvem a resposta serializada com o status code.
- Sem regra de negócio, sem acesso a dados.
- Agrupadas por recurso (Blueprints/Routers).

### Middlewares / Error handling
- Handler central de erros: mapeia exceções de domínio → status + JSON padronizado; erro inesperado → 500 genérico (sem `str(e)` ao cliente; detalhe vai para o log).
- Autenticação/autorização aplicadas como middleware/decorator (rotas admin).

### Entry point (Composition Root)
- Cria o app, carrega config, inicializa banco, registra rotas e middlewares. Nenhuma regra de negócio. É o único lugar que "monta" dependências.

## Regras de dependência (direção única)

`views/routes → controllers → models → database/config`

- Camadas internas **nunca** importam camadas externas (model não importa controller; controller não importa route).
- `config` não depende de ninguém.
- Utils/validators/constants podem ser usados por qualquer camada.

## Checklist de aceitação da Fase 3

- [ ] Estrutura de diretórios segue o padrão acima (adaptada à stack)
- [ ] Config extraída para módulo (sem segredo literal; env vars)
- [ ] Models abstraem os dados (queries parametrizadas, sem SQL em controller/route)
- [ ] Routes só mapeiam URL → controller
- [ ] Controllers concentram o fluxo e as regras de negócio
- [ ] Error handling centralizado
- [ ] Toda rota tem nível de acesso definido, inclusive as de leitura (PB-18)
- [ ] Entry point claro (composition root)
- [ ] App inicia sem erros; endpoints originais respondem como antes

## Adaptação para projetos já parcialmente organizados

- Se já existem `models/` e `routes/`: **mantenha-os**; crie `controllers/` (e `services/` se faltar) e **mova** a lógica das rotas para lá; rotas passam a delegar.
- Se existe `services/`, use-o em vez de duplicar; conecte-o às rotas/controllers.
- Consolide `utils/` espalhado: validações → `validators`, constantes → `constants`/`config`.
- Não renomeie/mova o que já cumpre o papel só por estética.
