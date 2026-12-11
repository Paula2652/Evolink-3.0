# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Análise de dados: as maiores recorrências de chamados.
"""

import customtkinter as ctk

from config import NAVY, CINZA, BRANCO, FUNDO_CLARO, AZUL, VERDE, VERMELHO, LARANJA, fonte
import estatisticas
from graficos_widgets import GraficoBarras, GraficoBarrasH
from tela_base import Tela
from tecnico.componentes import chip, cortar, rolagem


class TelaAnalise(Tela):
    def montar(self):
        self.botao_voltar()          # volta para o painel
        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        self.titulo(caixa, "Análise de dados",
                    "Recorrências: o que mais se repete nos chamados.")

        # ----- resumo no topo -----
        r = estatisticas.resumo_reincidencia()
        faixa = ctk.CTkFrame(caixa, fg_color=BRANCO)
        faixa.pack(fill="x", pady=(10, 6))
        tempo = r["tempo_medio"]
        if tempo is None:
            tempo_txt = "—"
        elif tempo < 1:
            tempo_txt = f"{round(tempo * 24)} h"
        elif tempo < 60:
            tempo_txt = f"{tempo:.1f} dias".replace(".", ",")
        else:
            tempo_txt = f"{tempo / 30:.1f} meses".replace(".", ",")
        kpis = [
            ("Chamados em PCs reincidentes",
             f"{r['pct_reincidentes']}%" if r["pct_reincidentes"] is not None else "—",
             VERMELHO),
            ("Computadores reincidentes", r["qtd_computadores_reincidentes"], LARANJA),
            ("Mais chamados em 1 PC", r["max_chamados_pc"], AZUL),
            ("Tempo médio entre chamados", tempo_txt, NAVY),
        ]
        for i, (rotulo, valor, cor) in enumerate(kpis):
            faixa.grid_columnconfigure(i, weight=1, uniform="kpi")
            chip(faixa, rotulo, valor, cor).grid(row=0, column=i, sticky="ew", padx=4)

        # ----- área rolável com os gráficos -----
        area = rolagem(caixa, max(200, self.app.ALTURA - 290))
        area.pack(fill="x", pady=(6, 0))
        area.grid_columnconfigure((0, 1), weight=1, uniform="g")
        e = self.app.escala

        # 1) Computadores com mais chamados
        pcs = estatisticas.reincidencia_por_computador(2)
        pcs_itens = [(cortar(p["descricao"], 38), p["total"]) for p in pcs[:8]]
        self._cartao(area, 0, 0, "Computadores com mais chamados",
                     lambda p: GraficoBarrasH(p, e, pcs_itens, 240, FUNDO_CLARO), 2)

        # 1b) Detalhe: cada PC reincidente e a causa mais comum
        if pcs:
            self._detalhe_pcs(area, 1, pcs[:5])

        # 2) Usuários que mais abrem chamados
        usuarios = estatisticas.reincidencia_por_usuario(2)
        u_itens = [(cortar(u["nome"], 32), u["total"]) for u in usuarios[:8]]
        self._cartao(area, 2, 0, "Usuários que mais abrem chamados",
                     lambda p: GraficoBarrasH(p, e, u_itens, 240, FUNDO_CLARO), 2)

        # 3) Reincidência exata (mesmo problema no mesmo computador)
        reinc = estatisticas.reincidencia_causa_por_computador(2)
        if reinc:
            itens = [(cortar(x["descricao"], 46), x["total"]) for x in reinc[:8]]
            self._cartao(area, 3, 0,
                         "Mesmo problema no mesmo computador (reincidência exata)",
                         lambda p: GraficoBarrasH(p, e, itens, 240, FUNDO_CLARO), 2)
        else:
            self._cartao_vazio(area, 3,
                               "Mesmo problema no mesmo computador (reincidência exata)",
                               "Ainda não há problemas repetidos no mesmo computador.")

        # 4) Clientes e dia da semana (lado a lado)
        clientes = estatisticas.reincidencia_por_cliente(2)
        cl_itens = [(cortar(n, 26), v) for n, v in clientes[:8]]
        self._cartao(area, 4, 0, "Clientes com mais chamados",
                     lambda p: GraficoBarrasH(p, e, cl_itens, 220, FUNDO_CLARO))
        dias = estatisticas.por_dia_semana()
        self._cartao(area, 4, 1, "Chamados por dia da semana",
                     lambda p: GraficoBarras(p, e, dias, 220, FUNDO_CLARO))

        # 5) Faixa horária
        horas = estatisticas.por_faixa_horaria()
        self._cartao(area, 5, 0, "Chamados por faixa de horário",
                     lambda p: GraficoBarras(p, e, horas, 200, FUNDO_CLARO), 2)

    # ----- pedaços reutilizáveis -----
    def _detalhe_pcs(self, pai, linha, pcs):
        cartao = ctk.CTkFrame(pai, fg_color=FUNDO_CLARO, corner_radius=14)
        cartao.grid(row=linha, column=0, columnspan=2, sticky="nsew", padx=4, pady=4)
        ctk.CTkLabel(cartao, text="Detalhe: computador reincidente → causa mais comum",
                     text_color=NAVY, font=fonte(13, True), anchor="w"
                     ).pack(fill="x", padx=14, pady=(10, 4))
        for p in pcs:
            linha_frame = ctk.CTkFrame(cartao, fg_color="transparent")
            linha_frame.pack(fill="x", padx=14, pady=1)
            ctk.CTkLabel(linha_frame, text=cortar(p["descricao"], 42),
                         text_color=NAVY, font=fonte(12), anchor="w"
                         ).pack(side="left")
            ctk.CTkLabel(linha_frame, text=f"{p['total']}×  •  {p['causa']}",
                         text_color=CINZA, font=fonte(11), anchor="e"
                         ).pack(side="right")

    def _cartao(self, pai, linha, coluna, titulo, criar, colspan=1):
        cartao = ctk.CTkFrame(pai, fg_color=FUNDO_CLARO, corner_radius=14)
        cartao.grid(row=linha, column=coluna, columnspan=colspan,
                    sticky="nsew", padx=4, pady=4)
        ctk.CTkLabel(cartao, text=titulo, text_color=NAVY, font=fonte(13, True),
                     anchor="w").pack(fill="x", padx=14, pady=(10, 0))
        criar(cartao).pack(fill="x", padx=10, pady=(4, 10))

    def _cartao_vazio(self, pai, linha, titulo, mensagem):
        cartao = ctk.CTkFrame(pai, fg_color=FUNDO_CLARO, corner_radius=14)
        cartao.grid(row=linha, column=0, columnspan=2, sticky="nsew", padx=4, pady=4)
        ctk.CTkLabel(cartao, text=titulo, text_color=NAVY, font=fonte(13, True),
                     anchor="w").pack(fill="x", padx=14, pady=(10, 0))
        ctk.CTkLabel(cartao, text=mensagem, text_color=CINZA, font=fonte(12), anchor="w"
                     ).pack(fill="x", padx=14, pady=(4, 14))