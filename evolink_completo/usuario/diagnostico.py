# -*- coding: utf-8 -*-
"""
EvoLink (usuário) - Diagnóstico: a pessoa escolhe o problema em uma lista.
"""

import customtkinter as ctk

from config import (AZUL, AZUL_HOVER, NAVY, NAVY_HOVER, CINZA, BRANCO, FUNDO_CLARO,
                    AZUL_CLARO, COR_URGENCIA, fonte)
from dados import PROBLEMAS
from tela_base import Tela
from usuario.solucao import TelaSolucao
from usuario.chamado import TelaChamado
from usuario.meus_chamados import TelaMeusChamados, em_andamento


# ======================================================================
# 3) Lista dos problemas mais frequentes
# ======================================================================
class TelaDiagnostico(Tela):
    def montar(self):
        usuario = self.app.sessao["usuario"]
        pc = usuario["computador"]

        self.botao_voltar()          # volta para o login
        ctk.CTkLabel(self.direita, text=f"Olá, {usuario['nome'].split()[0]}!",
                     text_color=NAVY, font=fonte(14, True)
                     ).place(relx=1.0, x=-26, y=24, anchor="ne")

        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))

        self.titulo(caixa, "Qual é o problema?",
                    "Escolha na lista o problema que mais se parece com o seu.")

        ctk.CTkLabel(
            caixa, anchor="w", text_color=CINZA, font=fonte(12),
            text=(f"Seu computador:  {pc['marca']} {pc['modelo']}  •  "
                  f"{pc['sistema_operacional']}  •  IP {pc['ip']}")
        ).pack(fill="x", pady=(8, 8))

        lista = ctk.CTkScrollableFrame(caixa, fg_color=BRANCO, corner_radius=0,
                                       height=max(150, self.app.ALTURA - 300))
        lista.pack(fill="x")
        for problema in PROBLEMAS:
            self._cartao_problema(lista, problema)

        rodape = ctk.CTkFrame(caixa, fg_color=BRANCO)
        rodape.pack(fill="x", pady=(10, 0))
        ctk.CTkButton(rodape, text="Meu problema não está na lista  →  Abrir chamado",
                      width=380, height=42, corner_radius=21, fg_color=NAVY,
                      hover_color=NAVY_HOVER, text_color=BRANCO, font=fonte(14, True),
                      command=self._chamado_direto).pack(side="left")
        abertos = em_andamento(usuario)
        ctk.CTkButton(rodape, width=170, height=42, corner_radius=21, fg_color=AZUL,
                      hover_color=AZUL_HOVER, text_color=BRANCO, font=fonte(14, True),
                      text=f"Meus chamados ({abertos})" if abertos else "Meus chamados",
                      command=lambda: self.app.ir_para(TelaMeusChamados)
                      ).pack(side="left", padx=(10, 0))

    def _cartao_problema(self, pai, problema):
        cartao = ctk.CTkFrame(pai, fg_color=FUNDO_CLARO, corner_radius=14)
        cartao.pack(fill="x", pady=3, padx=(0, 6))
        cartao.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(cartao, text=problema["nome"], anchor="w", height=46,
                      corner_radius=14, fg_color="transparent", hover_color=AZUL_CLARO,
                      text_color=NAVY, font=fonte(14, True),
                      command=lambda p=problema: self._abrir_problema(p)
                      ).grid(row=0, column=0, sticky="ew", padx=(4, 8), pady=4)

        ctk.CTkLabel(cartao, text=problema["categoria"], text_color=CINZA,
                     font=fonte(11), width=80).grid(row=0, column=1, padx=(0, 6))
        ctk.CTkLabel(cartao, text=problema["urgencia"], text_color=BRANCO,
                     fg_color=COR_URGENCIA[problema["urgencia"]], corner_radius=10,
                     font=fonte(11, True), width=54
                     ).grid(row=0, column=2, padx=(0, 12))

    def _abrir_problema(self, problema):
        self.app.sessao["causa"] = problema
        self.app.sessao["texto"] = problema["nome"]
        self.app.ir_para(TelaSolucao)

    def _chamado_direto(self):
        self.app.sessao["causa"] = None
        self.app.sessao["texto"] = ""
        self.app.ir_para(TelaChamado)