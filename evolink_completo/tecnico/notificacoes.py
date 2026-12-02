# -*- coding: utf-8 -*-
"""
EvoLink (técnico) - Avisos de chamado novo ou urgente.
"""

import customtkinter as ctk

from config import AZUL, AZUL_CLARO, NAVY, CINZA, BRANCO, FUNDO_CLARO, fonte
import dados
from dados import NOTIFICACOES
from tela_base import Tela
from tecnico.chamados import TelaChamadoDetalhe
from tecnico.componentes import botao, rolagem, tornar_clicavel


class TelaNotificacoes(Tela):
    def montar(self):
        self.botao_voltar()          # volta para o painel
        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        nao_lidas = sum(1 for n in NOTIFICACOES if not n["lida"])
        self.titulo(caixa, "Notificações",
                    f"{nao_lidas} aviso(s) não lido(s). Clique em um aviso para abrir o chamado.")

        botao(caixa, "Marcar todas como lidas", self._marcar_todas, AZUL, largura=220,
              altura=34).pack(anchor="w", pady=(10, 8))

        lista = rolagem(caixa, max(150, self.app.ALTURA - 260))
        lista.pack(fill="x")
        if not NOTIFICACOES:
            ctk.CTkLabel(lista, text="Nenhum aviso por enquanto.", text_color=CINZA,
                         font=fonte(13)).pack(pady=20)
        for aviso in sorted(NOTIFICACOES, key=lambda n: n["id_notificacao"], reverse=True):
            self._linha(lista, aviso)

    def _linha(self, pai, aviso):
        quadro = ctk.CTkFrame(pai, fg_color=FUNDO_CLARO, corner_radius=10)
        quadro.pack(fill="x", pady=2)
        quadro.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(quadro, text="●" if not aviso["lida"] else "○", width=24,
                     text_color=AZUL if not aviso["lida"] else CINZA,
                     font=fonte(14, True)).grid(row=0, column=0, padx=(10, 2), pady=8)
        ctk.CTkLabel(quadro, text=aviso["mensagem"], text_color=NAVY, anchor="w",
                     font=fonte(13, not aviso["lida"])).grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(quadro, text=aviso["data_hora"], text_color=CINZA,
                     font=fonte(11)).grid(row=0, column=2, padx=(6, 12))
        tornar_clicavel(quadro, lambda a=aviso: self._abrir(a), FUNDO_CLARO, AZUL_CLARO)

    def _abrir(self, aviso):
        try:
            dados.marcar_aviso_lido(aviso["id_notificacao"])
        except Exception:                          # noqa: BLE001
            pass                                   # abrir o chamado não depende disso
        self.app.sessao["chamado_id"] = aviso["id_chamado"]
        self.app.ir_para(TelaChamadoDetalhe)

    def _marcar_todas(self):
        dados.marcar_todas_lidas()
        self.app._recriar_tela()