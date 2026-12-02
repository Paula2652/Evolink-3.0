# -*- coding: utf-8 -*-
"""
EvoLink - Janela principal: troca as telas, guarda o histórico do botão Voltar
e adapta tudo (letras, botões, imagens) ao tamanho da janela / do monitor.
"""

from tkinter import messagebox

import customtkinter as ctk

import dados
from config import BRANCO, BASE_LARGURA, BASE_ALTURA
from tela_escolha import TelaEscolha
from usuario.login import TelaLoginUsuario
from tecnico.login import TelaLoginTecnico


class EvoLinkApp(ctk.CTk):
    # Quanto da tela do monitor a janela ocupa ao abrir (0.80 = 80%)
    PROPORCAO_LARGURA = 0.80
    PROPORCAO_ALTURA = 0.85

    # Menor tamanho que a pessoa pode dar à janela
    MIN_LARGURA = 820
    MIN_ALTURA = 500

    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.title("EvoLink - Suporte técnico inteligente")
        self.configure(fg_color=BRANCO)

        self.dpi = self._escala_dpi()
        self.escala = self.dpi        # pixels reais por unidade de desenho
        self.LARGURA = BASE_LARGURA   # tamanho da janela em unidades de desenho
        self.ALTURA = BASE_ALTURA
        self.recriando = False
        self._job = None
        self._avisou_erro_banco = False

        # tamanho inicial proporcional ao monitor
        larg_px = int(self.winfo_screenwidth() * self.PROPORCAO_LARGURA)
        alt_px = int(self.winfo_screenheight() * self.PROPORCAO_ALTURA)
        self._larg_px, self._alt_px = larg_px, alt_px
        self._calcular_escala(larg_px, alt_px)

        self.resizable(True, True)
        self.minsize(self.MIN_LARGURA, self.MIN_ALTURA)
        self._centralizar(larg_px, alt_px)

        self.container = ctk.CTkFrame(self, corner_radius=0, fg_color=BRANCO)
        self.container.pack(fill="both", expand=True)

        self.sessao = {}          # dados da pessoa e do atendimento atual
        self.historico = []       # telas anteriores (usado pelo botão Voltar)
        self.classe_atual = None
        self.tela_atual = None

        self.ir_para(TelaEscolha)
        self.bind("<Configure>", self._ao_configurar)

    # ------------------------------------------------------------------
    # Tamanho e escala
    # ------------------------------------------------------------------
    def _escala_dpi(self):
        try:
            return float(self._get_window_scaling())
        except Exception:
            return 1.0

    def _centralizar(self, larg_px, alt_px):
        """Abre a janela no meio da tela."""
        x = max(0, int((self.winfo_screenwidth() - larg_px) / 2))
        y = max(0, int((self.winfo_screenheight() - alt_px) / 2) - 20)
        self.geometry(f"{int(larg_px / self.dpi)}x{int(alt_px / self.dpi)}+{x}+{y}")

    def _calcular_escala(self, larg_px, alt_px):
        """Define o quanto as telas são ampliadas para caber na janela."""
        total = min(larg_px / BASE_LARGURA, alt_px / BASE_ALTURA)
        escala_widgets = max(0.7, min(total / self.dpi, 2.6))
        ctk.set_widget_scaling(escala_widgets)
        self.escala = escala_widgets * self.dpi
        self.LARGURA = int(larg_px / self.escala)
        self.ALTURA = int(alt_px / self.escala)

    def _ao_configurar(self, evento):
        if evento.widget is not self:
            return
        # espera a pessoa terminar de arrastar antes de redesenhar
        if self._job is not None:
            self.after_cancel(self._job)
        self._job = self.after(180, self._redimensionar)

    def _redimensionar(self):
        self._job = None
        larg_px, alt_px = self.winfo_width(), self.winfo_height()
        if abs(larg_px - self._larg_px) < 4 and abs(alt_px - self._alt_px) < 4:
            return
        self._larg_px, self._alt_px = larg_px, alt_px
        self._calcular_escala(larg_px, alt_px)
        self._recriar_tela()

    def _recriar_tela(self):
        """Desenha de novo a tela atual no tamanho novo, sem perder o que a
        pessoa já digitou."""
        if self.classe_atual is None:
            return
        estado = self.tela_atual.estado() if self.tela_atual else {}
        self.recriando = True
        try:
            self._mostrar(self.classe_atual)
            self.tela_atual.restaurar(estado)
        finally:
            self.recriando = False

    # ------------------------------------------------------------------
    # Navegação
    # ------------------------------------------------------------------
    def _atualizar_dados(self):
        """Recarrega as listas a partir do banco a cada tela: assim o técnico enxerga
        na hora os chamados abertos pelos usuários em outros computadores."""
        try:
            dados.recarregar()
            self._avisou_erro_banco = False
        except Exception as erro:                      # noqa: BLE001
            if not self._avisou_erro_banco:            # avisa uma vez só, não a cada tela
                self._avisou_erro_banco = True
                messagebox.showwarning(
                    "EvoLink", "Não consegui falar com o banco de dados.\n"
                    "Os dados na tela podem estar desatualizados.\n\n" + str(erro))

    def _mostrar(self, classe):
        self._atualizar_dados()
        if self.tela_atual is not None:
            self.tela_atual.destroy()
        self.classe_atual = classe
        self.tela_atual = classe(self)
        self.tela_atual.pack(fill="both", expand=True)

    def ir_para(self, classe):
        """Abre uma tela nova e lembra de onde a pessoa veio."""
        if self.classe_atual is not None:
            self.historico.append(self.classe_atual)
        self._mostrar(classe)

    def voltar(self):
        """Volta para a tela anterior."""
        if self.historico:
            self._mostrar(self.historico.pop())

    def voltar_para(self, nome_classe):
        """Volta várias telas de uma vez, até chegar na tela com esse nome
        (ex.: "TelaDiagnostico")."""
        while self.historico and self.historico[-1].__name__ != nome_classe:
            self.historico.pop()
        self.voltar()

    def ir_para_inicio(self):
        """Volta para a primeira janela ("Sou usuário" / "Sou técnico"),
        encerrando o atendimento e saindo da conta."""
        self.sessao.clear()
        self.historico.clear()
        self.classe_atual = None
        self.ir_para(TelaEscolha)

    def escolher_perfil(self, perfil):
        if perfil == "usuario":
            self.ir_para(TelaLoginUsuario)
        else:
            self.ir_para(TelaLoginTecnico)