# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Lista de chamados e tela de atendimento do chamado.
"""

import customtkinter as ctk
from tkinter import messagebox

from config import (AZUL, AZUL_HOVER, AZUL_CLARO, NAVY, NAVY_HOVER, CINZA, BRANCO,
                    FUNDO_CLARO, VERDE, VERDE_HOVER, COR_URGENCIA, fonte)
import estatisticas
import dados
from dados import (CHAMADOS, PROBLEMAS, SITUACOES, URGENCIAS,
                   agora, contexto_chamado, urgencia_do)
from tela_base import Tela
from tecnico.componentes import (COR_SITUACAO, botao, cortar, menu, rolagem, selo,
                                 tornar_clicavel)

SELECIONE = "Selecione…"
OUTRA = "Outra causa (não listada)"


# ======================================================================
# Lista de chamados
# ======================================================================
class TelaChamados(Tela):
    def montar(self):
        self.botao_voltar()          # volta para o painel
        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        self.titulo(caixa, "Chamados", "Clique em um chamado para atender.")

        self.filtro = self.app.sessao.get("filtro_chamados", "Todos")
        seg = ctk.CTkSegmentedButton(
            caixa, values=["Todos"] + SITUACOES, command=self._filtrar, font=fonte(12),
            selected_color=AZUL, selected_hover_color=AZUL_HOVER,
            unselected_color=NAVY, unselected_hover_color=NAVY_HOVER, text_color=BRANCO)
        seg.set(self.filtro)
        seg.pack(anchor="w", pady=(10, 6))

        cab = ctk.CTkFrame(caixa, fg_color=BRANCO)
        cab.pack(fill="x", padx=(8, 28))
        for i, (texto, larg) in enumerate(self._colunas()):
            ctk.CTkLabel(cab, text=texto, text_color=CINZA, font=fonte(11, True),
                         width=larg, anchor="w").grid(row=0, column=i, sticky="w", padx=2)
        cab.grid_columnconfigure(3, weight=1)

        self.lista = rolagem(caixa, max(150, self.app.ALTURA - 255))
        self.lista.pack(fill="x")
        self._preencher()

    @staticmethod
    def _colunas():
        return [("Nº", 50), ("Abertura", 76), ("Usuário", 104), ("Problema", 170),
                ("Urgência", 62), ("Situação", 100)]

    def _filtrar(self, valor):
        self.app.sessao["filtro_chamados"] = valor
        self.filtro = valor
        self._preencher()

    def _preencher(self):
        for filho in self.lista.winfo_children():
            filho.destroy()
        chamados = [c for c in CHAMADOS
                    if self.filtro == "Todos" or c["situacao_chamado"] == self.filtro]
        chamados.sort(key=lambda c: c["id_chamado"], reverse=True)
        if not chamados:
            ctk.CTkLabel(self.lista, text="Nenhum chamado nesta situação.",
                         text_color=CINZA, font=fonte(13)).pack(pady=20)
            return
        for chamado in chamados:
            self._linha(chamado)

    def _linha(self, chamado):
        ctx = contexto_chamado(chamado)
        usuario = ctx["usuario"]["nome"] if ctx["usuario"] else "—"
        problema = ctx["causa"]["nome"] if ctx["causa"] else "Não está na lista"
        larg = [c[1] for c in self._colunas()]

        linha = ctk.CTkFrame(self.lista, fg_color=FUNDO_CLARO, corner_radius=10)
        linha.pack(fill="x", pady=2)
        linha.grid_columnconfigure(3, weight=1)
        textos = [f"#{chamado['id_chamado']:04d}", chamado["data_abertura"][:10],
                  cortar(usuario, 15), cortar(problema, 27)]
        for i, texto in enumerate(textos):
            ctk.CTkLabel(linha, text=texto, text_color=NAVY, font=fonte(12),
                         width=larg[i], anchor="w").grid(row=0, column=i, sticky="w",
                                                         padx=2, pady=6)
        urgencia = urgencia_do(chamado)
        selo(linha, urgencia, COR_URGENCIA[urgencia], larg[4]).grid(row=0, column=4, padx=2)
        situacao = chamado["situacao_chamado"]
        selo(linha, situacao, COR_SITUACAO[situacao], larg[5]).grid(row=0, column=5, padx=(2, 6))
        tornar_clicavel(linha, lambda c=chamado: self._abrir(c), FUNDO_CLARO, AZUL_CLARO)

    def _abrir(self, chamado):
        self.app.sessao["chamado_id"] = chamado["id_chamado"]
        self.app.ir_para(TelaChamadoDetalhe)


# ======================================================================
# Atendimento de um chamado
# ======================================================================
class TelaChamadoDetalhe(Tela):
    def _chamado(self):
        id_chamado = self.app.sessao["chamado_id"]
        return next(c for c in CHAMADOS if c["id_chamado"] == id_chamado)

    def montar(self):
        chamado = self.chamado = self._chamado()
        ctx = contexto_chamado(chamado)
        self.botao_voltar()          # volta para a lista

        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        self.titulo(caixa, f"Chamado #{chamado['id_chamado']:04d}",
                    f"Aberto em {chamado['data_abertura']}")

        usuario, pc, cliente = ctx["usuario"], ctx["computador"], ctx["cliente"]
        info = ctk.CTkFrame(caixa, fg_color=FUNDO_CLARO, corner_radius=12)
        info.pack(fill="x", pady=(10, 8))
        info.grid_columnconfigure(1, weight=1)
        linhas = [
            ("Usuário", f"{usuario['nome']}  ({usuario['setor']})  •  "
                        f"{cliente['nome'] if cliente else '—'}" if usuario else "—"),
            ("Computador", f"{pc['marca']} {pc['modelo']}  •  {pc['sistema_operacional']}  •  "
                           f"IP {pc['ip']}" if pc else "—"),
            ("Causa provável", ctx["causa"]["nome"] if ctx["causa"] else "Não está na lista"),
            ("Técnico", ctx["tecnico"]["nome"].title() if ctx["tecnico"] else "Ninguém ainda"),
        ]
        for i, (rotulo, valor) in enumerate(linhas):
            ctk.CTkLabel(info, text=rotulo + ":", text_color=CINZA, font=fonte(12, True),
                         anchor="w").grid(row=i, column=0, sticky="w", padx=(14, 10),
                                          pady=(8 if i == 0 else 1, 8 if i == 3 else 1))
            ctk.CTkLabel(info, text=valor, text_color=NAVY, font=fonte(12), anchor="w",
                         justify="left", wraplength=max(300, self.largura_direita() - 230)
                         ).grid(row=i, column=1, sticky="w",
                                pady=(8 if i == 0 else 1, 8 if i == 3 else 1))

        ctk.CTkLabel(caixa, text="Descrição do problema:", text_color=CINZA,
                     font=fonte(12, True), anchor="w").pack(fill="x")
        texto = ctk.CTkTextbox(caixa, height=54, corner_radius=12, border_width=2,
                               border_color=AZUL, fg_color=BRANCO, text_color=NAVY,
                               font=fonte(12), wrap="word")
        texto.pack(fill="x", pady=(2, 8))
        texto.insert("1.0", chamado["descricao"])
        texto.configure(state="disabled")

        # atendimento do técnico
        form = ctk.CTkFrame(caixa, fg_color=BRANCO)
        form.pack(fill="x")
        form.grid_columnconfigure((0, 1), weight=1, uniform="f")
        ctk.CTkLabel(form, text="Urgência (da IA: " + chamado["urgencia_ia"] + ")",
                     text_color=CINZA, font=fonte(11, True), anchor="w"
                     ).grid(row=0, column=0, sticky="w", padx=4)
        ctk.CTkLabel(form, text="Situação", text_color=CINZA, font=fonte(11, True),
                     anchor="w").grid(row=0, column=1, sticky="w", padx=4)
        self.m_urgencia = menu(form, URGENCIAS, 120)
        self.m_urgencia.set(urgencia_do(chamado))
        self.m_urgencia.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 6))
        self.m_situacao = menu(form, SITUACOES, 120)
        self.m_situacao.set(chamado["situacao_chamado"])
        self.m_situacao.grid(row=1, column=1, sticky="ew", padx=4, pady=(0, 6))

        ctk.CTkLabel(form, text="Causa real (informe ao fechar o chamado - treina a IA)",
                     text_color=CINZA, font=fonte(11, True), anchor="w"
                     ).grid(row=2, column=0, columnspan=2, sticky="w", padx=4)
        self.nomes_causas = {p["nome"]: p["id_causa"] for p in PROBLEMAS}
        self.nomes_causas[OUTRA] = 0
        self.m_causa = menu(form, [SELECIONE] + list(self.nomes_causas), 300)
        self.m_causa.set(self._nome_causa_real(chamado))
        self.m_causa.grid(row=3, column=0, columnspan=2, sticky="ew", padx=4, pady=(0, 8))

        botoes = ctk.CTkFrame(caixa, fg_color=BRANCO)
        botoes.pack(fill="x")
        if chamado["situacao_chamado"] == "Aberto":
            botao(botoes, "Assumir chamado", self._assumir, NAVY, NAVY_HOVER, 190, 40
                  ).pack(side="left", padx=(0, 10))
        botao(botoes, "✔  Salvar alterações", self._salvar, VERDE, VERDE_HOVER, 210, 40
              ).pack(side="left")

    @staticmethod
    def _nome_causa_real(chamado):
        if chamado["id_causa_real"] is None:
            return SELECIONE
        return OUTRA if chamado["id_causa_real"] == 0 else estatisticas.nome_causa(
            chamado["id_causa_real"])

    # ----- não perder o que já foi escolhido ao redimensionar -----
    def estado(self):
        return {"urgencia": self.m_urgencia.get(), "situacao": self.m_situacao.get(),
                "causa": self.m_causa.get()}

    def restaurar(self, estado):
        if estado:
            self.m_urgencia.set(estado["urgencia"])
            self.m_situacao.set(estado["situacao"])
            self.m_causa.set(estado["causa"])

    # ----- ações -----
    def _marcar_avisos_lidos(self):
        dados.marcar_avisos_do_chamado(self.chamado["id_chamado"])

    def _assumir(self):
        chamado = self.chamado
        try:
            dados.atualizar_chamado(
                chamado["id_chamado"], "Em atendimento", chamado["urgencia_final"],
                chamado["id_causa_real"], self.app.sessao["tecnico"]["id_tecnico"],
                chamado["data_fechamento"])
            self._marcar_avisos_lidos()
        except Exception as erro:                                  # noqa: BLE001
            messagebox.showerror("EvoLink", "Não foi possível salvar no banco de dados.\n" + str(erro))
            return
        self.app._recriar_tela()     # mostra a tela já atualizada

    def _salvar(self):
        chamado = self.chamado
        situacao = self.m_situacao.get()
        causa = self.m_causa.get()
        if situacao == "Resolvido" and causa == SELECIONE:
            messagebox.showwarning("EvoLink", "Informe a causa real para fechar o chamado.")
            return
        urgencia_final = (None if self.m_urgencia.get() == chamado["urgencia_ia"]
                          else self.m_urgencia.get())
        id_causa_real = None if causa == SELECIONE else self.nomes_causas[causa]
        id_tecnico = chamado["id_tecnico"]
        if situacao != "Aberto" and id_tecnico is None:
            id_tecnico = self.app.sessao["tecnico"]["id_tecnico"]
        fechamento = (chamado["data_fechamento"] or agora()) if situacao == "Resolvido" else None
        try:
            dados.atualizar_chamado(chamado["id_chamado"], situacao, urgencia_final,
                                    id_causa_real, id_tecnico, fechamento)
            if situacao != "Aberto":
                self._marcar_avisos_lidos()
        except Exception as erro:                                  # noqa: BLE001
            messagebox.showerror("EvoLink", "Não foi possível salvar no banco de dados.\n" + str(erro))
            return
        messagebox.showinfo("EvoLink", "Chamado atualizado.")
        self.app.voltar()