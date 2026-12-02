# -*- coding: utf-8 -*-
"""
EvoLink - Tela base: cenário com o robô à esquerda + faixa azul + conteúdo à direita.
Todas as telas herdam desta.
"""

import customtkinter as ctk
from PIL import Image, ImageOps

from config import AZUL, NAVY, CINZA, BRANCO, FUNDO_CLARO, BASE_LARGURA, fonte
from imagens import abrir_imagem


class Tela(ctk.CTkFrame):
    # Largura do cenário numa janela de 1000 de largura. Em janelas maiores
    # ou menores ele cresce e encolhe na mesma proporção.
    LARGURA_ESQUERDA = 300

    def __init__(self, app):
        super().__init__(app.container, corner_radius=0, fg_color=BRANCO)
        self.app = app
        self.largura_esquerda = int(app.LARGURA * self.LARGURA_ESQUERDA / BASE_LARGURA)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(2, weight=1)

        self._criar_lado_esquerdo()
        ctk.CTkFrame(self, width=6, height=app.ALTURA, corner_radius=0,
                     fg_color=AZUL).grid(row=0, column=1, sticky="ns")

        self.direita = ctk.CTkFrame(self, corner_radius=0, fg_color=BRANCO)
        self.direita.grid(row=0, column=2, sticky="nsew")
        self.montar()

    def _criar_lado_esquerdo(self):
        largura, altura = self.largura_esquerda, self.app.ALTURA
        quadro = ctk.CTkFrame(self, width=largura, height=altura,
                              corner_radius=0, fg_color=NAVY)
        quadro.grid(row=0, column=0, sticky="nsew")
        quadro.grid_propagate(False)

        # corta a imagem para preencher o espaço, mantendo o robô à esquerda
        esc = self.app.escala
        tamanho_px = (max(1, int(largura * esc)), max(1, int(altura * esc)))
        foto = ImageOps.fit(abrir_imagem("fundo"), tamanho_px,
                            method=Image.LANCZOS, centering=(0.0, 0.5))
        self.img_fundo = ctk.CTkImage(light_image=foto, dark_image=foto,
                                      size=(largura, altura))
        ctk.CTkLabel(quadro, text="", image=self.img_fundo).place(x=0, y=0)

    def montar(self):
        """Cada tela preenche o lado direito aqui."""

    # ----- ajuda para telas que mudam de tamanho -----
    def largura_direita(self):
        """Largura (em unidades de desenho) da área da direita."""
        return self.app.LARGURA - self.largura_esquerda - 6

    def estado(self):
        """Guarda o que a pessoa já digitou, antes de a tela ser redesenhada."""
        return {}

    def restaurar(self, estado):
        """Devolve o que foi guardado em estado()."""

    # ----- peças usadas em várias telas -----
    def botao_voltar(self, comando=None, texto="←  Voltar"):
        botao = ctk.CTkButton(
            self.direita, text=texto, width=104, height=34, corner_radius=17,
            fg_color=BRANCO, hover_color=FUNDO_CLARO, text_color=AZUL,
            border_width=2, border_color=AZUL, font=fonte(13, True),
            command=comando or self.app.voltar)
        botao.place(x=22, y=18)
        return botao

    def titulo(self, pai, texto, subtitulo=None):
        ctk.CTkLabel(pai, text=texto, text_color=NAVY, font=fonte(26, True),
                     anchor="w").pack(fill="x")
        if subtitulo:
            ctk.CTkLabel(pai, text=subtitulo, text_color=CINZA, font=fonte(14),
                         anchor="w", justify="left",
                         wraplength=max(300, self.largura_direita() - 100)
                         ).pack(fill="x", pady=(2, 0))