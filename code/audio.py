from array import array
import math
import pygame as pg


class GerenciadorAudio:
    _EFEITOS = {
        "tiro",
        "tiro_inimigo",
        "facada",
        "salto",
        "dano",
        "cura",
        "municao",
        "caixa",
        "inimigo_derrotado",
        "vitoria",
        "derrota",
    }

    def __init__(self):
        self._sons: dict[str, pg.mixer.Sound] = {}
        self._musica = None
        self._disponivel = False

        try:
            if pg.mixer.get_init() is None:
                pg.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)

            configuracao = pg.mixer.get_init()
            if configuracao is None:
                raise pg.error("O mixer não foi inicializado.")

            self._taxa_amostragem, formato, self._canais = configuracao
            if formato != -16:
                raise pg.error(f"Formato de áudio não suportado: {formato}.")

            self._sons = self._criar_efeitos()
            self._musica = self._criar_musica()
        except pg.error as erro:
            print(f"[Aviso] Áudio desativado: {erro}")
            return

        self._disponivel = True
        self._musica.set_volume(0.32)
        if self._musica.play(loops=-1) is None:
            print("[Aviso] Não foi possível iniciar a música de fundo.")

    def tocar(self, nome: str) -> None:
        if nome not in self._EFEITOS:
            raise ValueError(f"Efeito sonoro desconhecido: {nome}")
        if self._disponivel:
            self._sons[nome].play()

    def _finalizar_som(self, amostras: array) -> pg.mixer.Sound:
        mono = array("h")
        for amostra in amostras:
            mono.append(round(max(-1.0, min(1.0, amostra)) * 32767))

        if self._canais == 1:
            dados = mono.tobytes()
        else:
            multicanal = array("h")
            for amostra in mono:
                multicanal.extend([amostra] * self._canais)
            dados = multicanal.tobytes()
        return pg.mixer.Sound(buffer=dados)

    def _adicionar_tom(
        self,
        destino: array,
        frequencia: float,
        inicio: float,
        duracao: float,
        volume: float,
        frequencia_final: float | None = None,
        forma: str = "seno",
    ) -> None:
        inicio_amostra = max(0, round(inicio * self._taxa_amostragem))
        quantidade = min(
            round(duracao * self._taxa_amostragem),
            len(destino) - inicio_amostra,
        )
        if quantidade <= 0:
            return

        frequencia_final = frequencia if frequencia_final is None else frequencia_final
        ataque = max(1, round(self._taxa_amostragem * 0.008))
        soltura = max(1, round(self._taxa_amostragem * 0.06))
        fase = 0.0

        for indice in range(quantidade):
            progresso = indice / max(1, quantidade - 1)
            hz = frequencia + (frequencia_final - frequencia) * progresso
            fase += 2.0 * math.pi * hz / self._taxa_amostragem
            onda = math.sin(fase)
            if forma == "quadrada":
                onda = 1.0 if onda >= 0 else -1.0

            envelope = min(
                1.0,
                indice / ataque,
                (quantidade - indice) / soltura,
            )
            destino[inicio_amostra + indice] += onda * volume * envelope

    def _criar_varredura(
        self,
        frequencia_inicial: float,
        frequencia_final: float,
        duracao: float,
        volume: float,
        forma: str = "seno",
    ) -> pg.mixer.Sound:
        amostras = array("f", [0.0]) * round(duracao * self._taxa_amostragem)
        self._adicionar_tom(
            amostras,
            frequencia_inicial,
            0.0,
            duracao,
            volume,
            frequencia_final,
            forma,
        )
        return self._finalizar_som(amostras)

    def _criar_jingle(self, notas: list[tuple[int, float, float, float]]) -> pg.mixer.Sound:
        duracao = max(inicio + tempo for _, inicio, tempo, _ in notas)
        amostras = array("f", [0.0]) * round(duracao * self._taxa_amostragem)
        for nota, inicio, tempo, volume in notas:
            frequencia = 440.0 * 2 ** ((nota - 69) / 12)
            self._adicionar_tom(
                amostras,
                frequencia,
                inicio,
                tempo,
                volume,
                forma="quadrada",
            )
        return self._finalizar_som(amostras)

    def _criar_efeitos(self) -> dict[str, pg.mixer.Sound]:
        efeitos = {
            "tiro": self._criar_varredura(190, 48, 0.13, 0.42, "quadrada"),
            "tiro_inimigo": self._criar_varredura(250, 65, 0.16, 0.32, "quadrada"),
            "facada": self._criar_varredura(950, 210, 0.14, 0.24),
            "salto": self._criar_varredura(260, 560, 0.15, 0.20),
            "dano": self._criar_varredura(170, 55, 0.20, 0.36, "quadrada"),
            "caixa": self._criar_varredura(230, 48, 0.18, 0.34, "quadrada"),
            "inimigo_derrotado": self._criar_varredura(360, 85, 0.24, 0.28),
            "cura": self._criar_jingle([
                (72, 0.00, 0.12, 0.15),
                (76, 0.10, 0.12, 0.15),
                (79, 0.20, 0.22, 0.14),
            ]),
            "municao": self._criar_jingle([
                (79, 0.00, 0.09, 0.13),
                (83, 0.08, 0.13, 0.13),
            ]),
            "vitoria": self._criar_jingle([
                (64, 0.00, 0.18, 0.16),
                (67, 0.16, 0.18, 0.16),
                (71, 0.32, 0.18, 0.16),
                (76, 0.48, 0.36, 0.17),
            ]),
            "derrota": self._criar_jingle([
                (69, 0.00, 0.20, 0.15),
                (65, 0.18, 0.22, 0.15),
                (62, 0.38, 0.30, 0.16),
                (57, 0.66, 0.42, 0.16),
            ]),
        }
        for som in efeitos.values():
            som.set_volume(0.72)
        return efeitos

    def _criar_musica(self) -> pg.mixer.Sound:
        bpm = 112
        batida = 60.0 / bpm
        duracao = 16 * batida
        amostras = array("f", [0.0]) * round(duracao * self._taxa_amostragem)
        compassos = (
            (40, (64, 67, 71, 67), (12, 15, 19)),
            (36, (64, 67, 72, 67), (12, 16, 19)),
            (43, (67, 71, 74, 71), (12, 16, 19)),
            (38, (66, 69, 74, 69), (12, 16, 19)),
        )

        for indice_compasso, (raiz, melodia, acorde) in enumerate(compassos):
            inicio_compasso = indice_compasso * 4 * batida
            for intervalo in acorde:
                frequencia = 440.0 * 2 ** ((raiz + intervalo - 69) / 12)
                self._adicionar_tom(
                    amostras,
                    frequencia,
                    inicio_compasso,
                    3.8 * batida,
                    0.035,
                )

            for tempo in range(4):
                inicio = inicio_compasso + tempo * batida
                nota_baixo = raiz if tempo % 2 == 0 else raiz + 7
                frequencia_baixo = 440.0 * 2 ** ((nota_baixo - 69) / 12)
                self._adicionar_tom(
                    amostras,
                    frequencia_baixo,
                    inicio,
                    0.78 * batida,
                    0.14,
                    forma="quadrada",
                )

                frequencia_melodia = 440.0 * 2 ** ((melodia[tempo] - 69) / 12)
                self._adicionar_tom(
                    amostras,
                    frequencia_melodia,
                    inicio,
                    0.72 * batida,
                    0.075,
                    forma="quadrada",
                )

                frequencia_percussao = 105 if tempo % 2 == 0 else 210
                self._adicionar_tom(
                    amostras,
                    frequencia_percussao,
                    inicio,
                    0.12,
                    0.055,
                    48 if tempo % 2 == 0 else 125,
                    "quadrada",
                )

        musica = self._finalizar_som(amostras)
        musica.set_volume(0.48)
        return musica
