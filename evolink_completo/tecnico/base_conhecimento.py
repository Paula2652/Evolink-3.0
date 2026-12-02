# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Base de conhecimento: causas e passo a passo das soluções.
"""

import unicodedata

import customtkinter as ctk

from config import AZUL, AZUL_CLARO, NAVY, CINZA, BRANCO, FUNDO_CLARO, COR_URGENCIA, fonte
from dados import CHAMADOS, PROBLEMAS
from tela_base import Tela
from tecnico.componentes import cortar, entrada, rolagem


def _sem_acento(texto):
    base = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in base if unicodedata.category(c) != "Mn")


class TelaBaseConhecimento(Tela):
    def montar(self):
        self.botao_voltar()          # volta para o painel
        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        self.titulo(caixa, "Base de conhecimento",
                    "Causas e soluções que a IA usa. Clique em uma causa para ver o passo a passo.")

        self.busca = entrada(caixa, "Buscar causa ou categoria…", 300)
        self.busca.pack(anchor="w", pady=(10, 8))
        self.busca.bind("<KeyRelease>", lambda _e: self._preencher_lista())

        altura = max(150, self.app.ALTURA - 250)
        paineis = ctk.CTkFrame(caixa, fg_color=BRANCO)
        paineis.pack(fill="x")
        paineis.grid_columnconfigure(0, weight=2, uniform="p")
        paineis.grid_columnconfigure(1, weight=3, uniform="p")

        self.lista = rolagem(paineis, altura)
        self.lista.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.detalhe = ctk.CTkTextbox(paineis, height=altura, corner_radius=12, border_width=2,
                                      border_color=AZUL, fg_color=FUNDO_CLARO, text_color=NAVY,
                                      font=fonte(12), wrap="word")
        self.detalhe.grid(row=0, column=1, sticky="nsew")
        self._mostrar_texto("Escolha uma causa na lista ao lado.")
        self._preencher_lista()

    def _preencher_lista(self):
        termo = _sem_acento(self.busca.get().strip())
        for filho in self.lista.winfo_children():
            filho.destroy()
        achou = False
        for problema in PROBLEMAS:
            if termo and termo not in _sem_acento(problema["nome"] + " " + problema["categoria"]):
                continue
            achou = True
            ctk.CTkButton(
                self.lista, text=cortar(problema["nome"], 34), anchor="w", height=34,
                corner_radius=10, fg_color=FUNDO_CLARO, hover_color=AZUL_CLARO,
                text_color=NAVY, font=fonte(12, True), border_width=0,
                command=lambda p=problema: self._abrir(p)).pack(fill="x", pady=2)
        if not achou:
            ctk.CTkLabel(self.lista, text="Nenhuma causa encontrada.", text_color=CINZA,
                         font=fonte(12)).pack(pady=14)

    def _mostrar_texto(self, texto):
        self.detalhe.configure(state="normal")
        self.detalhe.delete("1.0", "end")
        self.detalhe.insert("1.0", texto)
        self.detalhe.configure(state="disabled")

    def _abrir(self, problema):
        total = sum(1 for c in CHAMADOS if c["id_causa"] == problema["id_causa"])
        linhas = [problema["nome"], "",
                  f"Categoria: {problema['categoria']}   •   Urgência: {problema['urgencia']}",
                  f"Chamados com esta causa: {total}", "", "PASSO A PASSO"]
        linhas += [f"{i}. {passo}" for i, passo in enumerate(problema["passos"], start=1)]
        linhas += ["", "ATENÇÃO", problema["atencao"], "", "DICAS PARA NÃO VOLTAR"]
        linhas += [f"• {dica}" for dica in problema["dicas"]]
        self._mostrar_texto("\n".join(linhas))
