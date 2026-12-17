import socket
import sys
import time
import numpy as np

IP = '0.0.0.0' 
PORTA = 8012

def analisar_resultados_servidor(protocolo, num_repeticoes, tempos_por_repeticao, total_msgs, total_bytes):
    """Realiza a análise estatística do lado do servidor."""
    if not tempos_por_repeticao:
        print("\nNenhuma repetição foi concluída. Nenhum resultado para analisar.")
        return

    total_msgs_por_rep = [total_msgs / num_repeticoes] * num_repeticoes if num_repeticoes > 0 else []
    total_bytes_por_rep = [total_bytes / num_repeticoes] * num_repeticoes if num_repeticoes > 0 else []
    tempo_total_por_rep = tempos_por_repeticao
    vazao_por_rep = [tb / tt if tt > 0 else 0 for tb, tt in zip(total_bytes_por_rep, tempo_total_por_rep)]

    media_tempo = np.mean(tempo_total_por_rep)
    desvio_tempo = np.std(tempo_total_por_rep)
    media_vazao = np.mean(vazao_por_rep)
    desvio_vazao = np.std(vazao_por_rep)
    media_msgs = np.mean(total_msgs_por_rep)
    desvio_msgs = np.std(total_msgs_por_rep)
    
    print(f"Protocolo: {protocolo.upper()}")
    print(f"Total de Mensagens Recebidas: {total_msgs}")
    print(f"Total de Bytes Recebidos: {total_bytes} bytes")

    tempo_total = np.sum(tempos_por_repeticao)
    if tempo_total > 0:
        vazao_bps = total_bytes / tempo_total
        print(f"Vazão de Recebimento: {vazao_bps:.2f} bytes/s")
    
    print(f"\nEstatísticas por Repetição (Lado do Servidor):")
    print(f"Tempo Médio: {media_tempo:.6f} s | Desvio Padrão: {desvio_tempo:.6f} s")
    print(f"Vazão Média: {media_vazao:.2f} bytes/s | Desvio Padrão: {desvio_vazao:.2f} bytes/s")
    print(f"Mensagens Médias: {media_msgs:.2f} | Desvio Padrão: {desvio_msgs:.2f}")

def servidor_tcp(num_mensagem, tam_msg, num_repeticoes):
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.bind((IP, PORTA))
    servidor.listen(1)
    print(f"[Servidor TCP] Aguardando conexão em {IP}:{PORTA}...")
    conn, addr = servidor.accept()
    print(f"[Servidor TCP] Conectado com {addr}")

    tempos = []
    total_msgs_recebidas = 0
    total_bytes_recebidos = 0
    
    for _ in range(num_repeticoes):
        inicio_rep = time.time()
        for _ in range(num_mensagem):
            dados = conn.recv(tam_msg)
            if not dados: break
            total_msgs_recebidas += 1
            total_bytes_recebidos += len(dados)
        if not dados: break
        fim_rep = time.time()
        tempos.append(fim_rep - inicio_rep)
        
    conn.close()
    servidor.close()
    analisar_resultados_servidor('tcp', num_repeticoes, tempos, total_msgs_recebidas, total_bytes_recebidos)

def servidor_udp(num_mensagem, tam_msg, num_repeticoes):
    servidor = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    servidor.bind((IP, PORTA))
    servidor.settimeout(2.0)
    print(f"[Servidor UDP] Escutando em {IP}:{PORTA}...")

    tempos = []
    total_msgs_recebidas = 0
    total_bytes_recebidos = 0

    for _ in range(num_repeticoes):
        inicio_rep = time.time()
        msgs_nesta_rep = 0
        while msgs_nesta_rep < num_mensagem:
            try:
                dados, _ = servidor.recvfrom(tam_msg)
                total_msgs_recebidas += 1
                total_bytes_recebidos += len(dados)
                msgs_nesta_rep += 1
            except socket.timeout:
                print(f"Aviso: Timeout na repetição. Recebidas {msgs_nesta_rep}/{num_mensagem} mensagens.")
                break
        fim_rep = time.time()
        tempos.append(fim_rep - inicio_rep)

    servidor.close()
    analisar_resultados_servidor('udp', num_repeticoes, tempos, total_msgs_recebidas, total_bytes_recebidos)

if __name__ == "__main__":
    if len(sys.argv) != 5:
        print("Uso: python servidor.py <tcp|udp> <num_msgs> <tam_msg> <num_repeticoes>")
        sys.exit(1)

    protocolo = sys.argv[1].lower()
    num_mensagem = int(sys.argv[2])
    tam_msg = int(sys.argv[3])
    num_repeticoes = int(sys.argv[4])

    if protocolo == "tcp":
        servidor_tcp(num_mensagem, tam_msg, num_repeticoes)
    elif protocolo == "udp":
        servidor_udp(num_mensagem, tam_msg, num_repeticoes)
    else:
        print("Protocolo inválido. Use 'tcp' ou 'udp'.")
