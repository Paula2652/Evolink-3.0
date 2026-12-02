# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Relatórios: números gerais e exportação para PDF.
"""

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

        # botão de exportar PDF: fixo, grande e logo abaixo do título (sempre visível)
        barra = ctk.CTkFrame(caixa, fg_color=FUNDO_CLARO, corner_radius=12)
        barra.pack(fill="x", pady=(6, 0))
        ctk.CTkLabel(barra, text="Quer levar estes números com você? Gere o relatório completo em PDF.",
                     text_color=NAVY, font=fonte(13), anchor="w"
                     ).pack(side="left", padx=16, pady=10)
        botao(barra, "📄  Exportar PDF", self._exportar, VERDE, VERDE_HOVER, 200, 44
              ).pack(side="right", padx=12, pady=8)

        area = rolagem(caixa, max(200, self.app.ALTURA - 260))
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
        try:
            import reportlab  # noqa: F401
        except ImportError:
            messagebox.showerror(
                "EvoLink",
                "Para exportar em PDF é preciso instalar a biblioteca reportlab.\n\n"
                "No terminal, execute:\n    pip install reportlab\n\n"
                "Depois abra o EvoLink novamente.")
            return
        caminho = filedialog.asksaveasfilename(
            defaultextension=".pdf", filetypes=[("Documento PDF", "*.pdf")],
            initialfile=f"relatorio_chamados_{datetime.now():%Y%m%d}.pdf",
            title="Salvar relatório em PDF")
        if not caminho:
            return
        try:
            self._gerar_pdf(caminho)
        except Exception as erro:  # noqa: BLE001
            messagebox.showerror("EvoLink", f"Não foi possível salvar o PDF.\n{erro}")
            return
        messagebox.showinfo("EvoLink", f"Relatório salvo em:\n{caminho}")

    def _gerar_pdf(self, caminho):
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import cm
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

        azul = colors.HexColor("#1E6FFF")
        navy = colors.HexColor("#0B1F6B")
        claro = colors.HexColor("#F2F6FF")
        base = getSampleStyleSheet()
        h1 = ParagraphStyle("h1", parent=base["Title"], textColor=navy, alignment=0, fontSize=20)
        h2 = ParagraphStyle("h2", parent=base["Heading2"], textColor=navy, fontSize=13, spaceBefore=10)
        txt = ParagraphStyle("txt", parent=base["Normal"], fontSize=8, leading=10)
        txt_cab = ParagraphStyle("cab", parent=txt, textColor=colors.white, fontName="Helvetica-Bold")

        def tabela(dados, larguras=None, cabecalho=True):
            t = Table(dados, colWidths=larguras, repeatRows=1 if cabecalho else 0)
            estilo = [("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#C9D3EA")),
                      ("VALIGN", (0, 0), (-1, -1), "TOP"),
                      ("FONTSIZE", (0, 0), (-1, -1), 9),
                      ("ROWBACKGROUNDS", (0, 1 if cabecalho else 0), (-1, -1), [colors.white, claro])]
            if cabecalho:
                estilo += [("BACKGROUND", (0, 0), (-1, 0), azul), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                           ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]
            t.setStyle(TableStyle(estilo))
            return t

        r = estatisticas.resumo()
        sem = r["resolvidos_sem_chamado"]
        historia = [
            Paragraph("EvoLink - Relatório de atendimento", h1),
            Paragraph(f"Gerado em {datetime.now():%d/%m/%Y às %H:%M}", base["Normal"]),
            Spacer(1, 10),
            Paragraph("Resumo geral", h2),
            tabela([["Indicador", "Valor"],
                    ["Total de chamados", str(r["total"])],
                    ["Em aberto (abertos + em atendimento)", str(r["abertos"] + r["em_atendimento"])],
                    ["Resolvidos", str(r["resolvidos"])],
                    ["Tempo médio para resolver", str(estatisticas.formatar_horas(r["tempo_medio"]))],
                    ["Diagnósticos feitos", str(r["diagnosticos"])],
                    ["Resolvidos sem chamado", f"{sem}%" if sem is not None else "-"]],
                   [10 * cm, 4 * cm]),
        ]
        for titulo, itens in [("Chamados por situação", estatisticas.por_situacao()),
                              ("Chamados por urgência", estatisticas.por_urgencia()),
                              ("Principais problemas", estatisticas.principais_causas(5)),
                              ("Chamados por cliente", estatisticas.por_cliente()),
                              ("Chamados por técnico", estatisticas.por_tecnico())]:
            historia.append(Paragraph(titulo, h2))
            linhas = [["Item", "Quantidade"]] + [[str(a), str(b)] for a, b in itens]
            historia.append(tabela(linhas if len(linhas) > 1 else linhas + [["(sem dados)", "-"]],
                                   [10 * cm, 4 * cm]))

        historia.append(Paragraph("Lista de chamados", h2))
        linhas = estatisticas.linhas_exportacao()
        if len(linhas) > 1:
            dados = [[Paragraph(str(c), txt_cab) for c in linhas[0]]]
            dados += [[Paragraph(str(c if c is not None else ""), txt) for c in l] for l in linhas[1:]]
            historia.append(tabela(dados))
        else:
            historia.append(Paragraph("Nenhum chamado registrado.", base["Normal"]))

        def rodape(canvas, doc):
            canvas.saveState()
            canvas.setFont("Helvetica", 8)
            canvas.setFillColor(colors.grey)
            canvas.drawRightString(doc.pagesize[0] - 1.2 * cm, 0.8 * cm, f"Página {doc.page}")
            canvas.restoreState()

        doc = SimpleDocTemplate(caminho, pagesize=landscape(A4), leftMargin=1.2 * cm,
                                rightMargin=1.2 * cm, topMargin=1.2 * cm, bottomMargin=1.5 * cm,
                                title="EvoLink - Relatório de atendimento")
        doc.build(historia, onFirstPage=rodape, onLaterPages=rodape)