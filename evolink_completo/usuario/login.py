# -*- coding: utf-8 -*-
"""
EvoLink (usuário) - Tela de login: usuário e senha.
"""

import customtkinter as ctk

from config import AZUL, AZUL_HOVER, NAVY, CINZA, BRANCO, FUNDO_CLARO, AZUL_CLARO, VERMELHO, fonte
from dados import autenticar_usuario
from imagens import abrir_imagem
from tela_base import Tela
from usuario.diagnostico import TelaDiagnostico


# ======================================================================
# 2) Login do usuário
# ======================================================================
class TelaLoginUsuario(Tela):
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

        ctk.CTkLabel(caixa, text="Acesse sua conta", text_color=NAVY,
                     font=fonte(22, True)).pack(pady=(0, 12))

        # Usuário
        ctk.CTkLabel(caixa, text="Usuário:", text_color=NAVY, font=fonte(14, True),
                     anchor="w").pack(fill="x")
        self.ent_usuario = ctk.CTkEntry(
            caixa, width=330, height=42, corner_radius=21, border_width=2,
            border_color=AZUL, fg_color=BRANCO, text_color=NAVY,
            placeholder_text="Digite seu usuário", font=fonte(14))
        self.ent_usuario.pack(pady=(3, 10))

        # Senha (com botão para mostrar/ocultar)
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

        # Mensagem de erro
        self.lbl_erro = ctk.CTkLabel(caixa, text="", text_color=VERMELHO, font=fonte(12, True))
        self.lbl_erro.pack(pady=(6, 4))

        # Entrar
        ctk.CTkButton(caixa, text="Entrar", width=330, height=48, corner_radius=24,
                      fg_color=AZUL, hover_color=AZUL_HOVER, text_color=BRANCO,
                      font=fonte(17, True), command=self._entrar).pack()
        ctk.CTkLabel(caixa, text="Ainda não tem acesso? Procure o técnico responsável.",
                     text_color=CINZA, font=fonte(12)).pack(pady=(10, 0))

        self.ent_usuario.bind("<Return>", lambda e: self.ent_senha.focus())
        self.ent_senha.bind("<Return>", lambda e: self._entrar())

    # ----- não perder o que foi digitado ao redimensionar a janela -----
    def estado(self):
        return {"usuario": self.ent_usuario.get(),
                "senha": self.ent_senha.get(),
                "mostrar": self.mostrando_senha}

    def restaurar(self, estado):
        if not estado:
            return
        if estado.get("usuario"):
            self.ent_usuario.insert(0, estado["usuario"])
        if estado.get("senha"):
            self.ent_senha.insert(0, estado["senha"])
        if estado.get("mostrar"):
            self._alternar_senha()

    def _alternar_senha(self):
        self.mostrando_senha = not self.mostrando_senha
        self.ent_senha.configure(show="" if self.mostrando_senha else "•")
        self.btn_olho.configure(text="Ocultar" if self.mostrando_senha else "Mostrar")

    def _entrar(self):
        login = self.ent_usuario.get().strip()
        senha = self.ent_senha.get()
        if not login or not senha:
            self.lbl_erro.configure(text="Digite o usuário e a senha.")
            return
        usuario = autenticar_usuario(login, senha)
        if usuario is None:
            self.lbl_erro.configure(text="Usuário ou senha incorretos.")
            self.ent_senha.delete(0, "end")
            return
        if usuario.get("computador") is None:
            self.lbl_erro.configure(
                text="Seu computador ainda não foi cadastrado. Procure o técnico.")
            self.ent_senha.delete(0, "end")
            return
        self.app.sessao["usuario"] = usuario
        self.app.ir_para(TelaDiagnostico)
