# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Pagamentos de cada cliente.
"""

import customtkinter as ctk
from tkinter import messagebox

from config import NAVY, CINZA, BRANCO, FUNDO_CLARO, VERDE, fonte
import dados
from tela_base import Tela
from tecnico.componentes import botao, campo, chip, cortar, entrada, menu, rolagem

SEM_CLIENTE = "(cadastre um cliente)"


class TelaPagamentos(Tela):
    def montar(self):
        self.botao_voltar()          # volta para o painel
        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        self.titulo(caixa, "Pagamentos", "Registre e consulte os pagamentos de cada cliente.")

        form = ctk.CTkFrame(caixa, fg_color=BRANCO)
        form.pack(fill="x", pady=(6, 0))
        form.grid_columnconfigure((0, 1, 2), weight=1, uniform="c")
        self.mapa = {c["nome"]: c["id_cliente"] for c in dados.CLIENTES}
        self.m_cliente = menu(form, self.mapa or [SEM_CLIENTE], 100)
        self.e_preco = entrada(form, "Ex.: 450,00", 100)
        self.e_desc = entrada(form, "0", 100)
        self.m_tipo = menu(form, ["Pix", "Cartão de crédito", "Boleto", "Transferência"], 100)
        self.m_periodo = menu(form, ["Mensal", "Trimestral", "Semestral", "Anual"], 100)
        self.m_recorr = menu(form, ["Sim", "Não"], 100)
        campo(form, 0, 0, "Cliente *", self.m_cliente)
        campo(form, 0, 1, "Preço pago (R$) *", self.e_preco)
        campo(form, 0, 2, "Desconto (%)", self.e_desc)
        campo(form, 1, 0, "Tipo de pagamento", self.m_tipo)
        campo(form, 1, 1, "Período", self.m_periodo)
        campo(form, 1, 2, "Recorrente?", self.m_recorr)

        botao(caixa, "Registrar pagamento", self._salvar, VERDE, "#177A46", 200, 36
              ).pack(anchor="w", pady=(8, 8))

        total = sum(p["preco_pago"] for p in dados.PAGAMENTOS)
        recorrentes = sum(1 for p in dados.PAGAMENTOS if p["recorrencia"] == "Sim")
        faixa = ctk.CTkFrame(caixa, fg_color=BRANCO)
        faixa.pack(fill="x")
        for i, (rotulo, valor) in enumerate([("Total recebido", dados.formatar_real(total)),
                                             ("Pagamentos", len(dados.PAGAMENTOS)),
                                             ("Recorrentes", recorrentes)]):
            faixa.grid_columnconfigure(i, weight=1, uniform="x")
            chip(faixa, rotulo, valor, NAVY).grid(row=0, column=i, sticky="ew", padx=4)

        lista = rolagem(caixa, max(100, self.app.ALTURA - 410))
        lista.pack(fill="x", pady=(8, 0))
        for p in reversed(dados.PAGAMENTOS):
            quadro = ctk.CTkFrame(lista, fg_color=FUNDO_CLARO, corner_radius=10)
            quadro.pack(fill="x", pady=2)
            cliente = dados.cliente_por_id(p["id_cliente"])["nome"]
            texto = (f"{cortar(cliente, 24)}  •  {dados.formatar_real(p['preco_pago'])}  •  "
                     f"{p['tipo_pagamento']}  •  {p['periodo_pagamento']}  •  "
                     f"recorrente: {p['recorrencia']}  •  desc. {p['desconto']:g}%")
            ctk.CTkLabel(quadro, text=texto, text_color=NAVY, font=fonte(12),
                         anchor="w").pack(fill="x", padx=12, pady=5)

    def _salvar(self):
        ok, mensagem = dados.cadastrar_pagamento(
            self.mapa.get(self.m_cliente.get()), self.e_preco.get(), self.m_tipo.get(),
            self.m_periodo.get(), self.m_recorr.get(), self.e_desc.get() or "0")
        if ok:
            messagebox.showinfo("EvoLink", mensagem)
            self.app._recriar_tela()
        else:
            messagebox.showwarning("EvoLink", mensagem)
