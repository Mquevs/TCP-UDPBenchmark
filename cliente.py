import socket
import sys
import time
import numpy as np

IP_SERVIDOR = "127.0.0.1"  
PORTA = 8012

# Função auxiliar para evitar repetição de código.
# Realiza todos os cálculos e imprime os resultados do lado do cliente.
def analisar_resultados_cliente(protocolo, num_repeticoes, tempos, num_mensagem, tam_msg):
    total_msgs_por_rep = [num_mensagem] * num_repeticoes
    total_bytes_por_rep = [num_mensagem * tam_msg] * num_repeticoes
    tempo_total_por_rep = tempos
    vazao_por_rep = [tb / tt if tt > 0 else 0 for tb, tt in zip(total_bytes_por_rep, tempo_total_por_rep)]

    media_tempo = np.mean(tempo_total_por_rep)
    desvio_tempo = np.std(tempo_total_por_rep)
    media_vazao = np.mean(vazao_por_rep)
    desvio_vazao = np.std(vazao_por_rep)
    media_msgs = np.mean(total_msgs_por_rep)
    desvio_msgs = np.std(total_msgs_por_rep)

    total_msgs_enviadas = num_mensagem * num_repeticoes
    total_bytes_enviados = total_msgs_enviadas * tam_msg
    tempo_total_envio = np.sum(tempos)

    print(f"\n--- Resultados do CLIENTE ({protocolo.upper()}) ---")
    print(f"Total de Mensagens Enviadas: {total_msgs_enviadas}")
    print(f"Total de Bytes Enviados: {total_bytes_enviados} bytes")

    if tempo_total_envio > 0:
        vazao_bps = total_bytes_enviados / tempo_total_envio
        print(f"Vazão de Envio: {vazao_bps:.2f} bytes/s")
    
    print(f"\nEstatísticas por Repetição (Lado do Cliente):")
    print(f"Tempo Médio: {media_tempo:.6f} s | Desvio Padrão: {desvio_tempo:.6f} s")
    print(f"Vazão Média: {media_vazao:.2f} bytes/s | Desvio Padrão: {desvio_vazao:.2f} bytes/s")
    print(f"Mensagens Médias: {media_msgs:.2f} | Desvio Padrão: {desvio_msgs:.2f}")

def cliente_tcp(num_mensagem, tam_msg, num_repeticoes):
    """Executa o teste de cliente para o protocolo TCP."""
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    cliente.connect((IP_SERVIDOR, PORTA))

    mensagem = b'#' * tam_msg
    tempos_de_envio = []
    
    print(f"--- Conectado ao Servidor TCP {IP_SERVIDOR}:{PORTA} ---")
    print(f"--- Iniciando teste de ENVIO TCP ---")

    for _ in range(num_repeticoes):
        inicio_envio = time.time()
        for _ in range(num_mensagem):
            cliente.sendall(mensagem)
        fim_envio = time.time()
        tempos_de_envio.append(fim_envio - inicio_envio)

    cliente.close()
    analisar_resultados_cliente('tcp', num_repeticoes, tempos_de_envio, num_mensagem, tam_msg)

def cliente_udp(num_mensagem, tam_msg, num_repeticoes):
    """Executa o teste de cliente para o protocolo UDP."""
    cliente = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    mensagem = b'#' * tam_msg
    tempos_de_envio = []
    
    print(f"--- Enviando para o Servidor UDP {IP_SERVIDOR}:{PORTA} ---")
    print(f"--- Iniciando teste de ENVIO UDP ---")

    for _ in range(num_repeticoes):
        inicio_envio = time.time()
        for _ in range(num_mensagem):
            cliente.sendto(mensagem, (IP_SERVIDOR, PORTA))
        fim_envio = time.time()
        tempos_de_envio.append(fim_envio - inicio_envio)
        
    cliente.close()
    analisar_resultados_cliente('udp', num_repeticoes, tempos_de_envio, num_mensagem, tam_msg)

if __name__ == "__main__":
    if len(sys.argv) != 5:
        print("Uso: python cliente.py <tcp|udp> <num_msgs> <tam_msg> <num_repeticoes>")
        sys.exit(1)

    protocolo = sys.argv[1].lower()
    num_mensagem = int(sys.argv[2])
    tam_msg = int(sys.argv[3])
    num_repeticoes = int(sys.argv[4])
    
    if protocolo == "tcp":
        cliente_tcp(num_mensagem, tam_msg, num_repeticoes)
    elif protocolo == "udp":
        cliente_udp(num_mensagem, tam_msg, num_repeticoes)
    else:
        print("Protocolo inválido. Use 'tcp' ou 'udp'.")
