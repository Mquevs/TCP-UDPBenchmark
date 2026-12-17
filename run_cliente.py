# Arquivo: rodar_cliente_automatico.py
# DEVE SER EXECUTADO NA MÁQUINA CLIENTE

import subprocess
import time
import csv
import re

CONFIGURACOES_TESTE = {
    "protocolos": ["tcp", "udp"],
    "tamanhos_msg": [100, 500, 1000],
    "quantidades_msg": [100, 1000, 10000],
    "repeticoes_script": 5
}
NOME_ARQUIVO_CSV = 'resultados_cliente.csv'

def extrair_valor(texto, padrao):
    match = re.search(padrao, texto)
    return float(match.group(1)) if match else 0.0

def main():
    print("--- INICIANDO BATERIA DE TESTES NO CLIENTE ---")
    print("O IP do servidor está configurado dentro do arquivo 'cliente.py'")
    
    cabecalho = [
        "protocolo", "qtd_msg_por_rep", "tam_msg_bytes", 
        "msgs_enviadas_total", "bytes_enviados_total", "vazao_envio_total_bps",
        "tempo_medio_s", "tempo_dp_s",
        "vazao_media_bps", "vazao_dp_bps",
        "msgs_media", "msgs_dp"
    ]
    with open(NOME_ARQUIVO_CSV, 'w', newline='') as f:
        csv.writer(f).writerow(cabecalho)

    for protocolo in CONFIGURACOES_TESTE["protocolos"]:
        for tam_msg in CONFIGURACOES_TESTE["tamanhos_msg"]:
            for qtd_msg in CONFIGURACOES_TESTE["quantidades_msg"]:

                print("\n" + "="*50)
                print(f"Cenário: {protocolo.upper()} | {qtd_msg} msgs | {tam_msg} bytes")
                input("Pressione ENTER para iniciar este teste...")

                comando = [
                    "python", "cliente.py", protocolo,
                    str(qtd_msg), str(tam_msg), str(CONFIGURACOES_TESTE["repeticoes_script"])
                ]
                
                resultado_processo = subprocess.run(comando, capture_output=True, text=True)
                saida_cliente = resultado_processo.stdout

                msgs_enviadas_total = extrair_valor(saida_cliente, r"Total de Mensagens Enviadas: (\d+)")
                bytes_enviados_total = extrair_valor(saida_cliente, r"Total de Bytes Enviados: (\d+)")
                vazao_total = extrair_valor(saida_cliente, r"Vazão de Envio: ([\d\.]+)")

                tempo_medio = extrair_valor(saida_cliente, r"Tempo Médio: ([\d\.]+)")
                tempo_dp = extrair_valor(saida_cliente, r"Desvio Padrão: ([\d\.]+) s")
                vazao_media = extrair_valor(saida_cliente, r"Vazão Média: ([\d\.]+)")
                vazao_dp = extrair_valor(saida_cliente, r"Vazão Média: [\d\.]+ bytes/s \| Desvio Padrão: ([\d\.]+)")
                msgs_media = extrair_valor(saida_cliente, r"Mensagens Médias: ([\d\.]+)")
                msgs_dp = extrair_valor(saida_cliente, r"Mensagens Médias: [\d\.]+ \| Desvio Padrão: ([\d\.]+)")

                with open(NOME_ARQUIVO_CSV, 'a', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow([
                        protocolo, qtd_msg, tam_msg,
                        msgs_enviadas_total, bytes_enviados_total, vazao_total,
                        tempo_medio, tempo_dp, vazao_media, vazao_dp, msgs_media, msgs_dp
                    ])
                
                print(f"Resultados do cliente para este cenário foram salvos em '{NOME_ARQUIVO_CSV}'")

    print(f"\n--- FIM DE TODOS OS TESTES NO CLIENTE. Arquivo final: '{NOME_ARQUIVO_CSV}' ---")

if __name__ == "__main__":
    main()
