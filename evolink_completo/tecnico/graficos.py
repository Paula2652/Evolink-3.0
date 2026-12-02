# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Gráficos dos chamados e dos diagnósticos.
"""

import customtkinter as ctk

from config import NAVY, BRANCO, FUNDO_CLARO, VERDE, LARANJA, VERMELHO, AZUL, fonte
import estatisticas
from graficos_widgets import (GraficoBarras, GraficoBarrasH, GraficoLinha, GraficoRosca)
from tela_base import Tela
from tecnico.componentes import COR_SITUACAO, rolagem

COR_URGENCIAS = {"Alta": VERMELHO, "Média": LARANJA, "Baixa": VERDE}


class TelaGraficos(Tela):
    def montar(self):
        self.botao_voltar()          # volta para o painel
        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        self.titulo(caixa, "Gráficos", "Resumo visual dos chamados e dos diagnósticos.")

        area = rolagem(caixa, max(200, self.app.ALTURA - 190))
        area.pack(fill="x", pady=(10, 0))
        area.grid_columnconfigure((0, 1), weight=1, uniform="g")
        e = self.app.escala

        situacao = [(s, n, COR_SITUACAO[s]) for s, n in estatisticas.por_situacao()]
        urgencia = [(u, n, COR_URGENCIAS[u]) for u, n in estatisticas.por_urgencia()]
        problemas = [(nome, n, None) for nome, n in estatisticas.principais_causas(7)]
        clientes = [(nome, n, None) for nome, n in estatisticas.por_cliente()]
        resolvidos, viraram = estatisticas.diagnosticos_resolucao()
        diagnosticos = [("Resolvidos pelo passo a passo", resolvidos, VERDE),
                        ("Viraram chamado", viraram, LARANJA)]

        self._cartao(area, 0, 0, "Chamados por situação",
                     lambda p: GraficoRosca(p, e, situacao, 180, FUNDO_CLARO))
        self._cartao(area, 0, 1, "Chamados por urgência",
                     lambda p: GraficoBarras(p, e, urgencia, 180, FUNDO_CLARO))
        self._cartao(area, 1, 0, "Chamados por semana (últimas 8)",
                     lambda p: GraficoLinha(p, e, estatisticas.por_semana(8), 180, FUNDO_CLARO), 2)
        self._cartao(area, 2, 0, "Problemas mais frequentes",
                     lambda p: GraficoBarrasH(p, e, problemas, 230, FUNDO_CLARO), 2)
        self._cartao(area, 3, 0, "Chamados por cliente",
                     lambda p: GraficoBarrasH(p, e, clientes, 130, FUNDO_CLARO))
        self._cartao(area, 3, 1, "Diagnósticos: resolveu ou virou chamado?",
                     lambda p: GraficoRosca(p, e, diagnosticos, 130, FUNDO_CLARO))

    def _cartao(self, pai, linha, coluna, titulo, criar, colspan=1):
        cartao = ctk.CTkFrame(pai, fg_color=FUNDO_CLARO, corner_radius=14)
        cartao.grid(row=linha, column=coluna, columnspan=colspan, sticky="nsew", padx=4, pady=4)
        ctk.CTkLabel(cartao, text=titulo, text_color=NAVY, font=fonte(13, True),
                     anchor="w").pack(fill="x", padx=14, pady=(10, 0))
        criar(cartao).pack(fill="x", padx=10, pady=(4, 10))
