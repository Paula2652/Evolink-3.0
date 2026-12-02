# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Primeiro acesso: cadastro de nome e senha.
"""

import customtkinter as ctk
from tkinter import messagebox

from config import AZUL, AZUL_HOVER, NAVY, CINZA, BRANCO, VERMELHO, fonte
from dados import TECNICOS, cadastrar_tecnico
from tela_base import Tela


class TelaCadastroTecnico(Tela):
    LARGURA_ESQUERDA = 560

    def montar(self):
        self.botao_voltar()          # volta para o login do técnico

        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(caixa, text="Cadastro do técnico", text_color=NAVY,
                     font=fonte(24, True)).pack()
        ctk.CTkLabel(caixa, text="Crie seu nome de acesso e sua senha.",
                     text_color=CINZA, font=fonte(13)).pack(pady=(2, 14))

        self.ent_nome = self._campo(caixa, "Nome:", "Escolha um nome de técnico")
        self.ent_senha = self._campo(caixa, "Senha:", "Crie uma senha", senha=True)
        self.ent_repetir = self._campo(caixa, "Repetir a senha:", "Digite a senha de novo", senha=True)

        self.ent_codigo = None
        if TECNICOS:      # o primeiro técnico se cadastra livremente
            self.ent_codigo = self._campo(caixa, "Código do técnico:",
                                          "Código da empresa", senha=True)

        self.lbl_erro = ctk.CTkLabel(caixa, text="", text_color=VERMELHO, font=fonte(12, True))
        self.lbl_erro.pack(pady=(4, 4))

        ctk.CTkButton(caixa, text="Cadastrar", width=330, height=46, corner_radius=23,
                      fg_color=AZUL, hover_color=AZUL_HOVER, text_color=BRANCO,
                      font=fonte(16, True), command=self._cadastrar).pack()
        if self.ent_codigo is not None:
            ctk.CTkLabel(caixa, text="Peça o código ao técnico responsável.",
                         text_color=CINZA, font=fonte(12)).pack(pady=(8, 0))

    def _campo(self, pai, rotulo, dica, senha=False):
        ctk.CTkLabel(pai, text=rotulo, text_color=NAVY, font=fonte(13, True),
                     anchor="w").pack(fill="x")
        entrada = ctk.CTkEntry(
            pai, width=330, height=38, corner_radius=19, border_width=2,
            border_color=AZUL, fg_color=BRANCO, text_color=NAVY,
            placeholder_text=dica, font=fonte(13), **({"show": "•"} if senha else {}))
        entrada.pack(pady=(2, 8))
        return entrada

    def estado(self):
        return {"nome": self.ent_nome.get()}

    def restaurar(self, estado):
        if estado and estado.get("nome"):
            self.ent_nome.insert(0, estado["nome"])

    def _cadastrar(self):
        nome = self.ent_nome.get()
        senha = self.ent_senha.get()
        if senha != self.ent_repetir.get():
            self.lbl_erro.configure(text="As senhas não são iguais.")
            return
        codigo = self.ent_codigo.get() if self.ent_codigo is not None else ""
        ok, mensagem = cadastrar_tecnico(nome, senha, codigo)
        if not ok:
            self.lbl_erro.configure(text=mensagem)
            return
        messagebox.showinfo("EvoLink", mensagem)
        self.app.voltar()            # volta para o login
