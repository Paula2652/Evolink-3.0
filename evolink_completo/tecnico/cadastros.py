# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Cadastros: clientes, setores, usuários e computadores.
Ordem obrigatória: cliente → setor → usuário → computador.
"""

import customtkinter as ctk
from tkinter import messagebox

from config import (AZUL, AZUL_HOVER, AZUL_CLARO, NAVY, NAVY_HOVER, CINZA, BRANCO,
                    FUNDO_CLARO, fonte)
import dados
from tela_base import Tela
from tecnico.componentes import botao, campo, cortar, entrada, menu, rolagem

SEM_CLIENTE = "(cadastre um cliente)"
SEM_SETOR = "(cadastre um setor)"
SEM_USUARIO = "(cadastre um usuário)"


class TelaCadastros(Tela):
    def montar(self):
        self.botao_voltar()          # volta para o painel
        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        self.titulo(caixa, "Cadastros", "Ordem: cliente → setor → usuário → computador.")

        self.abas = ctk.CTkTabview(
            caixa, height=max(300, self.app.ALTURA - 175), fg_color=BRANCO,
            segmented_button_fg_color=BRANCO, segmented_button_selected_color=AZUL,
            segmented_button_selected_hover_color=AZUL_HOVER,
            segmented_button_unselected_color=NAVY,
            segmented_button_unselected_hover_color=NAVY_HOVER, text_color=BRANCO)
        self.abas.pack(fill="both", expand=True, pady=(4, 0))
        self.altura_lista = max(80, self.app.ALTURA - 385)

        self._aba_clientes(self.abas.add("Clientes"))
        self._aba_setores(self.abas.add("Setores"))
        self._aba_usuarios(self.abas.add("Usuários"))
        self._aba_computadores(self.abas.add("Computadores"))

    def estado(self):
        return {"aba": self.abas.get()}

    def restaurar(self, estado):
        if estado and estado.get("aba"):
            self.abas.set(estado["aba"])

    # ----- ajudas -----
    def _formulario(self, aba, colunas=3):
        form = ctk.CTkFrame(aba, fg_color=BRANCO)
        form.pack(fill="x")
        for c in range(colunas):
            form.grid_columnconfigure(c, weight=1, uniform="campo")
        return form

    def _lista(self, aba, linhas):
        area = rolagem(aba, self.altura_lista)
        area.pack(fill="x", pady=(8, 0))
        if not linhas:
            ctk.CTkLabel(area, text="Nada cadastrado ainda.", text_color=CINZA,
                         font=fonte(12)).pack(pady=10)
        for texto in linhas:
            quadro = ctk.CTkFrame(area, fg_color=FUNDO_CLARO, corner_radius=10)
            quadro.pack(fill="x", pady=2)
            ctk.CTkLabel(quadro, text=cortar(texto, 95), text_color=NAVY, font=fonte(12),
                         anchor="w").pack(fill="x", padx=12, pady=5)

    def _resultado(self, ok, mensagem):
        if ok:
            messagebox.showinfo("EvoLink", mensagem)
            self.app._recriar_tela()     # atualiza listas e menus
        else:
            messagebox.showwarning("EvoLink", mensagem)

    # ----- clientes -----
    def _aba_clientes(self, aba):
        form = self._formulario(aba)
        self.c_nome = entrada(form, "Nome do cliente", 100)
        self.c_tel = entrada(form, "(91) 90000-0000", 100)
        self.c_email = entrada(form, "email@empresa.com", 100)
        self.c_end = entrada(form, "Endereço", 100)
        campo(form, 0, 0, "Nome *", self.c_nome)
        campo(form, 0, 1, "Telefone", self.c_tel)
        campo(form, 0, 2, "E-mail", self.c_email)
        campo(form, 1, 0, "Endereço", self.c_end, colspan=2)
        botao(form, "Cadastrar cliente", self._salvar_cliente, largura=150, altura=34
              ).grid(row=3, column=2, sticky="e", padx=4, pady=(0, 2))
        self._lista(aba, [f"#{c['id_cliente']}  {c['nome']}  •  {c['telefone']}  •  {c['email']}"
                          for c in dados.CLIENTES])

    def _salvar_cliente(self):
        self._resultado(*dados.cadastrar_cliente(
            self.c_nome.get(), self.c_tel.get(), self.c_email.get(), self.c_end.get()))

    # ----- setores -----
    def _aba_setores(self, aba):
        form = self._formulario(aba)
        self.mapa_clientes = {c["nome"]: c["id_cliente"] for c in dados.CLIENTES}
        self.s_cliente = menu(form, self.mapa_clientes or [SEM_CLIENTE], 100)
        self.s_nome = entrada(form, "Ex.: Financeiro", 100)
        campo(form, 0, 0, "Cliente *", self.s_cliente)
        campo(form, 0, 1, "Nome do setor *", self.s_nome)
        botao(form, "Cadastrar setor", self._salvar_setor, largura=150, altura=34
              ).grid(row=1, column=2, sticky="sw", padx=4, pady=(0, 2))
        self._lista(aba, [f"{dados.cliente_por_id(s['id_cliente'])['nome']}  →  {s['nome']}"
                          for s in dados.SETORES])

    def _salvar_setor(self):
        id_cliente = self.mapa_clientes.get(self.s_cliente.get())
        self._resultado(*dados.cadastrar_setor(self.s_nome.get(), id_cliente))

    # ----- usuários -----
    def _aba_usuarios(self, aba):
        form = self._formulario(aba, 4)
        self.mapa_clientes = {c["nome"]: c["id_cliente"] for c in dados.CLIENTES}
        self.u_cliente = menu(form, self.mapa_clientes or [SEM_CLIENTE], 100,
                              comando=lambda _v: self._atualizar_setores())
        self.u_setor = menu(form, [SEM_SETOR], 100)
        self.u_nome = entrada(form, "Nome completo", 100)
        self.u_tel = entrada(form, "Telefone", 100)
        self.u_email = entrada(form, "E-mail", 100)
        self.u_login = entrada(form, "login", 100)
        self.u_senha = entrada(form, "senha", 100, mostrar="•")
        campo(form, 0, 0, "Cliente *", self.u_cliente)
        campo(form, 0, 1, "Setor *", self.u_setor)
        campo(form, 0, 2, "Nome *", self.u_nome, colspan=2)
        campo(form, 1, 0, "Telefone", self.u_tel)
        campo(form, 1, 1, "E-mail", self.u_email)
        campo(form, 1, 2, "Login *", self.u_login)
        campo(form, 1, 3, "Senha *", self.u_senha)
        botao(form, "Cadastrar usuário", self._salvar_usuario, largura=160, altura=34
              ).grid(row=4, column=3, sticky="e", padx=4, pady=(2, 2))
        self._atualizar_setores()
        self._lista(aba, [f"#{u['id_usuario']}  {u['nome']}  •  login: {u['login']}  •  "
                          f"{dados.cliente_por_id(u['id_cliente'])['nome']} / {u['setor']}"
                          for u in dados.USUARIOS.values()])

    def _atualizar_setores(self):
        id_cliente = self.mapa_clientes.get(self.u_cliente.get())
        self.mapa_setores = {s["nome"]: s["id_setor"] for s in dados.setores_do_cliente(id_cliente)}
        valores = list(self.mapa_setores) or [SEM_SETOR]
        self.u_setor.configure(values=valores)
        self.u_setor.set(valores[0])

    def _salvar_usuario(self):
        self._resultado(*dados.cadastrar_usuario(
            self.u_nome.get(), self.u_tel.get(), self.u_email.get(), self.u_login.get(),
            self.u_senha.get(), self.mapa_clientes.get(self.u_cliente.get()),
            self.mapa_setores.get(self.u_setor.get())))

    # ----- computadores -----
    def _aba_computadores(self, aba):
        form = self._formulario(aba, 3)
        self.mapa_usuarios = {f"{u['nome']} ({u['login']})": u["id_usuario"]
                              for u in dados.USUARIOS.values()}
        self.p_usuario = menu(form, self.mapa_usuarios or [SEM_USUARIO], 100)
        self.p_marca = entrada(form, "Ex.: Dell", 100)
        self.p_modelo = entrada(form, "Ex.: Inspiron 15", 100)
        self.p_so = menu(form, ["Windows 11", "Windows 10", "Windows 7", "Linux", "macOS"], 100)
        self.p_tipo = menu(form, ["Notebook", "Desktop", "All-in-one"], 100)
        self.p_ip = entrada(form, "192.168.0.25", 100)
        campo(form, 0, 0, "Usuário *", self.p_usuario, colspan=2)
        campo(form, 0, 2, "Marca *", self.p_marca)
        campo(form, 1, 0, "Modelo *", self.p_modelo)
        campo(form, 1, 1, "Sistema", self.p_so)
        campo(form, 1, 2, "Tipo", self.p_tipo)
        campo(form, 2, 0, "IP *", self.p_ip)
        botao(form, "Cadastrar computador", self._salvar_computador, largura=180, altura=34
              ).grid(row=5, column=1, columnspan=2, sticky="e", padx=4, pady=(0, 2))
        self._lista(aba, [
            f"#{c['id_computador']}  {c['marca']} {c['modelo']}  •  {c['sistema_operacional']}  •  "
            f"IP {c['ip']}  •  {dados.usuario_por_id(c['id_usuario'])['nome']}"
            for c in dados.COMPUTADORES])

    def _salvar_computador(self):
        self._resultado(*dados.cadastrar_computador(
            self.p_marca.get(), self.p_modelo.get(), self.p_so.get(), self.p_tipo.get(),
            self.p_ip.get(), self.mapa_usuarios.get(self.p_usuario.get())))
