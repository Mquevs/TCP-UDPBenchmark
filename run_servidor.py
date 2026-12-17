# Arquivo: rodar_servidor_automatico.py
# DEVE SER EXECUTADO NA MÁQUINA SERVIDORA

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
NOME_ARQUIVO_CSV = 'resultados_servidor.csv'

def extrair_valor(texto, padrao):
    match = re.search(padrao, texto)
    return float(match.group(1)) if match else 0.0

def main():
    print("--- INICIANDO BATERIA DE TESTES NO SERVIDOR ---")
    
    cabecalho = [
        "protocolo", "qtd_msg_esperada_rep", "tam_msg_bytes", 
        "msgs_recebidas_total", "bytes_recebidos_total", "vazao_receb_total_bps",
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
                print(f"Aguardando cliente para o teste: {protocolo.upper()} | {qtd_msg} msgs | {tam_msg} bytes")
                print("="*50)

                comando = [
                    "python", "servidor.py", protocolo,
                    str(qtd_msg), str(tam_msg), str(CONFIGURACOES_TESTE["repeticoes_script"])
                ]
                
                # Executa o servidor e captura a saída
                resultado_processo = subprocess.run(comando, capture_output=True, text=True)
                saida_servidor = resultado_processo.stdout
                
                msgs_recebidas_total = extrair_valor(saida_servidor, r"Total de Mensagens Recebidas: (\d+)")
                bytes_recebidos_total = extrair_valor(saida_servidor, r"Total de Bytes Recebidos: (\d+)")
                vazao_total = extrair_valor(saida_servidor, r"Vazão de Recebimento: ([\d\.]+)")

                # Se não recebeu nenhuma mensagem, não registra no CSV e repete
                if msgs_recebidas_total == 0:
                    print("⚠ Nenhuma mensagem recebida! Verifique se o cliente está rodando.")
                    input("Pressione ENTER para tentar novamente este cenário...")
                    # volta para repetir o mesmo teste
                    qtd_msg += 0  # só para clareza, não altera nada
                    continue

                tempo_medio = extrair_valor(saida_servidor, r"Tempo Médio: ([\d\.]+)")
                tempo_dp = extrair_valor(saida_servidor, r"Desvio Padrão: ([\d\.]+) s")
                vazao_media = extrair_valor(saida_servidor, r"Vazão Média: ([\d\.]+)")
                vazao_dp = extrair_valor(saida_servidor, r"Vazão Média: [\d\.]+ bytes/s \| Desvio Padrão: ([\d\.]+)")
                msgs_media = extrair_valor(saida_servidor, r"Mensagens Médias: ([\d\.]+)")
                msgs_dp = extrair_valor(saida_servidor, r"Mensagens Médias: [\d\.]+ \| Desvio Padrão: ([\d\.]+)")

                # Salva no CSV apenas se houve comunicação
                with open(NOME_ARQUIVO_CSV, 'a', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow([
                        protocolo, qtd_msg, tam_msg,
                        msgs_recebidas_total, bytes_recebidos_total, vazao_total,
                        tempo_medio, tempo_dp, vazao_media, vazao_dp, msgs_media, msgs_dp
                    ])
                
                print(f"Resultados do servidor para este cenário foram salvos em '{NOME_ARQUIVO_CSV}'")
                time.sleep(1)

    print(f"\n--- FIM DE TODOS OS TESTES NO SERVIDOR. Arquivo final: '{NOME_ARQUIVO_CSV}' ---")

if __name__ == "__main__":
    main()
