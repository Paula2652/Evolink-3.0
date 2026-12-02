# -*- coding: utf-8 -*-
"""
EvoLink (usuário) - Passo a passo do problema escolhido, com uma ilustração 2D em
cada passo e o ranking de chance de resolver (1°, 2°, 3°...).
"""

import customtkinter as ctk
from tkinter import messagebox

from config import (AZUL, NAVY, NAVY_HOVER, CINZA, BRANCO, FUNDO_CLARO, LARANJA,
                    VERDE, VERDE_HOVER, fonte)
import dados
from ranking import ranking_do_problema
from tela_base import Tela
from usuario.chamado import TelaChamado
from usuario.ilustracoes import imagem_passo

FUNDO_DESTAQUE = "#EAF7F0"      # fundo do passo com a maior chance (1°)


# ======================================================================
# 4) Passo a passo do problema escolhido
# ======================================================================
class TelaSolucao(Tela):
    def montar(self):
        self._figuras = []
        causa = self.app.sessao["causa"]
        ranking = ranking_do_problema(causa)
        total_rank = max((r for r in ranking if r), default=0)

        self.botao_voltar()          # volta para a lista de problemas

        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))

        self.titulo(caixa, causa["nome"],
                    f"Siga os passos abaixo.   (urgência: {causa['urgencia']})")
        if total_rank:
            ctk.CTkLabel(
                caixa, text="Ranking de chance de resolver: o 1° é o passo com mais chance "
                            "de resolver o seu problema; os seguintes têm cada vez menos.",
                text_color=CINZA, font=fonte(12), anchor="w", justify="left",
                wraplength=max(300, self.largura_direita() - 100)
            ).pack(fill="x", pady=(4, 0))

        lista = ctk.CTkScrollableFrame(
            caixa, fg_color=BRANCO, corner_radius=0,
            height=max(150, self.app.ALTURA - (335 if total_rank else 310)))
        lista.pack(fill="x", pady=(10, 10))
        for numero, passo in enumerate(causa["passos"], start=1):
            self._linha_passo(lista, causa["id_causa"], numero, passo,
                              ranking[numero - 1], total_rank)

        # aviso de segurança (o que NÃO fazer)
        if causa.get("atencao"):
            aviso = ctk.CTkFrame(lista, fg_color="#FFF4E0", corner_radius=12)
            aviso.pack(fill="x", pady=(10, 4))
            ctk.CTkLabel(aviso, text="Atenção", text_color=LARANJA,
                         font=fonte(13, True), anchor="w"
                         ).pack(fill="x", padx=14, pady=(8, 0))
            ctk.CTkLabel(aviso, text=causa["atencao"], text_color=NAVY,
                         font=fonte(13), anchor="w", justify="left",
                         wraplength=self.largura_direita() - 190
                         ).pack(fill="x", padx=14, pady=(0, 8))

        # orientações para o problema não voltar
        if causa.get("dicas"):
            dicas = ctk.CTkFrame(lista, fg_color=FUNDO_CLARO, corner_radius=12)
            dicas.pack(fill="x", pady=(4, 4))
            ctk.CTkLabel(dicas, text="Dicas para evitar que volte", text_color=AZUL,
                         font=fonte(13, True), anchor="w"
                         ).pack(fill="x", padx=14, pady=(8, 0))
            for dica in causa["dicas"]:
                ctk.CTkLabel(dicas, text="•  " + dica, text_color=NAVY,
                             font=fonte(13), anchor="w", justify="left",
                             wraplength=self.largura_direita() - 190
                             ).pack(fill="x", padx=14, pady=(0, 4))
            ctk.CTkFrame(dicas, height=4, fg_color=FUNDO_CLARO).pack()

        botoes = ctk.CTkFrame(caixa, fg_color=BRANCO)
        botoes.pack(fill="x")
        ctk.CTkButton(botoes, text="✔  Resolveu o problema", width=250, height=46,
                      corner_radius=23, fg_color=VERDE, hover_color=VERDE_HOVER,
                      text_color=BRANCO, font=fonte(15, True),
                      command=self._resolveu).pack(side="left")
        ctk.CTkButton(botoes, text="Não resolveu  →  Abrir chamado", width=290, height=46,
                      corner_radius=23, fg_color=NAVY, hover_color=NAVY_HOVER,
                      text_color=BRANCO, font=fonte(15, True),
                      command=lambda: self.app.ir_para(TelaChamado)
                      ).pack(side="left", padx=(12, 0))

    # ----- um passo, com o selo do ranking -----
    def _linha_passo(self, pai, id_causa, numero, passo, posicao, total_rank, imagem=None):
        destaque = posicao == 1
        linha = ctk.CTkFrame(pai, fg_color=FUNDO_DESTAQUE if destaque else BRANCO,
                             corner_radius=10)
        linha.pack(fill="x", pady=4)
        ctk.CTkLabel(linha, text=str(numero), width=30, height=30, corner_radius=15,
                     fg_color=AZUL, text_color=BRANCO, font=fonte(13, True)
                     ).pack(side="left", anchor="n", padx=(8, 12), pady=6)

        if posicao:
            selo = ctk.CTkFrame(linha, fg_color="transparent")
            selo.pack(side="right", anchor="n", padx=(6, 8), pady=6)
            ctk.CTkLabel(selo, text=f"{posicao}°", width=44, height=26, corner_radius=13,
                         fg_color=self._cor_posicao(posicao, total_rank), text_color=BRANCO,
                         font=fonte(13, True)).pack()
            if destaque:
                ctk.CTkLabel(selo, text="mais chance", text_color=VERDE,
                             font=fonte(10, True)).pack()

        corpo = ctk.CTkFrame(linha, fg_color="transparent")
        corpo.pack(side="left", fill="x", expand=True, pady=6)
        ctk.CTkLabel(corpo, text=passo, text_color=NAVY, font=fonte(14),
                     anchor="w", justify="left",
                     wraplength=self.largura_direita() - 260
                     ).pack(fill="x")
        # ilustração 2D mostrando o que fazer neste passo
        try:
            larg = int(min(400, max(240, self.largura_direita() - 190)))   # cabe na janela
            figura = ctk.CTkImage(light_image=imagem or imagem_passo(id_causa, numero),
                                  size=(larg, int(larg * 0.625)))
            self._figuras.append(figura)          # evita o Tk apagar a imagem
            ctk.CTkLabel(corpo, text="", image=figura).pack(anchor="w", pady=(6, 2))
        except Exception:                          # noqa: BLE001
            pass                                   # sem imagem, o texto continua

    @staticmethod
    def _cor_posicao(posicao, total):
        """Verde = mais chance, laranja = chance média, cinza = menos chance."""
        if posicao <= -(-total // 3):          # primeiro terço
            return VERDE
        if posicao <= -(-2 * total // 3):      # segundo terço
            return LARANJA
        return CINZA

    def _resolveu(self):
        sessao = self.app.sessao
        try:
            dados.registrar_diagnostico(
                sessao["texto"],                      # nome do problema escolhido
                True,                                 # resolvido pelo passo a passo
                sessao["usuario"]["id_usuario"],
                sessao["usuario"]["computador"]["id_computador"],
                sessao["causa"]["id_causa"])
        except Exception as erro:                       # noqa: BLE001
            messagebox.showerror("EvoLink", "Não foi possível registrar no banco de dados.\n" + str(erro))
            return
        messagebox.showinfo("EvoLink", "Que bom que deu certo! O diagnóstico foi registrado como resolvido.")
        self.app.ir_para_inicio()   # volta para "Sou usuário / Sou técnico"