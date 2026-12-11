# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Painel: tela única com cards (sem menu).
"""

import customtkinter as ctk

from config import (AZUL, AZUL_CLARO, NAVY, CINZA, BRANCO, FUNDO_CLARO, VERDE,
                    VERMELHO, LARANJA, fonte)
import estatisticas
from tela_base import Tela
from tecnico.componentes import chip, tornar_clicavel
from tecnico.chamados import TelaChamados
from tecnico.cadastros import TelaCadastros
from tecnico.relatorios import TelaRelatorios
from tecnico.graficos import TelaGraficos
from tecnico.notificacoes import TelaNotificacoes
from tecnico.desempenho_ia import TelaDesempenhoIA
# A importação da Base de Conhecimento foi removida daqui
from tecnico.analise import TelaAnalise


class TelaPainel(Tela):
    def montar(self):
        tecnico = self.app.sessao["tecnico"]
        resumo = estatisticas.resumo()

        self.botao_voltar(self.app.ir_para_inicio, "Sair")
        ctk.CTkLabel(self.direita, text=f"Olá, {tecnico['nome'].title()}!",
                     text_color=NAVY, font=fonte(14, True)
                     ).place(relx=1.0, x=-26, y=24, anchor="ne")

        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        self.titulo(caixa, "Painel do técnico", "Escolha uma função.")

        # resumo rápido
        faixa = ctk.CTkFrame(caixa, fg_color=BRANCO)
        faixa.pack(fill="x", pady=(12, 6))
        resumo_chips = [
            ("Chamados abertos", resumo["abertos"], AZUL),
            ("Em atendimento", resumo["em_atendimento"], LARANJA),
            ("Urgentes pendentes", resumo["urgentes"], VERMELHO),
            ("Avisos não lidos", resumo["nao_lidas"], NAVY),
        ]
        for i, (rotulo, valor, cor) in enumerate(resumo_chips):
            faixa.grid_columnconfigure(i, weight=1, uniform="chip")
            chip(faixa, rotulo, valor, cor).grid(row=0, column=i, sticky="ew", padx=4)

        # cards — 3 colunas (voltando ao padrão original)
        grade = ctk.CTkFrame(caixa, fg_color=BRANCO)
        grade.pack(fill="both", expand=True, pady=(6, 0))
        for c in range(3):
            grade.grid_columnconfigure(c, weight=1, uniform="col")
        for r in range(3):
            grade.grid_rowconfigure(r, weight=1, uniform="lin")

        nao_lidas = resumo["nao_lidas"]
        cards = [
            ("☑", AZUL, "Chamados", "Consultar e atender", TelaChamados),
            ("⚙", NAVY, "Cadastros", "Clientes, usuários e computadores", TelaCadastros),
            ("▤", VERDE, "Relatórios", "Números e exportação", TelaRelatorios),
            ("◔", LARANJA, "Gráficos", "Chamados e problemas", TelaGraficos),
            ("✉", VERMELHO, "Notificações",
             f"{nao_lidas} não lida(s)" if nao_lidas else "Nenhuma nova", TelaNotificacoes),
            ("✦", AZUL, "Desempenho da IA", "Taxa de acerto", TelaDesempenhoIA),
            # O card da Base de Conhecimento foi removido daqui
            ("▦", VERDE, "Análise de dados", "Recorrências e padrões", TelaAnalise),
        ]
        for i, (icone, cor, titulo, sub, classe) in enumerate(cards):
            self._cartao(grade, i // 3, i % 3, icone, cor, titulo, sub, classe)

    def _cartao(self, pai, linha, coluna, icone, cor, titulo, sub, classe):
        cartao = ctk.CTkFrame(pai, fg_color=FUNDO_CLARO, corner_radius=16, height=120)
        cartao.grid(row=linha, column=coluna, sticky="nsew", padx=5, pady=5)
        miolo = ctk.CTkFrame(cartao, fg_color="transparent")
        miolo.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(miolo, text=icone, width=44, height=44, corner_radius=22,
                     fg_color=cor, text_color=BRANCO, font=fonte(20, True)).pack()
        ctk.CTkLabel(miolo, text=titulo, text_color=NAVY, font=fonte(13, True),
                     wraplength=118, justify="center").pack(pady=(6, 0))
        ctk.CTkLabel(miolo, text=sub, text_color=CINZA, font=fonte(10),
                     wraplength=118, justify="center").pack()
        tornar_clicavel(cartao, lambda c=classe: self.app.ir_para(c), FUNDO_CLARO, AZUL_CLARO)