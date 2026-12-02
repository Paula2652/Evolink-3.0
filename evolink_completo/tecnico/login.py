# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Login: nome e senha.
"""

import customtkinter as ctk

from config import AZUL, AZUL_HOVER, NAVY, CINZA, BRANCO, FUNDO_CLARO, AZUL_CLARO, VERMELHO, fonte
from dados import autenticar_tecnico
from imagens import abrir_imagem
from tela_base import Tela
from tecnico.cadastro import TelaCadastroTecnico
from tecnico.painel import TelaPainel


class TelaLoginTecnico(Tela):
    LARGURA_ESQUERDA = 560

    def montar(self):
        # voltar para o login = sair da conta (mas não ao só redimensionar a janela)
        if not self.app.recriando:
            self.app.sessao.clear()
        self.mostrando_senha = False

        self.botao_voltar()          # volta para "Quem é você?"

        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.place(relx=0.5, rely=0.53, anchor="center")

        logo = abrir_imagem("logo")
        largura = 165
        altura = int(largura * logo.height / logo.width)
        self.img_logo = ctk.CTkImage(light_image=logo, dark_image=logo, size=(largura, altura))
        ctk.CTkLabel(caixa, text="", image=self.img_logo).pack(pady=(0, 6))

        ctk.CTkLabel(caixa, text="Acesso do técnico", text_color=NAVY,
                     font=fonte(22, True)).pack(pady=(0, 12))

        ctk.CTkLabel(caixa, text="Nome:", text_color=NAVY, font=fonte(14, True),
                     anchor="w").pack(fill="x")
        self.ent_nome = ctk.CTkEntry(
            caixa, width=330, height=42, corner_radius=21, border_width=2,
            border_color=AZUL, fg_color=BRANCO, text_color=NAVY,
            placeholder_text="Digite seu nome de técnico", font=fonte(14))
        self.ent_nome.pack(pady=(3, 10))

        ctk.CTkLabel(caixa, text="Senha:", text_color=NAVY, font=fonte(14, True),
                     anchor="w").pack(fill="x")
        quadro_senha = ctk.CTkFrame(caixa, fg_color=BRANCO)
        quadro_senha.pack(pady=(3, 0))
        self.ent_senha = ctk.CTkEntry(
            quadro_senha, width=330, height=42, corner_radius=21, border_width=2,
            border_color=AZUL, fg_color=BRANCO, text_color=NAVY,
            placeholder_text="Digite sua senha", show="•", font=fonte(14))
        self.ent_senha.pack()
        self.btn_olho = ctk.CTkButton(
            quadro_senha, text="Mostrar", width=62, height=28, corner_radius=14,
            fg_color=FUNDO_CLARO, hover_color=AZUL_CLARO, text_color=AZUL,
            font=fonte(12, True), command=self._alternar_senha)
        self.btn_olho.place(relx=1.0, rely=0.5, x=-10, anchor="e")

        self.lbl_erro = ctk.CTkLabel(caixa, text="", text_color=VERMELHO, font=fonte(12, True))
        self.lbl_erro.pack(pady=(6, 4))

        ctk.CTkButton(caixa, text="Entrar", width=330, height=48, corner_radius=24,
                      fg_color=AZUL, hover_color=AZUL_HOVER, text_color=BRANCO,
                      font=fonte(17, True), command=self._entrar).pack()
        ctk.CTkButton(caixa, text="Primeiro acesso?  Cadastre-se", height=28,
                      fg_color="transparent", hover_color=FUNDO_CLARO, text_color=AZUL,
                      font=fonte(12, True),
                      command=lambda: self.app.ir_para(TelaCadastroTecnico)
                      ).pack(pady=(8, 0))

        self.ent_nome.bind("<Return>", lambda e: self.ent_senha.focus())
        self.ent_senha.bind("<Return>", lambda e: self._entrar())

    # ----- não perder o que foi digitado ao redimensionar a janela -----
    def estado(self):
        return {"nome": self.ent_nome.get(), "senha": self.ent_senha.get(),
                "mostrar": self.mostrando_senha}

    def restaurar(self, estado):
        if not estado:
            return
        if estado.get("nome"):
            self.ent_nome.insert(0, estado["nome"])
        if estado.get("senha"):
            self.ent_senha.insert(0, estado["senha"])
        if estado.get("mostrar"):
            self._alternar_senha()

    def _alternar_senha(self):
        self.mostrando_senha = not self.mostrando_senha
        self.ent_senha.configure(show="" if self.mostrando_senha else "•")
        self.btn_olho.configure(text="Ocultar" if self.mostrando_senha else "Mostrar")

    def _entrar(self):
        nome = self.ent_nome.get().strip()
        senha = self.ent_senha.get()
        if not nome or not senha:
            self.lbl_erro.configure(text="Digite o nome e a senha.")
            return
        tecnico = autenticar_tecnico(nome, senha)
        if tecnico is None:
            self.lbl_erro.configure(text="Nome ou senha incorretos.")
            self.ent_senha.delete(0, "end")
            return
        self.app.sessao["tecnico"] = tecnico
        self.app.ir_para(TelaPainel)
