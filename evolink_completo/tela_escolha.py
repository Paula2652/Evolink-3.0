# -*- coding: utf-8 -*-
"""
EvoLink - Primeira tela: "Quem é você?" (Sou usuário / Sou técnico).
"""

import customtkinter as ctk

from config import AZUL, AZUL_HOVER, NAVY, NAVY_HOVER, CINZA, BRANCO, fonte
from imagens import abrir_imagem
from tela_base import Tela


class TelaEscolha(Tela):
    LARGURA_ESQUERDA = 560

    def montar(self):
        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.place(relx=0.5, rely=0.5, anchor="center")

        # Logo
        logo = abrir_imagem("logo")
        largura = 190
        altura = int(largura * logo.height / logo.width)
        self.img_logo = ctk.CTkImage(light_image=logo, dark_image=logo, size=(largura, altura))
        ctk.CTkLabel(caixa, text="", image=self.img_logo).pack(pady=(0, 14))

        # Título
        ctk.CTkLabel(caixa, text="Quem é você?", text_color=NAVY,
                     font=fonte(28, True)).pack()
        ctk.CTkLabel(caixa, text="Escolha como deseja entrar", text_color=CINZA,
                     font=fonte(14)).pack(pady=(2, 20))

        # Botão: Sou usuário
        ctk.CTkButton(caixa, text="Sou usuário", width=320, height=54, corner_radius=27,
                      fg_color=AZUL, hover_color=AZUL_HOVER, text_color=BRANCO,
                      font=fonte(18, True),
                      command=lambda: self.app.escolher_perfil("usuario")).pack()
        ctk.CTkLabel(caixa, text="Descrever um problema e abrir chamados", text_color=CINZA,
                     font=fonte(12)).pack(pady=(5, 16))

        # Botão: Sou técnico
        ctk.CTkButton(caixa, text="Sou técnico", width=320, height=54, corner_radius=27,
                      fg_color=NAVY, hover_color=NAVY_HOVER, text_color=BRANCO,
                      font=fonte(18, True),
                      command=lambda: self.app.escolher_perfil("tecnico")).pack()
        ctk.CTkLabel(caixa, text="Atender chamados e gerenciar o sistema", text_color=CINZA,
                     font=fonte(12)).pack(pady=(5, 0))

        # Rodapé
        ctk.CTkLabel(self.direita, text="EvoLink  |  Suporte técnico inteligente",
                     text_color=CINZA, font=fonte(11)
                     ).place(relx=0.5, rely=0.96, anchor="center")
