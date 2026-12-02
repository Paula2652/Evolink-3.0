# -*- coding: utf-8 -*-
"""
EvoLink (usuário) - Possíveis causas do problema.
"""

import customtkinter as ctk

from config import AZUL, NAVY, NAVY_HOVER, CINZA, BRANCO, FUNDO_CLARO, AZUL_CLARO, fonte
from tela_base import Tela
from usuario.solucao import TelaSolucao
from usuario.chamado import TelaChamado


# ======================================================================
# 4) Possíveis causas
# ======================================================================
class TelaCausas(Tela):
    def montar(self):
        sessao = self.app.sessao
        causas = sessao["causas"]

        self.botao_voltar()          # volta para o diagnóstico (o texto fica salvo)

        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))

        self.titulo(caixa, "Possíveis causas",
                    "Clique em uma causa para ver o passo a passo." if causas
                    else "Não encontrei causas parecidas com o que você escreveu.")

        resumo = sessao["texto"].replace("\n", " ")
        if len(resumo) > 110:
            resumo = resumo[:110] + "..."
        ctk.CTkLabel(caixa, text=f"Você escreveu: “{resumo}”", text_color=CINZA,
                     font=fonte(12), anchor="w", justify="left", wraplength=600
                     ).pack(fill="x", pady=(8, 12))

        for causa in causas:
            self._cartao_causa(caixa, causa)

        ctk.CTkButton(caixa, text="Nenhuma dessas?  Abrir chamado direto",
                      height=42, corner_radius=21, fg_color=NAVY,
                      hover_color=NAVY_HOVER, text_color=BRANCO, font=fonte(14, True),
                      command=self._chamado_direto).pack(anchor="w", pady=(10, 0))

    def _cartao_causa(self, pai, causa):
        cartao = ctk.CTkFrame(pai, fg_color=FUNDO_CLARO, corner_radius=14)
        cartao.pack(fill="x", pady=4)
        cartao.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(cartao, text=causa["nome"], anchor="w", height=48,
                      corner_radius=14, fg_color="transparent", hover_color=AZUL_CLARO,
                      text_color=NAVY, font=fonte(15, True),
                      command=lambda c=causa: self._abrir_causa(c)
                      ).grid(row=0, column=0, sticky="ew", padx=(4, 8), pady=4)

        barra = ctk.CTkProgressBar(cartao, width=130, height=10, corner_radius=5,
                                   fg_color="#D2DFFA", progress_color=AZUL)
        barra.set(causa["probabilidade"] / 100)
        barra.grid(row=0, column=1, padx=(0, 8))
        ctk.CTkLabel(cartao, text=f"{causa['probabilidade']}%", text_color=NAVY,
                     font=fonte(14, True), width=44).grid(row=0, column=2, padx=(0, 14))

    def _abrir_causa(self, causa):
        self.app.sessao["causa"] = causa
        self.app.ir_para(TelaSolucao)

    def _chamado_direto(self):
        self.app.sessao["causa"] = None
        self.app.ir_para(TelaChamado)
