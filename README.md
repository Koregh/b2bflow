# b2bflow-messenger

Script em Python pro desafio de estágio da b2bflow: busca contatos no Supabase
e manda uma mensagem personalizada pra cada um via Z-API (WhatsApp).

## O que faz

Busca até 3 contatos numa tabela do Supabase (nome + telefone), monta a
mensagem `Olá, <nome> tudo bem com você?` pra cada um, e envia via Z-API.
Cada execução tem um `transaction_id` único nos logs, então se algo der
errado é fácil rastrear o que aconteceu.

Saída de uma execução real:

```
2026-06-16T19:43:27 INFO | transaction_id=9d2b1893-... | Starting b2bflow-messenger.
2026-06-16T19:43:27 INFO | transaction_id=9d2b1893-... | Fetching contacts from Supabase.
2026-06-16T19:43:29 INFO | transaction_id=9d2b1893-... | Found 1 contact(s).
2026-06-16T19:43:29 INFO | transaction_id=9d2b1893-... | Sending message to Maria Silva (5511999990001).
2026-06-16T19:43:29 INFO | transaction_id=9d2b1893-... | Message sent successfully to Maria Silva.
2026-06-16T19:43:29 INFO | transaction_id=9d2b1893-... | Execution complete. sent=1 failed=0 skipped=0
```

## Antes de rodar

Usei Python 3.12. Se você tiver Python 3.14 instalado, cuidado: ainda não
tem wheel pré-compilado do pydantic-core pra essa versão, e o pip vai tentar
compilar via Rust, o que provavelmente vai falhar se você não tiver o Visual
C++ Build Tools instalado (no Windows). Eu mesmo bati nesse problema, então
recomendo usar 3.12 mesmo pra não perder tempo com isso.

Também precisa de:
- Conta no Supabase (plano free resolve)
- Conta na Z-API (plano free resolve)

## Como rodar

### 1. Clona e instala as dependências

```bash
git clone https://github.com/Koregh/b2bflow.git
cd b2bflow

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configura o .env

```bash
cp .env.example .env
```

Abre o `.env` e preenche com suas credenciais:

| Variável | Onde achar |
|---|---|
| `SUPABASE_URL` | Supabase → Project Settings → API |
| `SUPABASE_KEY` | Supabase → Project Settings → API → anon key |
| `SUPABASE_TABLE` | Nome da tabela (padrão: `contacts`) |
| `ZAPI_INSTANCE_ID` | Painel da Z-API → sua instância |
| `ZAPI_TOKEN` | Painel da Z-API → sua instância |
| `ZAPI_CLIENT_TOKEN` | Painel da Z-API → sua instância |

O `.env` não vai pro git (tá no `.gitignore`). Só o `.env.example` mesmo,
sem valor nenhum real.

### 3. Cria a tabela no Supabase

```sql
create table contacts (
  id    uuid primary key default gen_random_uuid(),
  name  text not null,
  phone text not null
);

insert into contacts (name, phone) values
  ('Maria Silva',  '5511999990001'),
  ('João Santos',  '5511999990002'),
  ('Ana Oliveira', '5511999990003');
```

O `phone` aceita qualquer formato comum, a sanitização é automática:

| Você cadastra | Fica salvo como |
|---|---|
| `(11) 99999-0001` | `5511999990001` |
| `5511999990001` | `5511999990001` |
| `+5511999990001` | `5511999990001` |

### 4. Roda

```bash
python main.py
```

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

## Estrutura

```
.
├── main.py                        # monta tudo e roda
├── src/
│   ├── clients/
│   │   ├── supabase_client.py     # busca os contatos
│   │   └── zapi_client.py         # manda a mensagem (com retry)
│   ├── core/
│   │   ├── config.py              # lê e valida as env vars
│   │   ├── lock.py                # trava pra não rodar 2x ao mesmo tempo
│   │   ├── logger.py              # log com transaction_id
│   │   └── transaction.py         # gera o id da execução
│   ├── models/
│   │   ├── contact.py             # modelo do contato + sanitização do telefone
│   │   └── message_template.py    # monta o texto da mensagem
│   └── services/
│       └── contact_service.py     # o fluxo todo: busca → envia → loga
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── requirements-dev.txt
```

## Por que separei assim

Dava pra fazer tudo num arquivo só, mas separar `clients` (acesso a API
externa), `services` (o fluxo) e `models` (validação) deixa cada parte
testável sem precisar bater no Supabase ou na Z-API de verdade nos testes,
uso `Protocol` pra isso, então os fakes nos testes só precisam ter os
métodos certos, sem herdar nada.

Algumas escolhas que valem explicação rápida (parte é decisão pro desafio
específico, parte é só o jeito que eu costumo programar no dia a dia):

- Se falta variável no `.env`, o programa já avisa todas de uma vez no início,
  em vez de quebrar no meio.
- Retry só em erro de rede ou 5xx da Z-API (com backoff). Erro 4xx não
  re-tenta, porque é problema na requisição, não vai resolver tentando de novo.
- O lock de arquivo (`.b2bflow.lock`) é só pra evitar rodar duas vezes ao
  mesmo tempo, não precisa de Redis nem nada mais robusto pra esse escopo.
- Idempotência (não mandar duplicado) é só um set em memória durante a
  execução. De novo, escopo pequeno (no máximo 3 contatos por vez), não
  justifica complicar.

Os comentários e docstrings estão em inglês por hábito. Costumo desenvolver projetos utilizando inglês para nomes, comentários e documentação, então mantive esse padrão também neste projeto.


## O que não fiz por estar fora do escopo

Rodar de forma assíncrona pra mandar tudo em paralelo, agendar execução
automática, testes de integração contra um projeto Supabase real de teste,
e outros padrões de engenharia de software que fariam sentido num projeto
maior (cache, fila de mensagens, observabilidade externa) mas que aqui
seriam over-engineering pro escopo do desafio.