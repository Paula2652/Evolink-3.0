# -*- coding: utf-8 -*-
"""
EvoLink - Cores e fonte usadas em todas as telas.
"""

import customtkinter as ctk


# Tamanho "de desenho" das telas. Tudo foi pensado para 1000 x 600 e o
# sistema amplia ou reduz o conjunto (letras, botões, imagens) conforme a janela.
BASE_LARGURA = 1000
BASE_ALTURA = 600

AZUL = "#1E6FFF"
AZUL_HOVER = "#1559D6"
NAVY = "#0B1F6B"
NAVY_HOVER = "#16318F"
CINZA = "#5A6785"
BRANCO = "#FFFFFF"
FUNDO_CLARO = "#F2F6FF"      # fundo dos cartões
AZUL_CLARO = "#E1EBFF"       # hover dos cartões
VERDE = "#1E9E5A"
VERDE_HOVER = "#177A46"
VERMELHO = "#D93025"
LARANJA = "#F29900"

COR_URGENCIA = {"Alta": VERMELHO, "Média": LARANJA, "Baixa": VERDE}


def fonte(tamanho, negrito=False):
    # o customtkinter aumenta/diminui as fontes sozinho junto com a janela
    return ctk.CTkFont(family="Segoe UI", size=tamanho,
                       weight="bold" if negrito else "normal")