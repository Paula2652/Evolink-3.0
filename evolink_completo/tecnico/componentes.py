# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Pecinhas usadas em várias telas do técnico.
"""

import customtkinter as ctk

from config import (AZUL, AZUL_HOVER, AZUL_CLARO, NAVY, CINZA, BRANCO, FUNDO_CLARO,
                    VERDE, LARANJA, fonte)

COR_SITUACAO = {"Aberto": AZUL, "Em atendimento": LARANJA, "Resolvido": VERDE}


def cortar(texto, limite):
    return texto if len(texto) <= limite else texto[:limite - 1] + "…"


def selo(pai, texto, cor, largura=64):
    """Etiqueta colorida (urgência, situação)."""
    return ctk.CTkLabel(pai, text=texto, text_color=BRANCO, fg_color=cor, corner_radius=10,
                        font=fonte(11, True), width=largura, height=22)


def chip(pai, rotulo, valor, cor=NAVY):
    """Cartãozinho com um número grande e um texto embaixo."""
    cartao = ctk.CTkFrame(pai, fg_color=FUNDO_CLARO, corner_radius=12)
    ctk.CTkLabel(cartao, text=str(valor), text_color=cor,
                 font=fonte(20, True)).pack(padx=12, pady=(8, 0))
    ctk.CTkLabel(cartao, text=rotulo, text_color=CINZA,
                 font=fonte(11)).pack(padx=12, pady=(0, 8))
    return cartao


def rolagem(pai, altura):
    return ctk.CTkScrollableFrame(pai, fg_color=BRANCO, corner_radius=0, height=altura)


def rotulo(pai, texto):
    return ctk.CTkLabel(pai, text=texto, text_color=CINZA, font=fonte(11, True), anchor="w")


def entrada(pai, placeholder="", largura=140, mostrar=None):
    args = dict(width=largura, height=32, corner_radius=14, border_width=2,
                border_color=AZUL, fg_color=BRANCO, text_color=NAVY,
                placeholder_text=placeholder, font=fonte(12))
    if mostrar:
        args["show"] = mostrar
    return ctk.CTkEntry(pai, **args)


def menu(pai, valores, largura=140, comando=None):
    return ctk.CTkOptionMenu(
        pai, values=list(valores) or ["—"], width=largura, height=32, corner_radius=14,
        fg_color=FUNDO_CLARO, button_color=AZUL, button_hover_color=AZUL_HOVER,
        text_color=NAVY, dropdown_fg_color=BRANCO, dropdown_text_color=NAVY,
        dropdown_hover_color=AZUL_CLARO, font=fonte(12), dropdown_font=fonte(12),
        command=comando)


def botao(pai, texto, comando, cor=AZUL, hover=AZUL_HOVER, largura=200, altura=38):
    return ctk.CTkButton(pai, text=texto, command=comando, width=largura, height=altura,
                         corner_radius=altura // 2, fg_color=cor, hover_color=hover,
                         text_color=BRANCO, font=fonte(13, True))


def campo(pai, linha, coluna, texto, widget, colspan=1):
    """Coloca um rótulo e, logo abaixo, o campo (use grid no frame 'pai')."""
    rotulo(pai, texto).grid(row=linha * 2, column=coluna, columnspan=colspan,
                            sticky="w", padx=4, pady=(4, 0))
    widget.grid(row=linha * 2 + 1, column=coluna, columnspan=colspan,
                sticky="ew", padx=4, pady=(0, 2))


def tornar_clicavel(quadro, comando, cor_normal=FUNDO_CLARO, cor_hover=AZUL_CLARO):
    """Faz um quadro inteiro (e tudo que está dentro dele) responder ao clique
    e mudar de cor quando o mouse passa por cima."""
    descendentes = []

    def coletar(widget):
        for filho in widget.winfo_children():
            if isinstance(filho, ctk.CTkBaseClass):
                descendentes.append(filho)
                coletar(filho)

    def pintar(cor):
        quadro.configure(fg_color=cor)
        for filho in descendentes:
            filho.configure(bg_color=cor)

    def entrar(_evento=None):
        pintar(cor_hover)

    def sair(_evento=None):
        x, y = quadro.winfo_pointerxy()
        dentro = quadro.winfo_containing(x, y)
        if dentro is not None and str(dentro).startswith(str(quadro)):
            return
        pintar(cor_normal)

    def ligar(widget):
        widget.bind("<Button-1>", lambda _e: comando(), add="+")
        widget.bind("<Enter>", entrar, add="+")
        widget.bind("<Leave>", sair, add="+")

    coletar(quadro)
    ligar(quadro)
    for filho in descendentes:
        ligar(filho)
