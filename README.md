# PayFlow API

API REST para criar, consultar e listar pagamentos via Pix, integrada ao ambiente de testes (sandbox) da **Pagsmile**.

Projeto desenvolvido para o desafio técnico de **Desenvolvedor Back-end Júnior**.

Uma API funcional com integração de pagamentos em ambiente de testes, demonstrando as habilidades de organização, segurança e resolução de problemas.

---

## Sumário

- [Objetivo](#objetivo)
- [Tecnologias e arquitetura](#tecnologias-e-arquitetura)
- [Instalação e execução local](#instalação-e-execução-local)
- [Variáveis de ambiente](#variáveis-de-ambiente)
- [Integração de pagamentos](#integração-de-pagamentos)
- [Endpoints](#endpoints)
- [Documentação Swagger / OpenAPI](#documentação-swagger--openapi)
- [Testes](#testes)
- [Segurança](#segurança)
- [Limitações e evoluções](#limitações-e-evoluções)
- [Uso de inteligência artificial](#uso-de-inteligência-artificial)
- [Referências](#referências)
- [API hospedada](#api-hospedada)

---

## Objetivo

Simular o backend de uma loja de produtos digitais: o cliente solicita um pagamento, a API registra a transação, pede a cobrança Pix à Pagsmile e devolve o código Pix (copia e cola). O status pode ser consultado a qualquer momento.

## Tecnologias e arquitetura

**Tecnologias:** Python 3.10, FastAPI, SQLAlchemy com SQLite, Pydantic, httpx (biblioteca do Python para fazer requisições HTTP) e pytest.

**Arquitetura em camadas:** `router → service → gateway (Pagsmile)`. O gateway é injetado como dependência, o que permite trocá-lo por um falso nos testes.

```
app/
├── core/       # configurações lidas do .env
├── db/         # conexão com o banco e modelo Payment
├── schemas/    # contratos e validações
├── routers/    # endpoints HTTP
├── services/   # regras de negócio
└── gateways/   # integração com a Pagsmile
tests/          # testes automatizados
```

## Instalação e execução local

**Pré-requisitos:** Python 3.10 ou superior e Git.

```bash
git clone https://github.com/Ssteixeira/desafio_tecnico-backend-pagamentos.git
cd desafio_tecnico-backend-pagamentos

python -m venv .venv
# Windows (PowerShell):  .venv\Scripts\Activate.ps1
# Linux / macOS:         source .venv/bin/activate

python -m pip install -r requirements.txt

# Windows (PowerShell):  Copy-Item .env.example .env
# Linux / macOS:         cp .env.example .env
# Edite o .env e preencha PAGSMILE_APP_ID e PAGSMILE_TOKEN

python -m uvicorn app.main:app --reload
```

A API ficará disponível em `http://127.0.0.1:8000`.

**Banco de dados:** SQLite. O arquivo `app.db` e a tabela `payments` são criados automaticamente na primeira execução, sem configuração adicional. Após editar o `.env`, reinicie a API.

## Variáveis de ambiente

As configurações ficam no `.env`, que **não é versionado**. O modelo, sem segredos, está em `.env.example`.

| Variável | Descrição |
|---|---|
| `APP_NAME`, `APP_ENV`, `DEBUG` | Nome, ambiente e modo de depuração |
| `DATABASE_URL` | Endereço do banco (padrão: `sqlite:///./app.db`) |
| `PAGSMILE_BASE_URL` | Endereço do sandbox (`https://gateway-test.pagsmile.com`) |
| `PAGSMILE_APP_ID` | Identificador do app na Pagsmile |
| `PAGSMILE_TOKEN` | Token de autorização (Base64 de `app_id:security_key`) |
| `PAGSMILE_NOTIFY_URL` | URL de notificação exigida pela Pagsmile |
| `PAGSMILE_TIMEOUT` | Tempo máximo, em segundos, de espera pela Pagsmile |

As credenciais de teste são públicas e estão na documentação da Pagsmile ([docs.pagsmile.com](https://docs.pagsmile.com/), seção *Payin → Brazil → Pix*). Copie-as para o `.env`, nunca para o `.env.example`.

## Integração de pagamentos

**Integração escolhida: Pagsmile (sandbox), método Pix.**

**Documentação utilizada:** [Pagsmile Docs](https://docs.pagsmile.com/), seção *Payin → Brazil → Pix* (endpoint `POST /trade/pay`).

**Fluxo de criação de um pagamento:**

1. `POST /payments` valida os dados (CPF, e-mail, valor entre 0,10 e 50.000 BRL) e grava o pagamento como `PENDING`.
2. A API chama `POST /trade/pay` na Pagsmile, usando o `id` do pagamento como `out_trade_no`.
3. **Sucesso:** status `PROCESSING`, com o código Pix salvo e devolvido (HTTP 201).
4. **Falha:** status `FAILED`, com o motivo em `failure_reason`. A API responde `504` se o gateway não responder a tempo, ou `502` nos demais erros do gateway.

**Estados:** `PENDING` → `PROCESSING` → `PAID` ou `FAILED`. O `PAID` depende de webhook, que não foi implementado nesta entrega.

## Endpoints

| Método | Rota | Descrição | Respostas |
|---|---|---|---|
| `POST` | `/payments` | Cria um pagamento via Pix | `201`, `422`, `502`, `504` |
| `GET` | `/payments` | Lista pagamentos (filtro `status`, paginação `limit` e `offset`) | `200`, `422` |
| `GET` | `/payments/{id}` | Consulta um pagamento pelo id | `200`, `404` |

Exemplo de corpo para `POST /payments`:

```json
{
  "description": "E-book Python",
  "amount": "49.90",
  "customer_name": "Maria Silva",
  "customer_email": "maria@exemplo.com",
  "customer_document": "111.444.777-35"
}
```

## Documentação Swagger / OpenAPI

Com a API em execução, acesse:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **Contrato OpenAPI (JSON):** http://127.0.0.1:8000/openapi.json

Para testar: abra `POST /payments` → **Try it out** → **Execute**, copie o `id` da resposta e use em `GET /payments/{payment_id}`.

## Testes

```bash
python -m pytest -q
```

São 8 testes, com banco em memória e um **gateway falso** (não chamam a Pagsmile). Cobrem: criação com sucesso, CPF e valor inválidos, consulta existente e inexistente, falha do gateway (502), tempo esgotado (504) e listagem com filtro.

## Segurança

- Credenciais em variáveis de ambiente; o `.env` não é versionado.
- Validação dos dados de entrada (CPF com dígitos verificadores, e-mail e valor).
- Erros do gateway tratados sem expor detalhes internos nem o token.

## Limitações e evoluções

Esta versão não tem webhook, autenticação, Docker nem deploy. Evoluções possíveis: webhook com idempotência, autenticação por API key e Docker Compose.

## Uso de inteligência artificial

- **Ferramentas utilizadas:**
  - **Claude (Anthropic):** planejamento, orientação.
  - **GitHub Copilot (VS Code):** sugestões de autocompletar durante a escrita do código e tirar dúvidas.
- **Etapas em que foram empregadas:**
  - Planejamento do escopo e da arquitetura do projeto.
  - Escolha da integração e leitura da documentação da Pagsmile.
  - Geração inicial do código de configuração.
- **Finalidade:** acelerar a estruturação do projeto e apoiar a leitura da documentação da integração.
- **Revisão, validação e testes:** testei manualmente os endpoints no Swagger.

## Referências

- [Pagsmile Docs](https://docs.pagsmile.com/): API de pagamentos e credenciais do sandbox.
- [FastAPI](https://fastapi.tiangolo.com/): framework web e documentação OpenAPI/Swagger.
- [SQLAlchemy](https://docs.sqlalchemy.org/): ORM para acesso ao banco.
- [Pydantic](https://docs.pydantic.dev/): validação dos dados.
- [read.me](https://readme.so/): ajudou na criação do README.

## API hospedada

Não há deploy. A API é executada localmente, conforme as instruções acima.