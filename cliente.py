import socket
import threading

# Configuração da conexão com o servidor
HOST = input("IP do servidor: ")
PORTA = 10000

# Cria socket UDP 
cliente = socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM
)

nickname = input("Nickname: ")

# Envia mensagem de LOGIN para o servidor para registrar o cliente
cliente.sendto(
    f"LOGIN|{nickname}".encode(),
    (HOST, PORTA)
)

def receber_mensagens():
    while True:
        try:
            # Recebe dados do servidor (até 4096 bytes)
            dados, _ = cliente.recvfrom(4096)
            mensagem = dados.decode()
            
            # Processa mensagens 
            partes = mensagem.split("|")
            tipo = partes[0]

            #Confirmação de login do servidor
            if tipo == "ACEITO":
                print("\n" + "=" * 40)
                print(partes[1])
                print("=" * 40)
            #Mensagens informativas do servidor
            elif tipo == "INFO":
                print("\n" + partes[1])
            
            #Novo item disponível para leilão
            elif tipo == "ITEM":
                print("\n==============================")
                print("NOVO ITEM")
                print(f"Produto: {partes[1]}")
                print(f"Lance inicial: R$ {partes[2]}")
                print("==============================")

            #Notifica quando outro jogador fez um lance
            elif tipo == "NOVO_LANCE":
                print(
                    f"\nNovo lance de {partes[1]}: "
                    f"R$ {partes[2]}"
                )
                print(
                    f"Tempo reiniciado para {partes[3]} segundos"
                )

            #Anuncia o vencedor do leilão de um item
            elif tipo == "VENCEDOR":
                print("\n" + "*" * 35)
                print("LEILÃO ENCERRADO")
                print("*" * 35)

                print(
                    f"Vencedor: {partes[1]}"
                )

                print(
                    f"Valor final: R$ {partes[2]}"
                )

            #Nenhum jogador fez lance neste item
            elif tipo == "SEM_LANCES":
                print("\nNenhum lance recebido.")
            
            #Mensagem de erro do servidor (ex: lance inválido)
            elif tipo == "ERRO":
                print(
                    f"\n[ERRO] {partes[1]}"
                )
            
            #Placar final mostrando itens vencidos por cada jogador
            elif tipo == "RANKING":
                    print("\n" + "=" * 40)
                    print(mensagem)
                    print("=" * 40)

            elif tipo == "FIM_JOGO":
                print(
                    "\nPartida encerrada."
                )
                print(
                    "Aguardando nova partida..."
                )

            else:
                print("\n" + mensagem)

        except:
            break

# Cria thread para receber mensagens
thread = threading.Thread(
    target=receber_mensagens,
    daemon=True
)

# Inicia thread de recebimento
thread.start()
print("\nDigite seus lances (ou 'sair' para desconectar).")

while True:
    try:
        entrada = input()
        if entrada.lower() == "sair":
            break
        valor = int(entrada)
        cliente.sendto(
            f"LANCE|{valor}".encode(),
            (HOST, PORTA)
        )

    except ValueError:
        print("Digite apenas números.")

cliente.close()