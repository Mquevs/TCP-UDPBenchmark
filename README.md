# Teste de Desempenho TCP vs UDP

Mede tempo, vazão e quantidade de mensagens de comunicação cliente-servidor usando sockets TCP e UDP em Python.

## Configuração

Em `cliente.py`, ajuste `IP_SERVIDOR` para o IP da máquina servidora (padrão: `127.0.0.1`). A porta é `8012`.

## Execução manual

```bash
# Servidor
python servidor.py <tcp|udp> <num_msgs> <tam_msg> <num_repeticoes>

# Cliente
python cliente.py <tcp|udp> <num_msgs> <tam_msg> <num_repeticoes>
```

Exemplo: `python servidor.py tcp 1000 500 5` e, em seguida, `python cliente.py tcp 1000 500 5`.

## Execução automática

Cobre todos os cenários: TCP e UDP, mensagens de 100, 500 e 1000 bytes, em quantidades de 100, 1000 e 10000, com 5 repetições cada.

1. Na máquina servidora: `python run_servidor.py`
2. Na máquina cliente: `python run_cliente.py` 

## Resultados

Gerados em CSV, com total de mensagens e bytes, vazão (bytes/s) e média e desvio padrão de tempo, vazão e mensagens:

- `resultados_cliente.csv`
- `resultados_servidor.csv`
