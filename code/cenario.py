import os
import pygame as pg
from .constantes import (
    ALTURA_NIVEL_PADRAO,
    COR_CHAO_DETALHE,
    COR_CHAO_ROCHA,
    COR_CHAO_SUPERIOR,
    COR_MUNICÃO,
    GRAVIDADE,
    LARGURA_NIVEL_PADRAO,
    MUNICAO_POR_COLETAVEL,
    TAMANHO_CAIXA,
    TAMANHO_TILE_CHAO,
    VELOCIDADE_TERMINAL,
    VIDA_CAIXA,
    X_ARENA_BOSS,
    obter_caminho_asset,
)
from .inimigo import Inimigo, InimigoAtirador, InimigoMelee
from .chefe import ChefeLampiao


_CACHE_IMAGENS: dict[str, pg.Surface | None] = {}


def _carregar_imagem(nome_arquivo: str) -> pg.Surface | None:
    if nome_arquivo not in _CACHE_IMAGENS:
        caminho = obter_caminho_asset(nome_arquivo)
        try:
            _CACHE_IMAGENS[nome_arquivo] = (
                pg.image.load(caminho).convert_alpha()
                if os.path.exists(caminho)
                else None
            )
        except (OSError, pg.error) as erro:
            print(f"[Aviso] Falha ao carregar {nome_arquivo}: {erro}")
            _CACHE_IMAGENS[nome_arquivo] = None
    return _CACHE_IMAGENS[nome_arquivo]


class Plataforma:
    _texturas_carregadas = False
    _texturas_chao_quadrado: list[pg.Surface] = []
    _texturas_subsolo_quadrado: list[pg.Surface] = []
    _textura_flutuante = None

    def __init__(self, x: int, y: int, largura: int, altura: int, tipo: str = "chao"):
        self.rect = pg.Rect(x, y, largura, altura)
        self.tipo = tipo  # 'chao', 'flutuante', 'parede'
        self._textura_renderizada = None

    @classmethod
    def _inicializar_texturas(cls):
        if cls._texturas_carregadas:
            return
        cls._texturas_carregadas = True

        cls._textura_flutuante = _carregar_imagem("pedra_retangulo_flutuante.png")

        tam = TAMANHO_TILE_CHAO
        for i in (1, 2, 3):
            img_chao = _carregar_imagem(f"chao_quadrado{i}.png")
            if img_chao:
                cls._texturas_chao_quadrado.append(
                    pg.transform.scale(img_chao, (tam, tam))
                )

            img_pedra = _carregar_imagem(f"chao_pedra_quadrado{i}.png")
            if img_pedra:
                cls._texturas_subsolo_quadrado.append(
                    pg.transform.scale(img_pedra, (tam, tam))
                )

        if not cls._texturas_subsolo_quadrado and cls._texturas_chao_quadrado:
            cls._texturas_subsolo_quadrado = list(cls._texturas_chao_quadrado)

    def desenhar(self, tela: pg.Surface, camera) -> None:
        visivel = camera.aplicar(self.rect)
        if not tela.get_rect().colliderect(visivel):
            return

        Plataforma._inicializar_texturas()

        if self.tipo == "flutuante":
            textura = Plataforma._textura_flutuante
            if textura:
                if self._textura_renderizada is None:
                    self._textura_renderizada = pg.transform.scale(
                        textura,
                        self.rect.size,
                    )
                tela.blit(self._textura_renderizada, visivel)
                return

        elif self.tipo == "chao" and Plataforma._texturas_chao_quadrado:
            tam = TAMANHO_TILE_CHAO
            texturas_topo = Plataforma._texturas_chao_quadrado
            texturas_sub = Plataforma._texturas_subsolo_quadrado

            # Base sólida rochosa para evitar qualquer fresta
            pg.draw.rect(tela, COR_CHAO_ROCHA, visivel)

            col_inicio = self.rect.left // tam
            col_fim = (self.rect.right + tam - 1) // tam
            num_linhas = max(1, (self.rect.height + tam - 1) // tam)

            for col in range(col_inicio, col_fim):
                x_mundo = col * tam
                x_tela = visivel.left + (x_mundo - self.rect.left)
                largura_bloco = min(tam, visivel.right - x_tela)
                if largura_bloco <= 0 or x_tela + largura_bloco < 0 or x_tela > tela.get_width():
                    continue

                indice_topo = col % len(texturas_topo)
                t_top = texturas_topo[indice_topo]

                for linha in range(num_linhas):
                    y_mundo = self.rect.top + linha * tam
                    y_tela = visivel.top + (y_mundo - self.rect.top)
                    altura_bloco = min(tam, visivel.bottom - y_tela)
                    if altura_bloco <= 0:
                        continue

                    area_recorte = pg.Rect(0, 0, largura_bloco, altura_bloco)
                    tile = (
                        t_top
                        if linha == 0
                        else texturas_sub[(indice_topo + linha) % len(texturas_sub)]
                    )
                    tela.blit(tile, (x_tela, y_tela), area=area_recorte)

            return

        # Fundo rochoso (fallback procedural se não houver texturas ou se for parede)
        pg.draw.rect(tela, COR_CHAO_ROCHA, visivel)

        if self.tipo == "chao":
            espessura_topo = min(12, self.rect.height)
            topo_rect = pg.Rect(visivel.x, visivel.y, visivel.width, espessura_topo)
            pg.draw.rect(tela, COR_CHAO_SUPERIOR, topo_rect)
            pg.draw.line(
                tela,
                COR_CHAO_DETALHE,
                (visivel.left, visivel.top + espessura_topo),
                (visivel.right, visivel.top + espessura_topo),
                2,
            )


class ParticulaMadeira:
    def __init__(self, x: float, y: float, vx: float, vy: float, tamanho: int = 5):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.tamanho = tamanho
        self.vida = 0.45

    def atualizar(self, dt: float) -> bool:
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 900.0 * dt
        self.vida -= dt
        return self.vida > 0

    def desenhar(self, tela: pg.Surface, camera) -> None:
        px, py = camera.aplicar_pos(self.x, self.y)
        pg.draw.rect(tela, (135, 85, 45), (px, py, self.tamanho, self.tamanho))


class Caixa:
    _imagens_carregadas = False
    _img_intacta = None
    _img_danificada = None
    _img_destruida = None

    def __init__(self, x: int, y: int, tamanho: int = TAMANHO_CAIXA):
        self.rect = pg.Rect(x, y, tamanho, tamanho)
        self.y = float(y)
        self.velocidade_y = 0.0
        self.tamanho = tamanho
        self.vida = VIDA_CAIXA
        self.destruida = False
        self._carregar_imagens()

    @classmethod
    def _carregar_imagens(cls):
        if cls._imagens_carregadas:
            return
        cls._imagens_carregadas = True
        cls._img_intacta = _carregar_imagem("caixa_1.png")
        cls._img_danificada = _carregar_imagem("caixa_2.png")
        cls._img_destruida = _carregar_imagem("caixa_3.png")

    def receber_dano(self, dano: int = 1) -> bool:
        if self.destruida:
            return False
        self.vida -= dano
        if self.vida <= 0:
            self.destruida = True
            return True
        return False

    def atualizar(
        self,
        dt: float,
        plataformas: list[Plataforma],
        caixas: list["Caixa"],
    ) -> None:
        if self.destruida:
            return

        y_anterior = self.y
        self.velocidade_y = min(
            self.velocidade_y + GRAVIDADE * dt,
            VELOCIDADE_TERMINAL,
        )
        y_proximo = y_anterior + self.velocidade_y * dt
        fundo_anterior = y_anterior + self.tamanho
        fundo_proximo = y_proximo + self.tamanho
        topo_colisao = None

        for suporte in [*plataformas, *caixas]:
            if isinstance(suporte, Caixa) and (suporte is self or suporte.destruida):
                continue
            rect_suporte = suporte.rect
            sobrepoe_horizontalmente = (
                self.rect.right > rect_suporte.left
                and self.rect.left < rect_suporte.right
            )
            caiu_sobre_suporte = (
                fundo_anterior <= rect_suporte.top
                and fundo_proximo >= rect_suporte.top
            )
            if sobrepoe_horizontalmente and caiu_sobre_suporte:
                if topo_colisao is None or rect_suporte.top < topo_colisao:
                    topo_colisao = rect_suporte.top

        if topo_colisao is not None:
            self.y = float(topo_colisao - self.tamanho)
            self.velocidade_y = 0.0
        else:
            self.y = y_proximo

        self.rect.y = round(self.y)

    def desenhar(self, tela: pg.Surface, camera) -> None:
        visivel = camera.aplicar(self.rect)
        if not tela.get_rect().colliderect(visivel.inflate(self.tamanho, self.tamanho)):
            return

        img = None
        if self.destruida:
            img = self._img_destruida
        elif self.vida >= 3 and self._img_intacta:
            img = self._img_intacta
        elif self.vida <= 2 and self._img_danificada:
            img = self._img_danificada

        if img:
            if self.destruida:
                largura = round(self.tamanho * img.get_width() / img.get_height())
                img_redim = pg.transform.scale(img, (largura, self.tamanho))
                destino = img_redim.get_rect(midbottom=visivel.midbottom)
            else:
                img_redim = pg.transform.scale(img, (self.tamanho, self.tamanho))
                destino = visivel
            tela.blit(img_redim, destino)
        else:
            if self.destruida:
                return
            cor = (150, 100, 50) if self.vida == 3 else (120, 80, 40)
            pg.draw.rect(tela, cor, visivel)
            pg.draw.rect(tela, (60, 40, 20), visivel, 3)
            if self.vida <= 2:
                pg.draw.line(tela, (40, 25, 15), visivel.topleft, visivel.center, 2)
            if self.vida == 1:
                pg.draw.line(tela, (40, 25, 15), visivel.topright, visivel.bottomleft, 2)


class ColetavelMunicao:
    _imagem = None

    def __init__(self, x: int, y: int, quantidade: int = MUNICAO_POR_COLETAVEL):
        self.rect = pg.Rect(x, y, 28, 28)
        self.quantidade = quantidade
        self.coletado = False
        self.tempo_animacao = 0.0
        if ColetavelMunicao._imagem is None:
            ColetavelMunicao._imagem = _carregar_imagem("caixa_municao.png")

    def atualizar(self, dt: float):
        self.tempo_animacao += dt * 4.0

    def desenhar(self, tela: pg.Surface, camera) -> None:
        if self.coletado:
            return
        visivel = camera.aplicar(self.rect)
        if not tela.get_rect().colliderect(visivel):
            return

        import math
        offset_y = round(math.sin(self.tempo_animacao) * 4)
        pos = visivel.move(0, offset_y)

        if self._imagem:
            imagem = pg.transform.scale(self._imagem, pos.size)
            tela.blit(imagem, pos)
            return

        pg.draw.rect(tela, (70, 50, 30), pos)
        pg.draw.rect(tela, COR_MUNICÃO, pos, 2)
        pg.draw.circle(tela, COR_MUNICÃO, (pos.centerx - 5, pos.centery), 3)
        pg.draw.circle(tela, COR_MUNICÃO, (pos.centerx + 5, pos.centery), 3)


class Decoracao:
    def __init__(
        self,
        x: int,
        base_y: int,
        nome_arquivo: str,
        altura: int,
        inverter: bool = False,
    ):
        self.imagem = _carregar_imagem(nome_arquivo)
        self.base_y = base_y
        self.inverter = inverter
        self.tamanho = None
        if self.imagem:
            proporcao = altura / self.imagem.get_height()
            self.tamanho = (
                max(1, round(self.imagem.get_width() * proporcao)),
                altura,
            )

        self.x = x

    def desenhar(self, tela: pg.Surface, camera) -> None:
        if not self.imagem or not self.tamanho:
            return
        imagem = pg.transform.scale(self.imagem, self.tamanho)
        if self.inverter:
            imagem = pg.transform.flip(imagem, True, False)
        pos_x, pos_y = camera.aplicar_pos(self.x, self.base_y - self.tamanho[1])
        destino = imagem.get_rect(midbottom=(round(pos_x), round(pos_y + self.tamanho[1])))
        if tela.get_rect().colliderect(destino):
            tela.blit(imagem, destino)


class Nivel:
    def __init__(self):
        self.largura = LARGURA_NIVEL_PADRAO
        self.altura = ALTURA_NIVEL_PADRAO
        self.plataformas: list[Plataforma] = []
        self.caixas: list[Caixa] = []
        self.coletaveis: list[ColetavelMunicao] = []
        self.inimigos: list[Inimigo] = []
        self.chefe = ChefeLampiao(6800, 460)
        self.chefe_ativado = False
        self.particulas: list[ParticulaMadeira] = []
        self.decoracoes: list[Decoracao] = []
        self.decoracoes_chao: list[Decoracao] = []
        self.ponto_inicio_jogador = (120, 450)
        self.limite_queda_morte = 800

        self._construir_fase()

    def ativar_chefe(self) -> None:
        if self.chefe_ativado:
            return
        self.inimigos.append(self.chefe)
        self.chefe_ativado = True

    def _construir_fase(self):
        # Paredão esquerdo limite
        self.plataformas.append(Plataforma(-50, 0, 50, 720, tipo="parede"))

        # ======================================================================
        # SEÇÃO 1: Entrada do Sertão (0 a 1008px)
        # ======================================================================
        self.plataformas.append(Plataforma(0, 560, 1008, 160))
        # Caixas iniciais para treino de pulo e quebra com peixeira
        self.caixas.append(Caixa(560, 492))
        self.caixas.append(Caixa(628, 492))
        self.caixas.append(Caixa(628, 424))

        # ======================================================================
        # SEÇÃO 2: Primeiro Abismo & Emboscada Melee (1008 a 2016px)
        # ======================================================================
        # Fosso e plataforma de salto equilibrada
        self.plataformas.append(Plataforma(1100, 450, 120, 32, tipo="flutuante"))

        # Chão da emboscada
        self.plataformas.append(Plataforma(1288, 560, 728, 160))
        # 1 Inimigo Melee patrulhando
        self.inimigos.append(InimigoMelee(1650, 470))
        # Barricadas de caixas e munição para o herói
        self.caixas.append(Caixa(1450, 492))
        self.coletaveis.append(ColetavelMunicao(1470, 450, quantidade=4))
        self.caixas.append(Caixa(1820, 492))

        # ======================================================================
        # SEÇÃO 3: Ruínas Elevadas & Posto Avançado do Atirador (2016 a 3080px)
        # ======================================================================
        # Plataforma sobre o abismo
        self.plataformas.append(Plataforma(2080, 460, 112, 30, tipo="flutuante"))
        self.plataformas.append(Plataforma(2240, 560, 840, 160))

        # Plataforma alta de vigilância do atirador
        self.plataformas.append(Plataforma(2464, 410, 224, 32, tipo="flutuante"))
        self.inimigos.append(InimigoAtirador(2520, 320))

        # Caixas embaixo para cobertura com agachado (S)
        self.caixas.append(Caixa(2400, 492))
        self.caixas.append(Caixa(2780, 492))
        self.coletaveis.append(ColetavelMunicao(2800, 450, quantidade=4))

        # ======================================================================
        # SEÇÃO 4: O Vale dos Abismos & Combate Duplo (3080 a 4312px)
        # ======================================================================
        # Travessia técnica de plataformas em desnível
        self.plataformas.append(Plataforma(3140, 460, 112, 28, tipo="flutuante"))
        self.plataformas.append(Plataforma(3310, 420, 112, 28, tipo="flutuante"))

        # Piso do vale
        self.plataformas.append(Plataforma(3472, 560, 840, 160))
        # Melee na vanguarda e Atirador na retaguarda
        self.inimigos.append(InimigoMelee(3660, 470))
        self.inimigos.append(InimigoAtirador(4100, 470))

        # Barricada no vale
        self.caixas.append(Caixa(3840, 492))
        self.caixas.append(Caixa(3840, 424))
        self.coletaveis.append(ColetavelMunicao(3940, 510, quantidade=5))

        # ======================================================================
        # SEÇÃO 5: A Fortificação dos Cangaceiros (4312 a 5488px)
        # ======================================================================
        self.plataformas.append(Plataforma(4380, 450, 112, 30, tipo="flutuante"))
        self.plataformas.append(Plataforma(4536, 560, 952, 160))

        # Degrau e muralha elevada da fortaleza
        self.plataformas.append(Plataforma(4650, 470, 96, 28, tipo="flutuante"))
        self.plataformas.append(Plataforma(4800, 400, 224, 32, tipo="flutuante"))
        self.inimigos.append(InimigoAtirador(4880, 310))
        self.inimigos.append(InimigoMelee(4720, 470))

        # Parede de suprimentos de caixas antes da reta final
        self.caixas.append(Caixa(5160, 492))
        self.caixas.append(Caixa(5230, 492))
        self.caixas.append(Caixa(5230, 424))
        self.coletaveis.append(ColetavelMunicao(5320, 510, quantidade=6))

        # ======================================================================
        # SEÇÃO 6: O Desfiladeiro da Caatinga Pré-Boss (5488 a 6216px)
        # ======================================================================
        # Garganta com 3 plataformas de pedra suspensas
        self.plataformas.append(Plataforma(5550, 460, 112, 28, tipo="flutuante"))
        self.plataformas.append(Plataforma(5720, 420, 112, 28, tipo="flutuante"))
        self.plataformas.append(Plataforma(5890, 460, 112, 28, tipo="flutuante"))

        # Posto de guarda pré-boss
        self.plataformas.append(Plataforma(6048, 560, 168, 160))
        self.inimigos.append(InimigoMelee(6100, 470))

        # ======================================================================
        # SEÇÃO 7: A Grande Arena do Boss Lampião (6272 a 7200px)
        # ======================================================================
        self.plataformas.append(Plataforma(6272, 560, 928, 160))

        # Coberturas de caixas para proteção contra o leque de tiros de Lampião
        self.caixas.append(Caixa(6460, 492))
        self.caixas.append(Caixa(6740, 492))
        self.caixas.append(Caixa(7020, 492))

        # Paredão direito final da fase
        self.plataformas.append(
            Plataforma(LARGURA_NIVEL_PADRAO, 0, 80, 720, tipo="parede")
        )

        self.decoracoes.extend([
            Decoracao(260, 560, "arvore_seca.png", 145),
            Decoracao(840, 560, "mandacaru.png", 110),
            Decoracao(1340, 560, "cacto_rasteiro_moita.png", 78),
            Decoracao(1920, 560, "cerca_pela_metade.png", 90),
            Decoracao(2380, 560, "bloco_tijolo1.png", 70),
            Decoracao(2950, 560, "arvore_seca.png", 130, inverter=True),
            Decoracao(4220, 560, "cerca_pela_metade.png", 90, inverter=True),
            Decoracao(4900, 560, "bloco_tijolo2.png", 70, inverter=True),
            Decoracao(5380, 560, "cacto_rasteiro_moita.png", 78),
            Decoracao(6300, 560, "mandacaru.png", 100),
            Decoracao(7140, 560, "arvore_seca.png", 140, inverter=True),
        ])
        # Os paredões começam na superfície do chão e ficam à frente das plataformas.
        self.decoracoes_chao.extend([
            Decoracao(1008, 790, "desfiladeiro1.png", 230),
            Decoracao(2016, 790, "desfiladeiro2.png", 230, inverter=True),
            Decoracao(3080, 770, "desfiladeiro1.png", 210),
            Decoracao(4312, 790, "desfiladeiro2.png", 230, inverter=True),
            Decoracao(5488, 780, "desfiladeiro1.png", 220),
            Decoracao(6216, 790, "desfiladeiro2.png", 230, inverter=True),
        ])

    def gerar_estilhacos(self, x: float, y: float):
        """Gera lascas e estilhaços de madeira quando uma caixa é destruída."""
        import random
        for _ in range(10):
            vx = random.uniform(-180.0, 180.0)
            vy = random.uniform(-280.0, -90.0)
            tam = random.randint(3, 6)
            self.particulas.append(ParticulaMadeira(x, y, vx, vy, tamanho=tam))

    def atualizar_particulas(self, dt: float):
        self.particulas = [p for p in self.particulas if p.atualizar(dt)]

    def atualizar_caixas(self, dt: float) -> None:
        for caixa in self.caixas:
            caixa.atualizar(dt, self.plataformas, self.caixas)

    def desenhar_particulas(self, tela: pg.Surface, camera):
        for p in self.particulas:
            p.desenhar(tela, camera)

    def obter_obstaculos_solidos(self) -> list[pg.Rect]:
        """Retorna todos os retângulos sólidos para colisão."""
        solidos = [p.rect for p in self.plataformas]
        for c in self.caixas:
            if not c.destruida:
                solidos.append(c.rect)
        return solidos
