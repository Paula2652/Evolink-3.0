# -*- coding: utf-8 -*-
"""
EvoLink (usuário) - Meus chamados: o usuário acompanha só os chamados dele.
"""

import customtkinter as ctk

import dados
from config import (AZUL, AZUL_HOVER, NAVY, CINZA, BRANCO, FUNDO_CLARO, VERDE, LARANJA,
                    COR_URGENCIA, fonte)
from dados import CHAMADOS, PROBLEMAS
from tela_base import Tela

COR_SITUACAO = {"Aberto": AZUL, "Em atendimento": LARANJA, "Resolvido": VERDE}
EXPLICACAO = {
    "Aberto": "Seu chamado foi enviado e está aguardando um técnico.",
    "Em atendimento": "Um técnico já está cuidando do seu chamado.",
    "Resolvido": "Seu chamado foi resolvido.",
}


def _cortar(texto, limite):
    return texto if len(texto) <= limite else texto[:limite - 1] + "…"


def chamados_do_usuario(usuario):
    """Só os chamados feitos nos computadores desse usuário (mais novos primeiro)."""
    ids = set()
    if usuario.get("computador"):
        ids.add(usuario["computador"]["id_computador"])
    for pc in getattr(dados, "COMPUTADORES", []):        # se houver mais de um computador
        if pc.get("id_usuario") == usuario["id_usuario"]:
            ids.add(pc["id_computador"])
    meus = [c for c in CHAMADOS if c["id_computador"] in ids]
    return sorted(meus, key=lambda c: c["id_chamado"], reverse=True)


def em_andamento(usuario):
    return sum(1 for c in chamados_do_usuario(usuario) if c["situacao_chamado"] != "Resolvido")


def nome_do_problema(chamado):
    problema = next((p for p in PROBLEMAS if p["id_causa"] == chamado.get("id_causa")), None)
    return problema["nome"] if problema else "Problema não listado"


def _selo(pai, texto, cor, largura):
    return ctk.CTkLabel(pai, text=texto, text_color=BRANCO, fg_color=cor, corner_radius=10,
                        font=fonte(11, True), width=largura, height=22)


# ======================================================================
# Lista dos meus chamados
# ======================================================================
class TelaMeusChamados(Tela):
    def montar(self):
        usuario = self.app.sessao["usuario"]
        meus = chamados_do_usuario(usuario)
        abertos = sum(1 for c in meus if c["situacao_chamado"] != "Resolvido")

        self.botao_voltar(lambda: self.app.voltar_para("TelaDiagnostico"))

        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        self.titulo(caixa, "Meus chamados",
                    f"{len(meus)} chamado(s) no total, {abertos} em andamento. "
                    "Clique em “Ver” para abrir." if meus
                    else "Você ainda não abriu nenhum chamado.")

        lista = ctk.CTkScrollableFrame(caixa, fg_color=BRANCO, corner_radius=0,
                                       height=max(150, self.app.ALTURA - 230))
        lista.pack(fill="x", pady=(12, 0))
        for chamado in meus:
            self._linha(lista, chamado)

    def _linha(self, pai, chamado):
        linha = ctk.CTkFrame(pai, fg_color=FUNDO_CLARO, corner_radius=12)
        linha.pack(fill="x", pady=3, padx=(0, 6))
        linha.grid_columnconfigure(2, weight=1)
        ctk.CTkLabel(linha, text=f"#{chamado['id_chamado']:04d}", text_color=NAVY,
                     font=fonte(13, True), width=54, anchor="w"
                     ).grid(row=0, column=0, padx=(12, 4), pady=10)
        ctk.CTkLabel(linha, text=chamado["data_abertura"][:10], text_color=CINZA,
                     font=fonte(12), width=74, anchor="w").grid(row=0, column=1, padx=4)
        ctk.CTkLabel(linha, text=_cortar(nome_do_problema(chamado), 30), text_color=NAVY,
                     font=fonte(13), anchor="w").grid(row=0, column=2, sticky="w", padx=4)
        urgencia = chamado.get("urgencia_final") or chamado["urgencia_ia"]
        _selo(linha, urgencia, COR_URGENCIA[urgencia], 56).grid(row=0, column=3, padx=3)
        situacao = chamado["situacao_chamado"]
        _selo(linha, situacao, COR_SITUACAO[situacao], 98).grid(row=0, column=4, padx=3)
        ctk.CTkButton(linha, text="Ver", width=50, height=28, corner_radius=14,
                      fg_color=AZUL, hover_color=AZUL_HOVER, text_color=BRANCO,
                      font=fonte(12, True),
                      command=lambda c=chamado: self._abrir(c)
                      ).grid(row=0, column=5, padx=(4, 10))

    def _abrir(self, chamado):
        self.app.sessao["meu_chamado_id"] = chamado["id_chamado"]
        self.app.ir_para(TelaMeuChamado)


# ======================================================================
# Um chamado (detalhe)
# ======================================================================
class TelaMeuChamado(Tela):
    def montar(self):
        id_chamado = self.app.sessao["meu_chamado_id"]
        chamado = next(c for c in CHAMADOS if c["id_chamado"] == id_chamado)
        situacao = chamado["situacao_chamado"]
        urgencia = chamado.get("urgencia_final") or chamado["urgencia_ia"]

        self.botao_voltar()          # volta para a lista

        caixa = ctk.CTkFrame(self.direita, fg_color=BRANCO)
        caixa.pack(fill="both", expand=True, padx=40, pady=(72, 24))
        self.titulo(caixa, f"Chamado #{chamado['id_chamado']:04d}",
                    f"Aberto em {chamado['data_abertura']}")

        info = ctk.CTkFrame(caixa, fg_color=FUNDO_CLARO, corner_radius=12)
        info.pack(fill="x", pady=(14, 10))
        info.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(info, text="Problema:", text_color=CINZA, font=fonte(13, True),
                     anchor="w").grid(row=0, column=0, sticky="w", padx=(16, 10), pady=(10, 2))
        ctk.CTkLabel(info, text=nome_do_problema(chamado), text_color=NAVY, font=fonte(13),
                     anchor="w", justify="left", wraplength=self.largura_direita() - 230
                     ).grid(row=0, column=1, sticky="w", pady=(10, 2))
        ctk.CTkLabel(info, text="Urgência:", text_color=CINZA, font=fonte(13, True),
                     anchor="w").grid(row=1, column=0, sticky="w", padx=(16, 10), pady=2)
        _selo(info, urgencia, COR_URGENCIA[urgencia], 64).grid(row=1, column=1, sticky="w", pady=2)
        ctk.CTkLabel(info, text="Situação:", text_color=CINZA, font=fonte(13, True),
                     anchor="w").grid(row=2, column=0, sticky="w", padx=(16, 10), pady=2)
        _selo(info, situacao, COR_SITUACAO[situacao], 110).grid(row=2, column=1, sticky="w", pady=2)

        tecnico = None
        if hasattr(dados, "tecnico_por_id") and chamado.get("id_tecnico"):
            tecnico = dados.tecnico_por_id(chamado["id_tecnico"])
        linhas = [("Técnico:", tecnico["nome"].title() if tecnico else "Ainda não definido")]
        if chamado.get("data_fechamento"):
            linhas.append(("Resolvido em:", chamado["data_fechamento"]))
        for i, (rotulo, valor) in enumerate(linhas, start=3):
            ctk.CTkLabel(info, text=rotulo, text_color=CINZA, font=fonte(13, True),
                         anchor="w").grid(row=i, column=0, sticky="w", padx=(16, 10),
                                          pady=(2, 10 if i == 2 + len(linhas) else 2))
            ctk.CTkLabel(info, text=valor, text_color=NAVY, font=fonte(13), anchor="w"
                         ).grid(row=i, column=1, sticky="w",
                                pady=(2, 10 if i == 2 + len(linhas) else 2))

        ctk.CTkLabel(caixa, text=EXPLICACAO[situacao], text_color=COR_SITUACAO[situacao],
                     font=fonte(14, True), anchor="w").pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(caixa, text="Descrição enviada ao técnico:", text_color=CINZA,
                     font=fonte(13, True), anchor="w").pack(fill="x")
        texto = ctk.CTkTextbox(caixa, height=80, corner_radius=12, border_width=2,
                               border_color=AZUL, fg_color=BRANCO, text_color=NAVY,
                               font=fonte(13), wrap="word")
        texto.pack(fill="x", pady=(3, 0))
        texto.insert("1.0", chamado["descricao"])
        texto.configure(state="disabled")