# -*- coding: utf-8 -*-
"""
EvoLink (usuário) - Abrir chamado (computador, IP e problema já preenchidos).
"""

import customtkinter as ctk

from config import AZUL, AZUL_HOVER, NAVY, CINZA, BRANCO, FUNDO_CLARO, VERMELHO, COR_URGENCIA, fonte
import dados
from tela_base import Tela
from usuario.chamado_aberto import TelaChamadoAberto


# ======================================================================
# 5) Abrir chamado (computador, IP e problema já preenchidos)
# ======================================================================
class TelaChamado(Tela):
    def montar(self):
        sessao = self.app.sessao
        usuario = sessao["usuario"]
        pc = usuario["computador"]
        causa = sessao["causa"]
        # a urgência (baixa, média ou alta) é definida pelo sistema
        self.urgencia = causa["urgencia"] if causa else "Média"

        self.botao_voltar()          # volta para o passo a passo / lista de problemas

        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))

        self.titulo(caixa, "Abrir chamado", "Confira os dados antes de enviar ao técnico.")

        dados = ctk.CTkFrame(caixa, fg_color=FUNDO_CLARO, corner_radius=12)
        dados.pack(fill="x", pady=(14, 10))
        dados.grid_columnconfigure(1, weight=1)
        linhas = [
            ("Usuário", f"{usuario['nome']}  ({usuario['setor']})"),
            ("Computador", f"{pc['marca']} {pc['modelo']}  •  IP {pc['ip']}"),
            ("Problema", causa["nome"] if causa else "Não está na lista"),
        ]
        for i, (rotulo, valor) in enumerate(linhas):
            ctk.CTkLabel(dados, text=rotulo + ":", text_color=CINZA, font=fonte(13, True),
                         anchor="w").grid(row=i, column=0, sticky="w", padx=(16, 10), pady=(8 if i == 0 else 2, 2))
            ctk.CTkLabel(dados, text=valor, text_color=NAVY, font=fonte(13),
                         anchor="w").grid(row=i, column=1, sticky="w", pady=(8 if i == 0 else 2, 2))
        ctk.CTkLabel(dados, text="Urgência:", text_color=CINZA, font=fonte(13, True),
                     anchor="w").grid(row=3, column=0, sticky="w", padx=(16, 10), pady=(2, 10))
        ctk.CTkLabel(dados, text=f"  {self.urgencia}  ", text_color=BRANCO,
                     fg_color=COR_URGENCIA[self.urgencia], corner_radius=10,
                     font=fonte(12, True)).grid(row=3, column=1, sticky="w", pady=(2, 10))

        if causa:
            rotulo = "Descrição do problema:"
        else:
            rotulo = "Descreva o problema para o técnico:"
        ctk.CTkLabel(caixa, text=rotulo, text_color=CINZA, font=fonte(13, True),
                     anchor="w").pack(fill="x")
        self.texto = ctk.CTkTextbox(caixa, height=max(90, self.app.ALTURA - 470), corner_radius=12, border_width=2,
                                    border_color=AZUL, fg_color=BRANCO, text_color=NAVY,
                                    font=fonte(13), wrap="word")
        self.texto.pack(fill="x", pady=(3, 4))
        self.texto.insert("1.0", sessao.get("texto", ""))
        if causa:
            # problema da lista: a descrição já vem pronta e não é editada
            self.texto.configure(state="disabled")

        self.lbl_erro = ctk.CTkLabel(caixa, text="", text_color=VERMELHO,
                                     font=fonte(12, True), anchor="w")
        self.lbl_erro.pack(fill="x", pady=(0, 4))

        ctk.CTkButton(caixa, text="Abrir chamado", width=260, height=48, corner_radius=24,
                      fg_color=AZUL, hover_color=AZUL_HOVER, text_color=BRANCO,
                      font=fonte(16, True), command=self._abrir).pack(anchor="w")

    def estado(self):
        # guarda o que a pessoa já escreveu, para não perder ao redimensionar a janela
        if not self.app.sessao.get("causa"):
            self.app.sessao["texto"] = self.texto.get("1.0", "end").strip()
        return {}

    def _abrir(self):
        sessao = self.app.sessao
        causa = sessao["causa"]
        pc = sessao["usuario"]["computador"]
        id_causa = causa["id_causa"] if causa else None

        # sem problema da lista, o texto vem do que a pessoa escreveu aqui
        descricao = sessao["texto"] if causa else self.texto.get("1.0", "end").strip()
        if len(descricao) < 5:
            self.lbl_erro.configure(text="Escreva um pouco mais sobre o problema.")
            return
        sessao["texto"] = descricao

        try:
            # grava diagnóstico + chamado + aviso para o técnico, tudo ou nada
            chamado = dados.abrir_chamado(descricao, self.urgencia,
                                          sessao["usuario"]["id_usuario"],
                                          pc["id_computador"], id_causa)
        except Exception as erro:                                  # noqa: BLE001
            self.lbl_erro.configure(text="Não foi possível salvar o chamado: " + str(erro)[:110])
            return
        sessao["chamado"] = chamado
        self.app.ir_para(TelaChamadoAberto)