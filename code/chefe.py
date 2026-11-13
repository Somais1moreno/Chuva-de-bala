import math

import pygame as pg

from .constantes import (
    BOSS_LAMPIAO_ABERTURA_LEQUE,
    BOSS_LAMPIAO_ABERTURA_LEQUE_FASE_DOIS,
    BOSS_LAMPIAO_COOLDOWN_CONTATO,
    BOSS_LAMPIAO_COOLDOWN_ESQUIVA,
    BOSS_LAMPIAO_COOLDOWN_TIRO,
    BOSS_LAMPIAO_COOLDOWN_TIRO_FASE_DOIS,
    BOSS_LAMPIAO_DANO_CONTATO,
    BOSS_LAMPIAO_DANO_ESPINGARDA,
    BOSS_LAMPIAO_DURACAO_ESQUIVA,
    BOSS_LAMPIAO_FAIXA_DISPARO,
    BOSS_LAMPIAO_LIMIAR_FASE_DOIS,
    BOSS_LAMPIAO_QUANTIDADE_PELLETS,
    BOSS_LAMPIAO_QUANTIDADE_PELLETS_FASE_DOIS,
    BOSS_LAMPIAO_VELOCIDADE,
    BOSS_LAMPIAO_VELOCIDADE_PELLET,
    BOSS_LAMPIAO_VIDA_MAX,
    COR_BRANCO,
    COR_VIDA,
)
from .inimigo import Inimigo
from .projetil import Projetil


class ChefeLampiao(Inimigo):
    """Chefe com disparos em leque e esquiva na segunda fase."""

    ESTADO_COMBATE = "combate"
    ESTADO_ESQUIVA = "esquiva"

    def __init__(self, x: float, y: float):
        super().__init__(
            x,
            y,
            largura=58,
            altura=100,
            vida_max=BOSS_LAMPIAO_VIDA_MAX,
        )
        self.fase = 1
        self.estado = self.ESTADO_COMBATE
        self.velocidade = BOSS_LAMPIAO_VELOCIDADE
        self.tempo_recarga = 1.0
        self.tempo_recarga_esquiva = 0.0
        self.tempo_esquiva = 0.0
        self.tempo_contato = 0.0
        self.animacao_disparo = 0.0

    def receber_dano(self, quantidade: int, empurrao_dir: int = 0) -> None:
        vida_anterior = self.vida
        super().receber_dano(quantidade, empurrao_dir)
        if not self.vivo:
            return

        if self.fase == 1 and self.vida <= self.vida_max * BOSS_LAMPIAO_LIMIAR_FASE_DOIS:
            self.fase = 2
            self.tempo_recarga = min(self.tempo_recarga, 0.5)

        if (
            self.fase == 2
            and vida_anterior > self.vida
            and self.tempo_recarga_esquiva <= 0
        ):
            direcao_recuo = empurrao_dir or (-1 if self.olhando_direita else 1)
            self.estado = self.ESTADO_ESQUIVA
            self.tempo_esquiva = BOSS_LAMPIAO_DURACAO_ESQUIVA
            self.tempo_recarga_esquiva = BOSS_LAMPIAO_COOLDOWN_ESQUIVA
            self.vx = direcao_recuo * self.velocidade * 2.0

    def atualizar(
        self,
        dt: float,
        jogador,
        obstaculos: list[pg.Rect],
        lista_projeteis: list,
    ) -> None:
        if not self.vivo:
            if self.tempo_morte > 0:
                self.tempo_morte -= dt
            return

        self.tempo_dano = max(0.0, self.tempo_dano - dt)
        self.tempo_recarga = max(0.0, self.tempo_recarga - dt)
        self.tempo_recarga_esquiva = max(0.0, self.tempo_recarga_esquiva - dt)
        self.tempo_contato = max(0.0, self.tempo_contato - dt)
        self.animacao_disparo = max(0.0, self.animacao_disparo - dt)

        if self.estado == self.ESTADO_ESQUIVA:
            self.tempo_esquiva -= dt
            if self.tempo_esquiva <= 0:
                self.estado = self.ESTADO_COMBATE
                self.vx = 0.0
            else:
                self.aplicar_fisica_e_colisoes(dt, obstaculos)
                self._verificar_contato(jogador)
                return

        dx = jogador.rect.centerx - self.rect.centerx
        dy = jogador.rect.centery - self.rect.centery
        distancia = math.hypot(dx, dy)
        self.olhando_direita = dx > 0

        if distancia > BOSS_LAMPIAO_FAIXA_DISPARO:
            self.vx = math.copysign(self.velocidade, dx)
        elif abs(dx) < 190:
            self.vx = -math.copysign(self.velocidade * 0.65, dx)
        else:
            self.vx = 0.0

        if distancia <= BOSS_LAMPIAO_FAIXA_DISPARO and self.tempo_recarga <= 0:
            self._disparar_leque(dx, dy, lista_projeteis)

        self.aplicar_fisica_e_colisoes(dt, obstaculos)
        self._verificar_contato(jogador)

    def _disparar_leque(
        self,
        dx: float,
        dy: float,
        lista_projeteis: list[Projetil],
    ) -> None:
        if self.fase == 1:
            quantidade = BOSS_LAMPIAO_QUANTIDADE_PELLETS
            abertura = BOSS_LAMPIAO_ABERTURA_LEQUE
            cooldown = BOSS_LAMPIAO_COOLDOWN_TIRO
        else:
            quantidade = BOSS_LAMPIAO_QUANTIDADE_PELLETS_FASE_DOIS
            abertura = BOSS_LAMPIAO_ABERTURA_LEQUE_FASE_DOIS
            cooldown = BOSS_LAMPIAO_COOLDOWN_TIRO_FASE_DOIS

        angulo_base = math.atan2(dy, dx)
        passo = (2 * abertura) / (quantidade - 1) if quantidade > 1 else 0.0
        dano_pellet = max(1, BOSS_LAMPIAO_DANO_ESPINGARDA // quantidade)
        origem_x = self.rect.right if self.olhando_direita else self.rect.left
        origem_y = self.rect.centery - 8

        for indice in range(quantidade):
            angulo = angulo_base - abertura + passo * indice
            velocidade_x = math.cos(angulo) * BOSS_LAMPIAO_VELOCIDADE_PELLET
            velocidade_y = math.sin(angulo) * BOSS_LAMPIAO_VELOCIDADE_PELLET
            proj = Projetil(
                origem_x,
                origem_y,
                do_jogador=False,
                vetor_vel=(velocidade_x, velocidade_y),
            )
            proj.dano = dano_pellet
            lista_projeteis.append(proj)

        self.tempo_recarga = cooldown
        self.animacao_disparo = 0.18

    def _verificar_contato(self, jogador) -> None:
        if self.tempo_contato <= 0 and self.rect.colliderect(jogador.rect):
            jogador.receber_dano(BOSS_LAMPIAO_DANO_CONTATO)
            self.tempo_contato = BOSS_LAMPIAO_COOLDOWN_CONTATO

    def desenhar(self, tela: pg.Surface, camera) -> None:
        if not self.vivo and self.tempo_morte <= 0:
            return

        visivel = camera.aplicar(self.rect)
        if not tela.get_rect().colliderect(visivel):
            return

        if not self.vivo:
            pg.draw.rect(tela, (85, 45, 30), (visivel.x, visivel.bottom - 20, visivel.width + 14, 16))
            return

        cor_roupa = (150, 45, 35) if self.fase == 1 else (185, 55, 30)
        if self.tempo_dano > 0 and int(self.tempo_dano * 18) % 2 == 0:
            cor_roupa = (245, 180, 125)

        pg.draw.rect(tela, (65, 40, 25), (visivel.x + 7, visivel.y + 32, visivel.width - 14, 58))
        pg.draw.rect(tela, cor_roupa, (visivel.x + 11, visivel.y + 38, visivel.width - 22, 46))
        pg.draw.circle(tela, (215, 165, 120), (visivel.centerx, visivel.y + 27), 15)
        pg.draw.rect(tela, (45, 30, 20), (visivel.centerx - 26, visivel.y + 9, 52, 12))
        pg.draw.ellipse(tela, (90, 55, 28), (visivel.centerx - 30, visivel.y + 2, 60, 14))
        pg.draw.ellipse(tela, (50, 30, 18), (visivel.centerx - 30, visivel.y + 2, 60, 14), 2)

        direcao = 1 if self.olhando_direita else -1
        ombro = (visivel.centerx + 8 * direcao, visivel.y + 48)
        ponta_arma = (visivel.centerx + 39 * direcao, visivel.y + 45)
        pg.draw.line(tela, (55, 40, 30), ombro, ponta_arma, 8)
        pg.draw.line(tela, (175, 145, 105), ombro, ponta_arma, 3)
        if self.animacao_disparo > 0:
            pg.draw.circle(tela, (255, 220, 100), ponta_arma, 10)

        if self.vida < self.vida_max:
            barra = pg.Rect(visivel.centerx - 30, visivel.y - 10, 60, 6)
            pg.draw.rect(tela, (35, 15, 15), barra)
            pg.draw.rect(
                tela,
                COR_VIDA,
                (barra.x, barra.y, round(barra.width * self.vida / self.vida_max), barra.height),
            )
            pg.draw.rect(tela, COR_BRANCO, barra, 1)
