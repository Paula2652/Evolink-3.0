# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Desempenho da IA: compara a causa sugerida com a causa real.
"""

import customtkinter as ctk

from config import NAVY, CINZA, BRANCO, FUNDO_CLARO, VERDE, VERMELHO, AZUL, fonte
import estatisticas
from graficos_widgets import GraficoBarrasH, GraficoRosca
from tela_base import Tela
from tecnico.componentes import chip, rolagem


def _pct(valor):
    return f"{valor}%" if valor is not None else "—"


class TelaDesempenhoIA(Tela):
    def montar(self):
        d = estatisticas.desempenho_ia()
        self.botao_voltar()          # volta para o painel
        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        self.titulo(caixa, "Desempenho da IA",
                    "Compara a causa sugerida com a causa real informada ao fechar o chamado.")

        area = rolagem(caixa, max(200, self.app.ALTURA - 200))
        area.pack(fill="x", pady=(10, 0))
        area.grid_columnconfigure((0, 1, 2), weight=1, uniform="k")
        e = self.app.escala

        kpis = [("Acerto da causa", _pct(d["taxa_causa"]), VERDE),
                ("Acerto da urgência", _pct(d["taxa_urgencia"]), AZUL),
                ("Chamados avaliados", d["avaliados"], NAVY)]
        for i, (rotulo, valor, cor) in enumerate(kpis):
            chip(area, rotulo, valor, cor).grid(row=0, column=i, sticky="nsew", padx=4, pady=4)

        erros = d["avaliados"] - d["acertos"]
        urg_erros = d["urgencia_avaliados"] - d["urgencia_acertos"]
        self._cartao(area, 1, 0, "Causa: a IA acertou?",
                     lambda p: GraficoRosca(p, e, [("Acertou", d["acertos"], VERDE),
                                                   ("Errou", erros, VERMELHO)], 130, FUNDO_CLARO))
        self._cartao(area, 1, 1, "Urgência: o técnico manteve?",
                     lambda p: GraficoRosca(p, e, [("Manteve", d["urgencia_acertos"], VERDE),
                                                   ("Mudou", urg_erros, VERMELHO)], 130, FUNDO_CLARO))
        por_causa = [(nome, pct, None) for nome, pct in estatisticas.acerto_por_causa(2)[:7]]
        self._cartao(area, 2, 0, "Acerto por causa (mínimo de 2 chamados; entre parênteses, quantos)",
                     lambda p: GraficoBarrasH(p, e, por_causa, 220, FUNDO_CLARO, sufixo="%"), 2)

    def _cartao(self, pai, linha, coluna, titulo, criar, colspan=1):
        cartao = ctk.CTkFrame(pai, fg_color=FUNDO_CLARO, corner_radius=14)
        cartao.grid(row=linha, column=coluna, columnspan=colspan, sticky="nsew", padx=4, pady=4)
        ctk.CTkLabel(cartao, text=titulo, text_color=NAVY, font=fonte(13, True),
                     anchor="w").pack(fill="x", padx=14, pady=(10, 0))
        criar(cartao).pack(fill="x", padx=10, pady=(4, 10))
