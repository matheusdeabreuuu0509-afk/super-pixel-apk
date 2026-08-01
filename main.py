import pygame
import sys
import math
import os

# 1. Inicialização
pygame.init()
pygame.mixer.init()

info_tela = pygame.display.Info()
LARGURA = info_tela.current_w
ALTURA = info_tela.current_h

tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.FULLSCREEN)
pygame.display.set_caption(" Super Pixel - Campanha Definitiva")

# Cores
AZUL_CEU = (100, 180, 255)
VERDE = (30, 180, 30)
MARROM = (139, 69, 19)
VERMELHO = (220, 40, 40)
ROXO_ATIRADOR = (80, 20, 120)
ROXO_GUERREIRO = (160, 60, 220)
COR_BOSS = (255, 50, 50)
AMARELO = (255, 220, 0)
CINZA_ESC = (60, 60, 60)
BRANCO = (255, 255, 255)
PRATA_ESPADA = (220, 220, 240)
PRETO = (10, 10, 15)
VERDE_NEON = (50, 255, 100)
LARANJA_TIRO = (255, 120, 0)
COR_BAU = (180, 100, 30)
COR_LASER = (0, 255, 255)
COR_FOGO = (255, 140, 0)
COR_BAZUCA = (50, 50, 50)

clock = pygame.time.Clock()

# --- CARREGAR IMAGEM DO PERSONAGEM (COM CORREÇÃO DE TRANSPARÊNCIA) ---
img_player = None
try:
    if os.path.exists("player.png"):
        # convert_alpha() garante que o fundo transparente do PNG funcione perfeitamente
        img_carregada = pygame.image.load("player.png").convert_alpha()
        img_player = pygame.transform.scale(img_carregada, (50, 50))
        print("Imagem player.png carregada e ajustada com sucesso!")
    else:
        print("Aviso: player.png não encontrado. Usando bloco vermelho.")
except Exception as e:
    print(f"Erro ao carregar imagem: {e}")

# --- CARREGAR MÚSICA ---
NOME_MUSICA = "apalonbeats-roblox-minecraft-fortnite-video-game-music-560404.mp3"

def carregar_musica_usuario():
    arquivo_encontrado = None
    if os.path.exists(NOME_MUSICA):
        arquivo_encontrado = NOME_MUSICA
    elif os.path.exists("musica.mp3"):
        arquivo_encontrado = "musica.mp3"

    if arquivo_encontrado:
        try:
            pygame.mixer.music.load(arquivo_encontrado)
            pygame.mixer.music.set_volume(0.4)
            pygame.mixer.music.play(loops=-1)
        except Exception as e:
            print(f"Erro ao tocar música: {e}")

carregar_musica_usuario()

# --- SOM ---
def criar_efeito_sonoro(freq_inicial, freq_final, duracao_ms):
    try:
        sample_rate = 22050
        n_samples = int(sample_rate * (duracao_ms / 1000.0))
        buf = bytearray()
        for i in range(n_samples):
            t = float(i) / sample_rate
            freq = freq_inicial + (freq_final - freq_inicial) * (i / n_samples)
            val = int(127.0 + 127.0 * math.sin(2.0 * math.pi * freq * t))
            buf.append(max(0, min(255, val)))
        return pygame.mixer.Sound(buffer=bytes(buf))
    except:
        return None

som_espada = criar_efeito_sonoro(1200, 300, 100)
som_tiro = criar_efeito_sonoro(500, 150, 90)
som_pulo = criar_efeito_sonoro(200, 600, 120)
som_hit = criar_efeito_sonoro(150, 50, 100)
som_laser = criar_efeito_sonoro(800, 200, 120)
som_bazuca = criar_efeito_sonoro(300, 80, 200)

def tocar_som(som):
    if som:
        som.play()

# --- CONTROLADOR DE ESTADOS ---
estado_jogo = "JOGANDO"
fase_atual = 1
MAX_FASES = 9
tempo_transicao = 0

inventario_armas = ["Espada"]
arma_selecionada_idx = 0

def carregar_fase(fase):
    global plataformas, bandeira, bau, player, inimigos, tiros_guiados, tiros_especiais, vel_y, pulo, ataque_espada
    tiros_guiados = []
    tiros_especiais = []
    inimigos = []
    vel_y = 0
    pulo = False
    ataque_espada = {"ativo": False, "tempo": 0, "rect": pygame.Rect(0, 0, 0, 0)}
    
    player.x = 50
    player.y = ALTURA - 250

    if fase == 1:
        plataformas = [
            pygame.Rect(0, ALTURA - 80, 450, 80),
            pygame.Rect(520, ALTURA - 180, 200, 30),
            pygame.Rect(800, ALTURA - 280, 220, 30),
            pygame.Rect(1100, ALTURA - 150, 250, 150)
        ]
        inimigos = [
            {"rect": pygame.Rect(560, ALTURA - 230, 45, 45), "spawn_x": 560, "spawn_y": ALTURA - 230, "hp": 35, "vel_y": 0, "no_chao": False, "tipo": "guerreiro", "alerta": False},
            {"rect": pygame.Rect(1150, ALTURA - 210, 45, 45), "spawn_x": 1150, "spawn_y": ALTURA - 210, "hp": 30, "vel_y": 0, "no_chao": False, "tipo": "atirador", "alerta": False}
        ]
        bandeira = pygame.Rect(1280, ALTURA - 230, 30, 80)
        bau = {"rect": pygame.Rect(900, ALTURA - 330, 40, 40), "aberto": False}

    elif fase == 2:
        plataformas = [
            pygame.Rect(0, ALTURA - 80, 300, 80),
            pygame.Rect(380, ALTURA - 200, 150, 30),
            pygame.Rect(600, ALTURA - 310, 150, 30),
            pygame.Rect(820, ALTURA - 200, 150, 30),
            pygame.Rect(1050, ALTURA - 100, 300, 100)
        ]
        inimigos = [
            {"rect": pygame.Rect(620, ALTURA - 360, 45, 45), "spawn_x": 620, "spawn_y": ALTURA - 360, "hp": 40, "vel_y": 0, "no_chao": False, "tipo": "atirador", "alerta": False},
            {"rect": pygame.Rect(1100, ALTURA - 160, 45, 45), "spawn_x": 1100, "spawn_y": ALTURA - 160, "hp": 45, "vel_y": 0, "no_chao": False, "tipo": "guerreiro", "alerta": False}
        ]
        bandeira = pygame.Rect(1260, ALTURA - 180, 30, 80)
        bau = {"rect": pygame.Rect(880, ALTURA - 250, 40, 40), "aberto": False}

    elif fase == 3:
        plataformas = [
            pygame.Rect(0, ALTURA - 80, 250, 80),
            pygame.Rect(300, ALTURA - 160, 120, 30),
            pygame.Rect(480, ALTURA - 250, 120, 30),
            pygame.Rect(660, ALTURA - 340, 120, 30),
            pygame.Rect(850, ALTURA - 230, 150, 30),
            pygame.Rect(1080, ALTURA - 120, 250, 120)
        ]
        inimigos = [
            {"rect": pygame.Rect(500, ALTURA - 300, 45, 45), "spawn_x": 500, "spawn_y": ALTURA - 300, "hp": 45, "vel_y": 0, "no_chao": False, "tipo": "guerreiro", "alerta": False},
            {"rect": pygame.Rect(900, ALTURA - 280, 45, 45), "spawn_x": 900, "spawn_y": ALTURA - 280, "hp": 40, "vel_y": 0, "no_chao": False, "tipo": "atirador", "alerta": False}
        ]
        bandeira = pygame.Rect(1220, ALTURA - 200, 30, 80)
        bau = {"rect": pygame.Rect(700, ALTURA - 390, 40, 40), "aberto": False}

    elif fase == 4:
        plataformas = [
            pygame.Rect(0, ALTURA - 80, 350, 80),
            pygame.Rect(420, ALTURA - 220, 180, 30),
            pygame.Rect(680, ALTURA - 350, 180, 30),
            pygame.Rect(950, ALTURA - 180, 250, 180)
        ]
        inimigos = [
            {"rect": pygame.Rect(450, ALTURA - 270, 45, 45), "spawn_x": 450, "spawn_y": ALTURA - 270, "hp": 50, "vel_y": 0, "no_chao": False, "tipo": "atirador", "alerta": False},
            {"rect": pygame.Rect(720, ALTURA - 400, 45, 45), "spawn_x": 720, "spawn_y": ALTURA - 400, "hp": 50, "vel_y": 0, "no_chao": False, "tipo": "guerreiro", "alerta": False}
        ]
        bandeira = pygame.Rect(1100, ALTURA - 260, 30, 80)
        bau = {"rect": pygame.Rect(1020, ALTURA - 230, 40, 40), "aberto": False}

    elif fase == 5:
        plataformas = [
            pygame.Rect(0, ALTURA - 80, 200, 80),
            pygame.Rect(260, ALTURA - 150, 100, 30),
            pygame.Rect(420, ALTURA - 230, 100, 30),
            pygame.Rect(580, ALTURA - 320, 100, 30),
            pygame.Rect(740, ALTURA - 230, 100, 30),
            pygame.Rect(900, ALTURA - 150, 100, 30),
            pygame.Rect(1080, ALTURA - 100, 250, 100)
        ]
        inimigos = [
            {"rect": pygame.Rect(600, ALTURA - 370, 45, 45), "spawn_x": 600, "spawn_y": ALTURA - 370, "hp": 55, "vel_y": 0, "no_chao": False, "tipo": "guerreiro", "alerta": False},
            {"rect": pygame.Rect(1120, ALTURA - 160, 45, 45), "spawn_x": 1120, "spawn_y": ALTURA - 160, "hp": 50, "vel_y": 0, "no_chao": False, "tipo": "atirador", "alerta": False}
        ]
        bandeira = pygame.Rect(1250, ALTURA - 180, 30, 80)
        bau = {"rect": pygame.Rect(780, ALTURA - 280, 40, 40), "aberto": False}

    elif fase == 6:
        plataformas = [
            pygame.Rect(0, ALTURA - 80, 400, 80),
            pygame.Rect(480, ALTURA - 190, 160, 30),
            pygame.Rect(720, ALTURA - 290, 160, 30),
            pygame.Rect(960, ALTURA - 140, 300, 140)
        ]
        inimigos = [
            {"rect": pygame.Rect(520, ALTURA - 240, 45, 45), "spawn_x": 520, "spawn_y": ALTURA - 240, "hp": 60, "vel_y": 0, "no_chao": False, "tipo": "atirador", "alerta": False},
            {"rect": pygame.Rect(780, ALTURA - 340, 45, 45), "spawn_x": 780, "spawn_y": ALTURA - 340, "hp": 60, "vel_y": 0, "no_chao": False, "tipo": "guerreiro", "alerta": False}
        ]
        bandeira = pygame.Rect(1180, ALTURA - 220, 30, 80)
        bau = {"rect": pygame.Rect(1020, ALTURA - 190, 40, 40), "aberto": False}

    elif fase == 7:
        plataformas = [
            pygame.Rect(0, ALTURA - 80, 250, 80),
            pygame.Rect(320, ALTURA - 160, 130, 30),
            pygame.Rect(510, ALTURA - 270, 130, 30),
            pygame.Rect(710, ALTURA - 380, 130, 30),
            pygame.Rect(920, ALTURA - 240, 150, 30),
            pygame.Rect(1140, ALTURA - 100, 200, 100)
        ]
        inimigos = [
            {"rect": pygame.Rect(540, ALTURA - 320, 45, 45), "spawn_x": 540, "spawn_y": ALTURA - 320, "hp": 65, "vel_y": 0, "no_chao": False, "tipo": "guerreiro", "alerta": False},
            {"rect": pygame.Rect(750, ALTURA - 430, 45, 45), "spawn_x": 750, "spawn_y": ALTURA - 430, "hp": 65, "vel_y": 0, "no_chao": False, "tipo": "atirador", "alerta": False}
        ]
        bandeira = pygame.Rect(1250, ALTURA - 180, 30, 80)
        bau = {"rect": pygame.Rect(950, ALTURA - 290, 40, 40), "aberto": False}

    elif fase == 8:
        plataformas = [
            pygame.Rect(0, ALTURA - 80, 300, 80),
            pygame.Rect(380, ALTURA - 210, 200, 30),
            pygame.Rect(680, ALTURA - 330, 200, 30),
            pygame.Rect(980, ALTURA - 160, 280, 160)
        ]
        inimigos = [
            {"rect": pygame.Rect(420, ALTURA - 260, 45, 45), "spawn_x": 420, "spawn_y": ALTURA - 260, "hp": 70, "vel_y": 0, "no_chao": False, "tipo": "atirador", "alerta": False},
            {"rect": pygame.Rect(720, ALTURA - 380, 45, 45), "spawn_x": 720, "spawn_y": ALTURA - 380, "hp": 70, "vel_y": 0, "no_chao": False, "tipo": "guerreiro", "alerta": False},
            {"rect": pygame.Rect(1050, ALTURA - 210, 45, 45), "spawn_x": 1050, "spawn_y": ALTURA - 210, "hp": 75, "vel_y": 0, "no_chao": False, "tipo": "guerreiro", "alerta": False}
        ]
        bandeira = pygame.Rect(1180, ALTURA - 240, 30, 80)
        bau = {"rect": pygame.Rect(1100, ALTURA - 210, 40, 40), "aberto": False}

    elif fase == 9:
        plataformas = [
            pygame.Rect(0, ALTURA - 80, LARGURA, 80),
            pygame.Rect(250, ALTURA - 220, 200, 30),
            pygame.Rect(750, ALTURA - 220, 200, 30)
        ]
        inimigos = [
            {
                "rect": pygame.Rect(900, ALTURA - 260, 75, 75), 
                "spawn_x": 900, "spawn_y": ALTURA - 260, 
                "hp": 350, "hp_max": 350, "vel_y": 0, "no_chao": False, 
                "tipo": "boss", "alerta": True
            }
        ]
        bandeira = pygame.Rect(LARGURA - 100, ALTURA - 180, 30, 80)
        bau = {"rect": pygame.Rect(150, ALTURA - 120, 40, 40), "aberto": True}

def reiniciar_jogo():
    global vida_player, pontos, estado_jogo, fase_atual, inventario_armas, arma_selecionada_idx
    vida_player = 100
    pontos = 0
    inventario_armas = ["Espada"]
    arma_selecionada_idx = 0
    estado_jogo = "JOGANDO"
    fase_atual = 1
    carregar_fase(fase_atual)

vida_player = 100
pontos = 0
tiros_especiais = []

player = pygame.Rect(50, ALTURA - 250, 45, 45)
velocidade = 8
olhando_para = "direita"

vel_y = 0
gravidade = 0.9
forca_pulo = -16
pulo = False

tamanho_btn = 120
espaco = 15
recuo_direita = 340 
altura_botoes = ALTURA - 140

btn_esq = pygame.Rect(20, altura_botoes, tamanho_btn, tamanho_btn)
btn_dir = pygame.Rect(20 + tamanho_btn + espaco, altura_botoes, tamanho_btn, tamanho_btn)

btn_pulo = pygame.Rect(LARGURA - 220, altura_botoes - 110, tamanho_btn, tamanho_btn)
btn_ataque = pygame.Rect(LARGURA - 220, altura_botoes, tamanho_btn, tamanho_btn)
btn_trocar = pygame.Rect(LARGURA - 345, altura_botoes + 30, 100, 80)

fonte = pygame.font.SysFont("monospace", 30, bold=True)
fonte_pixel = pygame.font.SysFont("monospace", 65, bold=True)
fonte_gigante = pygame.font.SysFont("monospace", 80, bold=True)

ataque_pressionado = False
troca_pressionada = False
carregar_fase(fase_atual)

toques_ativos = {}

def tomar_dano(dano):
    global vida_player, estado_jogo
    vida_player -= dano
    tocar_som(som_hit)
    if vida_player <= 0:
        vida_player = 0
        estado_jogo = "GAME_OVER"

rodando = True
while rodando:
    clock.tick(60)
    
    mover_esq = False
    mover_dir = False
    atacar = False
    tentar_pulo = False
    tentar_trocar = False

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
        
        elif evento.type == pygame.FINGERDOWN or evento.type == pygame.FINGERMOTION:
            px = int(evento.x * LARGURA)
            py = int(evento.y * ALTURA)
            toques_ativos[evento.finger_id] = (px, py)
            
        elif evento.type == pygame.FINGERUP:
            if evento.finger_id in toques_ativos:
                del toques_ativos[evento.finger_id]

        elif evento.type == pygame.MOUSEBUTTONDOWN or evento.type == pygame.MOUSEMOTION:
            if pygame.mouse.get_pressed()[0]:
                toques_ativos[-1] = pygame.mouse.get_pos()
        elif evento.type == pygame.MOUSEBUTTONUP:
            if -1 in toques_ativos:
                del toques_ativos[-1]

    if estado_jogo == "TRANSICAO_FASE":
        tempo_transicao += 1
        tela.fill(PRETO)
        pygame.draw.rect(tela, VERDE_NEON, (30, 30, LARGURA - 60, ALTURA - 60), 8)
        
        txt_fase = fonte_gigante.render(f"--- FASE {fase_atual} ---" if fase_atual < 9 else "--- BATALHA FINAL ---", True, VERDE_NEON if fase_atual < 9 else VERMELHO)
        txt_sub = fonte_pixel.render("PREPARE-SE!", True, AMARELO)
        
        tela.blit(txt_fase, (LARGURA // 2 - txt_fase.get_width() // 2, ALTURA // 2 - 80))
        tela.blit(txt_sub, (LARGURA // 2 - txt_sub.get_width() // 2, ALTURA // 2 + 30))
        
        pygame.display.flip()
        if tempo_transicao > 120:
            estado_jogo = "JOGANDO"
            carregar_fase(fase_atual)
        continue

    if estado_jogo in ["GAME_OVER", "VITORIA"]:
        if len(toques_ativos) > 0:
            reiniciar_jogo()
            toques_ativos.clear()

        tela.fill(PRETO)
        pygame.draw.rect(tela, BRANCO, (20, 20, LARGURA - 40, ALTURA - 40), 6)

        if estado_jogo == "GAME_OVER":
            txt_titulo = fonte_gigante.render("GAME OVER", True, VERMELHO)
            txt_pontos = fonte_pixel.render(f"Pontos: {pontos}", True, BRANCO)
        else:
            txt_titulo = fonte_gigante.render("VOCÊ ZEROU O JOGO! 🏆", True, VERDE_NEON)
            txt_pontos = fonte_pixel.render(f"PONTUACAO FINAL: {pontos}", True, AMARELO)

        txt_recomecar = fonte.render("Toque em qualquer lugar para reiniciar", True, BRANCO)

        tela.blit(txt_titulo, (LARGURA // 2 - txt_titulo.get_width() // 2, ALTURA // 2 - 100))
        tela.blit(txt_pontos, (LARGURA // 2 - txt_pontos.get_width() // 2, ALTURA // 2 + 10))
        tela.blit(txt_recomecar, (LARGURA // 2 - txt_recomecar.get_width() // 2, ALTURA // 2 + 100))

        pygame.display.flip()
        continue

    for finger_id, pos in toques_ativos.items():
        if btn_esq.collidepoint(pos):
            mover_esq = True
            olhando_para = "esquerda"
        if btn_dir.collidepoint(pos):
            mover_dir = True
            olhando_para = "direita"
        if btn_pulo.collidepoint(pos):
            tentar_pulo = True
        if btn_ataque.collidepoint(pos):
            atacar = True
        if btn_trocar.collidepoint(pos):
            tentar_trocar = True

    if mover_esq:
        player.x -= velocidade
    if mover_dir:
        player.x += velocidade

    if tentar_pulo and not pulo:
        vel_y = forca_pulo
        pulo = True
        tocar_som(som_pulo)

    if tentar_trocar:
        if not troca_pressionada:
            troca_pressionada = True
            arma_selecionada_idx = (arma_selecionada_idx + 1) % len(inventario_armas)
    else:
        troca_pressionada = False

    arma_atual = inventario_armas[arma_selecionada_idx]
    if atacar:
        if not ataque_pressionado:
            ataque_pressionado = True
            dir_tiro = 1 if olhando_para == "direita" else -1

            if arma_atual == "Espada":
                tocar_som(som_espada)
                rect_corte = pygame.Rect(player.right if dir_tiro == 1 else player.left - 60, player.y - 10, 60, player.height + 20)
                ataque_espada = {"ativo": True, "tempo": 10, "rect": rect_corte}
                for ini in inimigos[:]:
                    if rect_corte.colliderect(ini["rect"]):
                        dano = 60 if ini["tipo"] == "boss" else 25
                        ini["hp"] -= dano
                        tocar_som(som_hit)
                        if ini["hp"] <= 0:
                            inimigos.remove(ini)
                            pontos += 150 if ini["tipo"] == "boss" else 20

            elif arma_atual == "Laser":
                tocar_som(som_laser)
                laser_rect = pygame.Rect(player.centerx, player.centery, 25, 8)
                tiros_especiais.append({"rect": laser_rect, "dir": dir_tiro, "tipo": "laser"})

            elif arma_atual == "Fogo":
                tocar_som(som_tiro)
                fogo_rect = pygame.Rect(player.centerx, player.centery, 20, 12)
                tiros_especiais.append({"rect": fogo_rect, "dir": dir_tiro, "tipo": "fogo"})

            elif arma_atual == "Bazuca":
                tocar_som(som_bazuca)
                bazuca_rect = pygame.Rect(player.centerx, player.centery, 18, 18)
                tiros_especiais.append({"rect": bazuca_rect, "dir": dir_tiro, "tipo": "bazuca"})
    else:
        ataque_pressionado = False

    if ataque_espada["ativo"]:
        ataque_espada["tempo"] -= 1
        if ataque_espada["tempo"] <= 0:
            ataque_espada["ativo"] = False

    for t in tiros_especiais[:]:
        vel_t = 16 if t["tipo"] == "laser" else (10 if t["tipo"] == "fogo" else 8)
        t["rect"].x += t["dir"] * vel_t

        if t["rect"].x > LARGURA + 100 or t["rect"].x < -100:
            tiros_especiais.remove(t)
        else:
            for ini in inimigos[:]:
                if t["rect"].colliderect(ini["rect"]):
                    dano_t = 30 if t["tipo"] == "laser" else (20 if t["tipo"] == "fogo" else 75)
                    if ini["tipo"] == "boss":
                        dano_t = dano_t // 2
                    
                    ini["hp"] -= dano_t
                    tocar_som(som_hit)
                    if t in tiros_especiais:
                        tiros_especiais.remove(t)
                    if ini["hp"] <= 0:
                        inimigos.remove(ini)
                        pontos += 200 if ini["tipo"] == "boss" else 30
                    break

    vel_y += gravidade
    player.y += vel_y

    for plat in plataformas:
        if player.colliderect(plat) and vel_y > 0:
            if player.bottom - vel_y <= plat.top + 10:
                player.bottom = plat.top
                vel_y = 0
                pulo = False

    if player.y > ALTURA + 100:
        tomar_dano(50)
        if estado_jogo != "GAME_OVER":
            carregar_fase(fase_atual)

    for ini in inimigos[:]:
        distancia_x = player.x - ini["rect"].x
        dir_x = -1 if distancia_x < 0 else 1

        if ini["tipo"] == "boss":
            ini["rect"].x += 2.2 * dir_x
            if ini["rect"].colliderect(player):
                tomar_dano(25)
                player.x += 35 * dir_x
        else:
            if abs(distancia_x) < 450:
                ini["alerta"] = True

            if ini["alerta"]:
                sensor_x = ini["rect"].left if dir_x == -1 else ini["rect"].right
                sensor_chao = pygame.Rect(sensor_x + (10 * dir_x), ini["rect"].bottom + 5, 8, 12)
                
                tem_chao = False
                for plat in plataformas:
                    if sensor_chao.colliderect(plat):
                        tem_chao = True
                        break

                if tem_chao:
                    ini["rect"].x += 1.6 * dir_x

                if ini["tipo"] == "guerreiro" and ini["rect"].colliderect(player):
                    tomar_dano(18)
                    player.x += 25 * dir_x

        ini["vel_y"] += gravidade
        ini["rect"].y += ini["vel_y"]

        ini["no_chao"] = False
        for plat in plataformas:
            if ini["rect"].colliderect(plat) and ini["vel_y"] > 0:
                if ini["rect"].bottom - ini["vel_y"] <= plat.top + 10:
                    ini["rect"].bottom = plat.top
                    ini["vel_y"] = 0
                    ini["no_chao"] = True

        if ini["rect"].y > ALTURA + 50:
            ini["rect"].x = ini["spawn_x"]
            ini["rect"].y = ini["spawn_y"]
            ini["vel_y"] = 0

    if not bau["aberto"] and player.colliderect(bau["rect"]):
        bau["aberto"] = True
        pontos += 100
        proximas_armas = ["Laser", "Fogo", "Bazuca"]
        for arma in proximas_armas:
            if arma not in inventario_armas:
                inventario_armas.append(arma)
                arma_selecionada_idx = len(inventario_armas) - 1
                break

    if player.colliderect(bandeira):
        vida_player = 100
        if fase_atual < MAX_FASES:
            fase_atual += 1
            tempo_transicao = 0
            estado_jogo = "TRANSICAO_FASE"
        else:
            pontos += 500
            estado_jogo = "VITORIA"

    tela.fill(AZUL_CEU)

    for plat in plataformas:
        pygame.draw.rect(tela, VERDE, plat)
        pygame.draw.rect(tela, MARROM, (plat.x, plat.y + 10, plat.width, plat.height - 10))

    pygame.draw.rect(tela, CINZA_ESC, (bandeira.x, bandeira.y, 6, bandeira.height))
    pygame.draw.rect(tela, AMARELO, (bandeira.x + 6, bandeira.y, 35, 25))

    if not bau["aberto"]:
        pygame.draw.rect(tela, COR_BAU, bau["rect"], border_radius=4)
        pygame.draw.rect(tela, AMARELO, (bau["rect"].x + 12, bau["rect"].y + 12, 16, 12), border_radius=2)
    else:
        pygame.draw.rect(tela, (100, 50, 10), bau["rect"], border_radius=4)

    # --- DESENHO CORRIGIDO DO JOGADOR ---
    if img_player:
        # Centraliza a imagem limpa e redimensionada perfeitamente no rect do player
        if olhando_para == "esquerda":
            img_flip = pygame.transform.flip(img_player, True, False)
            tela.blit(img_flip, (player.x - 7, player.y - 12))
        else:
            tela.blit(img_player, (player.x - 7, player.y - 12))
    else:
        pygame.draw.rect(tela, VERMELHO, player)
    
    if ataque_espada["ativo"]:
        pygame.draw.rect(tela, BRANCO, ataque_espada["rect"], border_radius=8)

    for t in tiros_especiais:
        cor_t = COR_LASER if t["tipo"] == "laser" else (COR_FOGO if t["tipo"] == "fogo" else COR_BAZUCA)
        pygame.draw.rect(tela, cor_t, t["rect"], border_radius=4)

    for ini in inimigos:
        if ini["tipo"] == "boss":
            pygame.draw.rect(tela, COR_BOSS, ini["rect"], border_radius=8)
            pygame.draw.rect(tela, CINZA_ESC, (ini["rect"].x - 15, ini["rect"].y - 20, 105, 8), border_radius=3)
            largura_hp_boss = int((ini["hp"] / ini["hp_max"]) * 105)
            pygame.draw.rect(tela, VERMELHO, (ini["rect"].x - 15, ini["rect"].y - 20, max(0, largura_hp_boss), 8), border_radius=3)
        else:
            cor_inimigo = ROXO_GUERREIRO if ini["tipo"] == "guerreiro" else ROXO_ATIRADOR
            pygame.draw.rect(tela, cor_inimigo, ini["rect"])
            pygame.draw.rect(tela, CINZA_ESC, (ini["rect"].x, ini["rect"].y - 12, 45, 6))
            max_hp_bot = 35 + (fase_atual * 5)
            largura_hp = int((ini["hp"] / max_hp_bot) * 45)
            pygame.draw.rect(tela, VERMELHO, (ini["rect"].x, ini["rect"].y - 12, max(0, largura_hp), 6))

    pygame.draw.rect(tela, CINZA_ESC, btn_esq, border_radius=25)
    pygame.draw.rect(tela, CINZA_ESC, btn_dir, border_radius=25)
    pygame.draw.rect(tela, CINZA_ESC, btn_pulo, border_radius=25)
    pygame.draw.rect(tela, CINZA_ESC, btn_ataque, border_radius=25)
    pygame.draw.rect(tela, (120, 40, 160), btn_trocar, border_radius=15)

    tela.blit(fonte.render("<", True, BRANCO), (btn_esq.x + 50, btn_esq.y + 42))
    tela.blit(fonte.render(">", True, BRANCO), (btn_dir.x + 50, btn_dir.y + 42))
    tela.blit(fonte.render("PULO", True, BRANCO), (btn_pulo.x + 18, btn_pulo.y + 42))
    tela.blit(fonte.render("ATIRAR", True, BRANCO), (btn_ataque.x + 8, btn_ataque.y + 42))
    tela.blit(fonte.render("TROCAR", True, BRANCO), (btn_trocar.x + 5, btn_trocar.y + 25))

    pygame.draw.rect(tela, CINZA_ESC, (20, 20, 200, 25), border_radius=5)
    pygame.draw.rect(tela, VERMELHO, (20, 20, max(0, int(vida_player * 2)), 25), border_radius=5)
    
    tela.blit(fonte.render(f"HP:{int(vida_player)}", True, BRANCO), (25, 18))
    tela.blit(fonte.render(f"PTS:{pontos}", True, BRANCO), (240, 18))
    
    texto_hud_fase = f"FASE {fase_atual}/9" if fase_atual < 9 else "FASE FINAL!"
    tela.blit(fonte.render(texto_hud_fase, True, VERMELHO if fase_atual == 9 else BRANCO), (LARGURA // 2 - 80, 18))

    arma_nome_atual = inventario_armas[arma_selecionada_idx]
    tela.blit(fonte.render(f"ARMA: {arma_nome_atual}", True, AMARELO), (240, 55))

    pygame.display.flip()

pygame.quit()
sys.exit()
xit()
