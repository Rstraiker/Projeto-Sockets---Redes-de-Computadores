# Projeto de Redes

Servidor de Nomes (TCP + threads) + serviço CALC (TCP) + serviço TEXT (UDP) + cliente.

## Como rodar (um terminal para cada, nesta ordem)

```
make run-naming   # ou: py -3 naming_server.py
make run-tcp
make run-udp
make run-client
```

Sem `make` (Windows/PowerShell): use `py -3 ...` nos comandos acima. O alvo `make run-all` sobe tudo em background e só funciona em shells estilo Unix (Git Bash/WSL).

Nesta máquina o launcher correto é `py -3` (`python` aponta para o stub da Microsoft Store).

## Protocolo de texto

- Texto simples, codificação UTF-8. Campos separados por um espaço.
- Cada mensagem é uma linha terminada em `\n`.
- **Servidor de Nomes (TCP):** uma conexão por requisição. Envia a linha, recebe a resposta e fecha.
- **Serviço CALC (TCP):** uma conexão por requisição, mesmo esquema.
- **Serviço TEXT (UDP):** um datagrama por requisição e um datagrama por resposta. Cada datagrama tem a linha com `\n`.

### Servidor de Nomes

| Requisição | Resposta |
|---|---|
| `REGISTER <SERVICO> <IP> <PORTA>\n` | `OK\n` ou `ERROR <motivo>\n` |
| `LOOKUP <SERVICO>\n` | `FOUND <IP> <PORTA>\n` ou `NOT_FOUND\n` |

### Serviços de aplicação

| Serviço | Transporte | Porta | Requisição | Resposta |
|---|---|---|---|---|
| CALC | TCP | 6000 | `ADD a b`, `SUB a b`, `MUL a b`, `DIV a b` | `<resultado>\n` ou `ERROR <motivo>\n` |
| TEXT | UDP | 7000 | `UPPER <texto>`, `LOWER <texto>` (o texto pode ter espaços) | `<texto>\n` ou `ERROR <motivo>\n` |

`ERROR` é usado para formato inválido, operação desconhecida, operando não numérico, divisão por zero e serviço já registrado.

### Exemplos

```
C -> N: REGISTER CALC 127.0.0.1 6000\n     N -> C: OK\n
C -> N: LOOKUP CALC\n                      N -> C: FOUND 127.0.0.1 6000\n
C -> N: LOOKUP XYZ\n                       N -> C: NOT_FOUND\n
C -> CALC: ADD 10 20\n                     CALC -> C: 30\n
C -> TEXT: UPPER ola mundo\n               TEXT -> C: OLA MUNDO\n
```

## Portas

| Componente | Porta |
|---|---|
| naming_server | 5000 (TCP) |
| CALC (tcp_server) | 6000 (TCP) |
| TEXT (udp_server) | 7000 (UDP) |

## Checagem rápida

Com os servidores no ar, ou sozinho (sobe e derruba subprocessos):

```
py -3 test_smoke.py
```
