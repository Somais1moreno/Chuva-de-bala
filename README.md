# 🌵 Chuva de Balas no País de Mossoró
### Demo de Jogo 2D — Action Platformer Sertanejo (Estilo Hollow Knight)

Projeto desenvolvido para a disciplina de **Linguagem de Programação Aplicada** (Prof. Jadson de Araujo Almeida).

---

## 🎮 Visão Geral do Jogo
**Chuva de Balas no País de Mossoró** é um jogo de ação e plataforma 2D ambientado na histórica resistência armada de Mossoró contra o bando de Lampião em 1927. 

O jogador controla um justiceiro sertanejo que deve atravessar uma caatinga hostil de **7.200 pixels de extensão**, superando abismos, armadilhas, emboscadas e barricadas de caixas destrutíveis, até alcançar a arena final e enfrentar o temido **Lampião**.

---

## 📋 Requisitos Acadêmicos Atendidos (`Atividade_Pratica.pdf`)
* **Jogo 2D em Python:** Desenvolvido nativamente em Python com **`pygame-ce`** (Community Edition), resolução 720p (1280x720).
* **Game Design Completo:** Controle do jogador responsivo + Desafios e inimigos + Condição de Vitória (derrotar o chefe final) + Condição de Derrota (vida zerada).
* **Menu Principal com Comandos:** Menu estilizado em fonte arcade retrô com todos os comandos visíveis na tela (requisito obrigatório da avaliação).
* **Código Autoral e Modular:** Arquitetura limpa baseada em POO, separada em módulos e totalmente independente.
* **Compatibilidade e Paths:** Gestão segura de caminhos relativos via `os.path.join(DIR_BASE, ...)` para compilação suave com **PyInstaller** no Windows.

---

## 🕹️ Controles Oficiais do Jogo

| Tecla | Ação | Descrição |
| :---: | :--- | :--- |
| **`A`** | Mover para a Esquerda | Movimentação horizontal com aceleração e atrito |
| **`D`** | Mover para a Direita | Movimentação horizontal com aceleração e atrito |
| **`ESPAÇO`** | Pular / Saltar | Altura variável (toque rápido para pulo curto, segure para pulo alto) |
| **`W`** | Bloquear (Defesa) | Entra em guarda com a peixeira e **reduz 75% de qualquer dano** recebido |
| **`S`** | Abaixar / Esconder | Reduz a silhueta da hitbox para se abrigar atrás de caixas de feira |
| **`Q`** | Tomar Remédio | Cura 35 de vida instantaneamente. **Máximo de 5 usos por partida** |
| **`J`** | Facada (Melee) | Golpe cortante de peixeira (quebra caixas e atinge inimigos) |
| **`K`** | Tiro (Pistola) | Disparo rápido à distância (consome munição) |
| **`R`** | Reiniciar a Fase | Reinicia a partida imediatamente |
| **`ESC`** | Menu / Pausa | Retorna à tela inicial |

*(Nota: As setas direcionais foram desativadas intencionalmente para focar no padrão WASD).*

---

## 🏗️ Estrutura e Arquitetura do Projeto

```text
chuva_de_balas/
├── Assets/                     # Recursos visuais (imagens, caixas, fonte retrô PressStart2P)
├── code/
│   ├── constantes.py           # Danos, vidas, velocidades, cores e parâmetros
│   ├── camera.py               # Câmera suave que acompanha o jogador
│   ├── cenario.py              # Plataformas, caixas, inimigos e pickups
│   ├── chefe.py                # IA e combate do chefe Lampião
│   ├── inimigo.py              # IA dos inimigos comuns
│   ├── jogador.py              # Física, bloqueio, cura e combate do protagonista
│   ├── projetil.py             # Projéteis do jogador, inimigos e chefe
│   ├── audio.py                # Música retrô e efeitos sonoros sintetizados
│   ├── menu.py                 # Menu principal e ranking
│   ├── score.py                # Pontuação e recordes
│   └── jogo.py                 # Loop principal, estados, cenário e HUD
├── main.py                     # Ponto de entrada da aplicação
├── ROTEIRO_ASSETS.md           # Guia de prompts prontos para geração de arte pixel art 16-bit
└── README.md                   # Este documento de acompanhamento e documentação
```

---

## ⚖️ Balanceamento Rápido (`constantes.py`)
Qualquer parâmetro do jogo pode ser alterado diretamente em `code/constantes.py` sem mexer na lógica:
* **Física:** `FORCA_PULO = -770.0` (calibrado para superar todas as plataformas altas).
* **Jogador:** `VIDA_MAX_JOGADOR = 100`, `REMEDIOS_INICIAIS = 5`, `CURA_REMEDIO = 35`, `DANO_PEIXEIRA = 35`, `DANO_BALA = 50`.
* **Inimigo Melee:** `INIMIGO_MELEE_VIDA = 60`, `INIMIGO_MELEE_VELOCIDADE = 140.0`, `INIMIGO_MELEE_TEMPO_RESPIRO = 0.90s`.
* **Inimigo Atirador:** `INIMIGO_RANGED_VIDA = 45`, `INIMIGO_RANGED_VELOCIDADE = 115.0`, `INIMIGO_RANGED_COOLDOWN_TIRO = 1.9s`.
* **Chefe Lampião:** 300 de vida; tiros em leque e esquivas mais frequentes na segunda fase.

---

## 🚩 Status Atual do Projeto (Onde Paramos)

### ✅ Concluído e Validado:
1. **Esqueleto Jogável 100% Funcional:** Física de plataforma estilo *Hollow Knight* sem jitter/flicker, com *Coyote Time*, *Jump Buffer*, pulo variável e sensor de solo estável.
2. **Fase Completa de 7.200 pixels:** 7 seções com abismos calculados, plataformas flutuantes, caixas de cobertura e itens de munição distribuídos.
3. **Mecânicas Avançadas do Herói:** Sistema de bloqueio com redução de dano (`W`), sistema de cura tático (`Q`) com limite de 5 remédios, ataque melee com peixeira e tiro de pistola.
4. **IA dos Inimigos Comuns:**
   * **Cangaceiro Melee:** Alterna o lado do flanqueio, antecipa a posição do jogador, sinaliza o golpe antes de investir e recua para abrir oportunidade de contra-ataque.
   * **Cangaceiro Atirador:** Mantém distância de combate, não dispara através de obstáculos, salta para buscar linha de tiro e tenta esquivar de projéteis do jogador.
5. **HUD Retrô Arcade:** Barras de vida, balas douradas, contador verde de remédios, indicador de defesa ativa e barra de progresso até a arena em tempo real.
6. **Fonte Pixel Arcade:** Integrada a fonte `PressStart2P.ttf` oficial.
7. **Áudio retrô:** Trilha original em loop e efeitos sintetizados para pulo, combate, dano, cura, coleta, caixas e finais, sem depender de arquivos externos.
8. **Chefe Lampião — primeira versão funcional:** Ativado ao entrar na arena, com duas fases de combate, tiros em leque, esquiva na fase final, barra de vida e vitória somente após ser derrotado.

---

### 🎯 Próximos Passos (Para dar continuidade futura):
1. **Balanceamento do Chefe Lampião:**
   * Testar dificuldade, dano por disparo, intervalos e oportunidades de contra-ataque durante a luta.
2. **Apresentação do Chefe:**
   * Adicionar falas/intimidações e aprimorar animações de ataque, dano, esquiva e derrota.
3. **Geração e Recorte dos Sprites Definitivos:**
   * Completar os sprites do protagonista e do chefe e integrar efeitos visuais de disparo/impacto que ainda não estão ligados ao jogo.
4. **Polimento das Telas Finais:**
   * Aprimorar as telas de vitória e derrota com mensagem temática e pontuação final.
5. **Compilação e Entrega do Trabalho:** executar `build_windows.bat` em um computador Windows. O script prepara o ambiente, compila com os assets e cria `ChuvaDeBalas-Windows.zip`, pronto para entrega.

---

## 📦 Build para Windows

Extraia o projeto no Windows e execute `build_windows.bat` (duplo clique ou pelo CMD). O script cria `.venv-build`, instala `requirements-build.txt`, gera a pasta `dist/ChuvaDeBalas/` com o executável e seus arquivos de suporte e empacota tudo em `ChuvaDeBalas-Windows.zip`.

O diretório `_internal/Assets/` dentro da build mantém a hierarquia esperada pelo carregador de recursos do PyInstaller. Envie o ZIP completo, não apenas o `.exe`.

---

## 🚀 Como Executar Localmente

```bash
cd chuva_de_balas
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```
*Ou diretamente via executável do ambiente virtual:*
```bash
.venv/bin/python main.py
```
