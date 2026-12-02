# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Relatórios: números gerais e exportação para CSV.
"""

import csv
from datetime import datetime

import customtkinter as ctk
from tkinter import filedialog, messagebox

from config import NAVY, CINZA, BRANCO, FUNDO_CLARO, VERDE, VERDE_HOVER, COR_URGENCIA, fonte
import estatisticas
from tela_base import Tela
from tecnico.componentes import botao, chip, cortar, rolagem


class TelaRelatorios(Tela):
    def montar(self):
        r = estatisticas.resumo()
        self.botao_voltar()          # volta para o painel
        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        self.titulo(caixa, "Relatórios", "Números gerais do atendimento.")

        area = rolagem(caixa, max(200, self.app.ALTURA - 190))
        area.pack(fill="x", pady=(10, 0))
        area.grid_columnconfigure((0, 1, 2), weight=1, uniform="k")

        sem_chamado = r["resolvidos_sem_chamado"]
        kpis = [
            ("Total de chamados", r["total"]),
            ("Em aberto (abertos + em atendimento)", r["abertos"] + r["em_atendimento"]),
            ("Resolvidos", r["resolvidos"]),
            ("Tempo médio para resolver", estatisticas.formatar_horas(r["tempo_medio"])),
            ("Diagnósticos feitos", r["diagnosticos"]),
            ("Resolvidos sem chamado", f"{sem_chamado}%" if sem_chamado is not None else "—"),
        ]
        for i, (rotulo, valor) in enumerate(kpis):
            c = chip(area, rotulo, valor)
            c.grid(row=i // 3, column=i % 3, sticky="nsew", padx=4, pady=4)
            for filho in c.winfo_children()[1:]:
                filho.configure(wraplength=150)

        area.grid_columnconfigure((0, 1, 2), weight=1)
        tabelas = ctk.CTkFrame(area, fg_color=BRANCO)
        tabelas.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(6, 0))
        tabelas.grid_columnconfigure((0, 1), weight=1, uniform="t")
        self._tabela(tabelas, 0, 0, "Chamados por situação", estatisticas.por_situacao())
        self._tabela(tabelas, 0, 1, "Chamados por urgência", estatisticas.por_urgencia())
        self._tabela(tabelas, 1, 0, "Principais problemas", estatisticas.principais_causas(5))
        self._tabela(tabelas, 1, 1, "Chamados por cliente", estatisticas.por_cliente())
        self._tabela(tabelas, 2, 0, "Chamados por técnico", estatisticas.por_tecnico())

        botao(caixa, "Exportar chamados (CSV)", self._exportar, VERDE, VERDE_HOVER, 240, 40
              ).pack(anchor="w", pady=(10, 0))

    def _tabela(self, pai, linha, coluna, titulo, itens):
        cartao = ctk.CTkFrame(pai, fg_color=FUNDO_CLARO, corner_radius=12)
        cartao.grid(row=linha, column=coluna, sticky="nsew", padx=4, pady=4)
        ctk.CTkLabel(cartao, text=titulo, text_color=NAVY, font=fonte(13, True),
                     anchor="w").pack(fill="x", padx=14, pady=(8, 2))
        for rotulo, valor in itens:
            quadro = ctk.CTkFrame(cartao, fg_color="transparent")
            quadro.pack(fill="x", padx=14, pady=1)
            ctk.CTkLabel(quadro, text=cortar(rotulo, 30), text_color=NAVY,
                         font=fonte(12), anchor="w").pack(side="left")
            ctk.CTkLabel(quadro, text=str(valor), text_color=COR_URGENCIA.get(rotulo, NAVY),
                         font=fonte(12, True)).pack(side="right")
        ctk.CTkFrame(cartao, height=6, fg_color=FUNDO_CLARO).pack()

    def _exportar(self):
        caminho = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("Planilha CSV", "*.csv")],
            initialfile=f"relatorio_chamados_{datetime.now():%Y%m%d}.csv",
            title="Salvar relatório de chamados")
        if not caminho:
            return
        try:
            with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:
                csv.writer(arquivo, delimiter=";").writerows(estatisticas.linhas_exportacao())
        except OSError as erro:
            messagebox.showerror("EvoLink", f"Não foi possível salvar o arquivo.\n{erro}")
            return
        messagebox.showinfo("EvoLink", f"Relatório salvo em:\n{caminho}")
