# -*- coding: utf-8 -*-
"""
EvoLink (usuário) - Confirmação: chamado aberto.
Depois de alguns segundos volta sozinho para a primeira janela.
"""

import customtkinter as ctk

from config import AZUL, AZUL_HOVER, NAVY, NAVY_HOVER, CINZA, BRANCO, VERDE, fonte
from tela_base import Tela
from usuario.meus_chamados import TelaMeusChamados

SEGUNDOS_VOLTAR = 8     # tempo até voltar sozinho para a primeira janela


# ======================================================================
# 6) Chamado aberto (confirmação)
# ======================================================================
class TelaChamadoAberto(Tela):
    def montar(self):
        chamado = self.app.sessao["chamado"]
        self._job = None
        self.segundos = SEGUNDOS_VOLTAR

        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(caixa, text="✔", width=84, height=84, corner_radius=42,
                     fg_color=VERDE, text_color=BRANCO, font=fonte(44, True)
                     ).pack(pady=(0, 16))
        ctk.CTkLabel(caixa, text="Chamado aberto!", text_color=NAVY,
                     font=fonte(28, True)).pack()
        ctk.CTkLabel(caixa, text=f"Número do chamado:  #{chamado['id_chamado']:04d}",
                     text_color=NAVY, font=fonte(16, True)).pack(pady=(8, 2))
        ctk.CTkLabel(caixa, text=f"Urgência: {chamado['urgencia_ia']}   •   {chamado['data_abertura']}",
                     text_color=CINZA, font=fonte(13)).pack()
        ctk.CTkLabel(caixa, text="Um técnico vai atender o seu chamado em breve.",
                     text_color=CINZA, font=fonte(13)).pack(pady=(10, 4))
        ctk.CTkLabel(caixa, text="Você pode acompanhar em “Meus chamados”.",
                     text_color=CINZA, font=fonte(13)).pack(pady=(0, 18))

        ctk.CTkButton(caixa, text="Voltar ao início agora", width=280, height=48,
                      corner_radius=24, fg_color=AZUL, hover_color=AZUL_HOVER,
                      text_color=BRANCO, font=fonte(16, True),
                      command=self._ir_inicio).pack()
        ctk.CTkButton(caixa, text="Ver meus chamados", width=280, height=44,
                      corner_radius=22, fg_color=NAVY, hover_color=NAVY_HOVER,
                      text_color=BRANCO, font=fonte(15, True),
                      command=lambda: self.app.ir_para(TelaMeusChamados)
                      ).pack(pady=(10, 0))
        self.lbl_contagem = ctk.CTkLabel(caixa, text="", text_color=CINZA, font=fonte(12))
        self.lbl_contagem.pack(pady=(10, 0))

        self._atualizar_contagem()

    # ----- contagem para voltar sozinho -----
    def _atualizar_contagem(self):
        if self.segundos <= 0:
            self._ir_inicio()
            return
        self.lbl_contagem.configure(
            text=f"Voltando para a tela inicial em {self.segundos} s...")
        self.segundos -= 1
        self._job = self.after(1000, self._atualizar_contagem)

    def estado(self):
        # ao redimensionar a janela, a contagem continua de onde parou
        return {"segundos": self.segundos}

    def restaurar(self, estado):
        if estado and "segundos" in estado:
            self.segundos = estado["segundos"]

    def destroy(self):
        if getattr(self, "_job", None) is not None:
            self.after_cancel(self._job)
            self._job = None
        super().destroy()

    def _ir_inicio(self):
        self.app.ir_para_inicio()