import socket
import time

# Configuração do servidor
HOST = "0.0.0.0" 
PORTA = 10000

# Lista de itens a serem leiloados
ITENS = [
    ("RTX 4090", 5000),
    ("PlayStation 5", 2500),
    ("Notebook Gamer", 4000),
    ("iPhone 17", 6000),
    ("Drone DJI", 3500),
    ("Monitor 34 Ultrawide", 2200),
    ("Nintendo Switch 2", 2800),
    ("MacBook Air M5", 7000),
    ("Smart TV 75", 4500),
    ("Meta Quest 4", 3000)
]

# Estruturas de dados para rastrear estado
clientes = {}    
pontuacao = {}     

# Cria socket UDP e o vincula à porta especificada
server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server.bind((HOST, PORTA))

print(f"Servidor iniciado na porta {PORTA}")

# Envia mensagem para todos os clientes conectados
def broadcast(mensagem):
    for endereco in clientes:
        try:
            server.sendto(mensagem.encode(), endereco)
        except Exception as e:
            print(f"Erro ao enviar para {endereco}: {e}")

# Aguarda os jogadores antes de iniciar a partida
def aguardar_jogadores():
    server.settimeout(None)
    print("Aguardando 2 jogadores...")
    
    while len(clientes) < 2:
        try:
            # Recebe mensagem de LOGIN de novo cliente
            dados, endereco = server.recvfrom(1024)
            mensagem = dados.decode().strip()
            
            if mensagem.startswith("LOGIN|"):
                nick = mensagem.split("|")[1]
                if nick in clientes.values():
                    server.sendto(
                    "ERRO|Nickname já utilizado".encode(), endereco)
                    continue
                
                # Evita duplicação de cliente do mesmo endereco
                if endereco not in clientes:
                    clientes[endereco] = nick
                    pontuacao[nick] = 0
                    
                    # Confirma conexão para o cliente
                    server.sendto(
                        f"ACEITO|Bem-vindo {nick}".encode(),
                        endereco
                    )
                    print(f"{nick} conectado ({endereco})")

        except Exception as e:
            print(f"Erro ao receber jogador: {e}")

    # Todos os jogadores conectados, inicia a partida
    print("Jogadores conectados.")
    broadcast("INFO|Partida iniciando...")

def executar_leilao(item, lance_inicial):
    maior_lance = lance_inicial
    vencedor = None
    
    # Notifica todos os clientes sobre o novo item
    broadcast(
        f"ITEM|{item}|{lance_inicial}"
    )
    print("\n" + "=" * 50)
    print(f"LEILÃO: {item}")
    print(f"LANCE INICIAL: R$ {lance_inicial}")
    print("=" * 50)

    # Leilão dura 15 segundos ou até que o tempo se reinicie após novo lance
    tempo_final = time.time() + 15
    server.settimeout(1)  

    while time.time() < tempo_final:
        try:
            dados, endereco = server.recvfrom(1024)
            if endereco not in clientes:
                continue
            
            mensagem = dados.decode().strip()
            
            # Processa lances recebidos
            if mensagem.startswith("LANCE|"):
                try:
                    # Extrai valor do lance
                    valor = int(
                        mensagem.split("|")[1]
                    )

                except ValueError:
                    # Lance com formato inválido
                    server.sendto(
                        "ERRO|Lance inválido".encode(),
                        endereco
                    )
                    continue

                nick = clientes[endereco]

                # Valida se o lance é maior que o anterior
                if valor > maior_lance:
                    maior_lance = valor
                    vencedor = nick
                    tempo_final = time.time() + 10 
                    print(
                        f"Novo lance: {nick} -> R$ {valor}"
                    )
                    
                    # Notifica todos os clientes sobre novo lance
                    broadcast(
                        f"NOVO_LANCE|{nick}|{valor}|10"
                    )
                else:
                    server.sendto(
                        f"ERRO|Lance deve ser maior que R$ {maior_lance}".encode(),
                        endereco
                    )

        except socket.timeout:
            pass
        except Exception as e:
            print(f"Erro no leilão: {e}")

    # Finaliza leilão do item
    if vencedor:
        pontuacao[vencedor] += 1
        broadcast(
            f"VENCEDOR|{vencedor}|{maior_lance}"
        )
        print(
            f"Vencedor: {vencedor} -> R$ {maior_lance}"
        )

    else:
        # Nenhum lance recebido durante o leilão
        broadcast(
            "SEM_LANCES|Nenhum lance recebido"
        )
        print("Nenhum lance recebido")
    
    # Aguarda 3 segundos antes de começar próximo leilão
    broadcast("INFO|Próximo item em 3 segundos...")
    time.sleep(3)


# Exibe ranking final aos clientes
def mostrar_ranking():
    ranking = "\n=== RANKING FINAL ===\n"
    print(ranking)
    for nick, pontos in pontuacao.items():
        linha = f"{nick}: {pontos} item(ns)"
        print(linha)
        ranking += linha + "\n"
    broadcast(ranking)


# Limpa estado do servidor para nova partida
def reiniciar_partida():
    pontuacao.clear()
    for nick in clientes.values():
        pontuacao[nick] = 0
    server.settimeout(None)
    print("\nNova partida iniciada.")
    broadcast(
        "INFO|Nova partida iniciando..."
    )


aguardar_jogadores() 
while True:
    try:
        for item, lance in ITENS:        
            executar_leilao(item, lance)
        mostrar_ranking()                
        broadcast("FIM_JOGO")            
        reiniciar_partida()              

    except KeyboardInterrupt:
        print("\nServidor encerrado pelo usuário.")
        break

    except Exception as e:
        print(
        f"\nErro inesperado: {e}"
    )
    broadcast("INFO|Servidor reiniciando partida...")
    reiniciar_partida()