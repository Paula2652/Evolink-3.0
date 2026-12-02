# -*- coding: utf-8 -*-
"""
EvoLink - Gráficos desenhados direto no Canvas do Tkinter (não precisa instalar
matplotlib). Eles se redesenham sozinhos quando o tamanho da janela muda.

Todos recebem:  pai, escala (app.escala), itens, altura (em unidades de desenho).
  itens de barras / rosca:  [(rótulo, valor, cor_ou_None), ...]
  itens de linha:           [(rótulo, valor), ...]
"""

import math
import tkinter as tk

from config import NAVY, CINZA, BRANCO, AZUL, VERDE, LARANJA, VERMELHO

PALETA = [AZUL, VERDE, LARANJA, VERMELHO, "#7B61FF", "#00A3B4", NAVY, "#E91E8C"]
COR_GRADE = "#D2DFFA"


class _Grafico(tk.Canvas):
    def __init__(self, pai, escala, itens, altura=190, fundo=BRANCO):
        super().__init__(pai, height=max(60, int(altura * escala)), bg=fundo,
                         highlightthickness=0, bd=0)
        self.e = escala
        self.itens = list(itens)
        self.fundo = fundo
        self.bind("<Configure>", lambda _evento: self.desenhar())

    # ----- ajudas -----
    def px(self, valor):
        return int(valor * self.e)

    def fonte(self, tamanho, negrito=False):
        return ("Segoe UI", -max(8, self.px(tamanho)), "bold" if negrito else "normal")

    def cor(self, indice, cor=None):
        return cor or PALETA[indice % len(PALETA)]

    def cortar(self, texto, largura_px, tamanho=10):
        maximo = max(3, int(largura_px / (self.px(tamanho) * 0.55)))
        return texto if len(texto) <= maximo else texto[:maximo - 1] + "…"

    def _vazio(self, largura, altura):
        self.create_text(largura / 2, altura / 2, text="Sem dados ainda",
                         fill=CINZA, font=self.fonte(12))

    def desenhar(self):
        self.delete("all")
        largura, altura = self.winfo_width(), self.winfo_height()
        if largura < 30 or altura < 30:
            return
        if not self.itens or all(i[1] == 0 for i in self.itens):
            self._vazio(largura, altura)
            return
        self._desenhar(largura, altura)

    def _desenhar(self, largura, altura):
        raise NotImplementedError


def _passo(maximo):
    """Intervalo 'redondo' (1, 2, 5, 10, 20...) para as linhas de grade."""
    bruto = max(1, math.ceil(maximo / 4))
    base = 10 ** math.floor(math.log10(bruto))
    for m in (1, 2, 5, 10):
        if bruto <= m * base:
            return max(1, int(m * base))
    return int(bruto)


class GraficoBarras(_Grafico):
    """Barras verticais."""

    def _desenhar(self, largura, altura):
        esq, dir_, topo, base = self.px(32), self.px(8), self.px(18), self.px(30)
        area_l, area_a = largura - esq - dir_, altura - topo - base
        maximo = max(i[1] for i in self.itens)
        passo = _passo(maximo)
        teto = math.ceil(maximo / passo) * passo
        for valor in range(0, teto + 1, passo):
            y = topo + area_a - area_a * valor / teto
            self.create_line(esq, y, largura - dir_, y, fill=COR_GRADE)
            self.create_text(esq - self.px(5), y, text=str(valor), anchor="e",
                             fill=CINZA, font=self.fonte(10))
        casa = area_l / len(self.itens)
        larg = casa * 0.55
        for k, item in enumerate(self.itens):
            rotulo, valor = item[0], item[1]
            cor = self.cor(k, item[2] if len(item) > 2 else None)
            x0 = esq + casa * k + (casa - larg) / 2
            y1 = topo + area_a
            y0 = y1 - area_a * valor / teto
            self.create_rectangle(x0, y0, x0 + larg, y1, fill=cor, outline=cor)
            self.create_text(x0 + larg / 2, y0 - self.px(8), text=str(valor),
                             fill=NAVY, font=self.fonte(11, True))
            self.create_text(x0 + larg / 2, y1 + self.px(14),
                             text=self.cortar(rotulo, casa), fill=CINZA, font=self.fonte(10))


class GraficoBarrasH(_Grafico):
    """Barras horizontais (bom para nomes compridos)."""

    def __init__(self, *args, sufixo="", **kwargs):
        self.sufixo = sufixo
        super().__init__(*args, **kwargs)

    def _desenhar(self, largura, altura):
        n = len(self.itens)
        margem = self.px(6)
        linha = min((altura - 2 * margem) / n, self.px(34))
        rotulo_l = min(largura * 0.42, self.px(190))
        x_barra = rotulo_l + self.px(10)
        x_fim = largura - self.px(46)
        maximo = max(i[1] for i in self.itens)
        for k, item in enumerate(self.itens):
            rotulo, valor = item[0], item[1]
            cor = self.cor(k, item[2] if len(item) > 2 else None)
            yc = margem + linha * k + linha / 2
            self.create_text(rotulo_l, yc, text=self.cortar(rotulo, rotulo_l), anchor="e",
                             fill=NAVY, font=self.fonte(10))
            comprimento = (x_fim - x_barra) * valor / maximo
            meia = linha * 0.28
            self.create_rectangle(x_barra, yc - meia, x_barra + max(comprimento, 2), yc + meia,
                                  fill=cor, outline=cor)
            self.create_text(x_barra + comprimento + self.px(6), yc,
                             text=f"{valor}{self.sufixo}", anchor="w",
                             fill=NAVY, font=self.fonte(11, True))


class GraficoRosca(_Grafico):
    """Rosca com legenda ao lado."""

    def _desenhar(self, largura, altura):
        total = sum(i[1] for i in self.itens)
        diametro = min(altura - self.px(16), largura * 0.46)
        raio = diametro / 2
        cx, cy = raio + self.px(8), altura / 2
        inicio = 90
        for k, item in enumerate(self.itens):
            if item[1] <= 0:
                continue
            ext = -min(359.9, 360 * item[1] / total)
            self.create_arc(cx - raio, cy - raio, cx + raio, cy + raio, start=inicio,
                            extent=ext, fill=self.cor(k, item[2] if len(item) > 2 else None),
                            outline=self.fundo, width=2)
            inicio += ext
        furo = raio * 0.58
        self.create_oval(cx - furo, cy - furo, cx + furo, cy + furo, fill=self.fundo,
                         outline=self.fundo)
        self.create_text(cx, cy - self.px(6), text=str(total), fill=NAVY,
                         font=self.fonte(20, True))
        self.create_text(cx, cy + self.px(14), text="total", fill=CINZA, font=self.fonte(10))
        x_leg = cx + raio + self.px(18)
        espaco = self.px(24)
        y = cy - espaco * len(self.itens) / 2 + espaco / 2
        for k, item in enumerate(self.itens):
            cor = self.cor(k, item[2] if len(item) > 2 else None)
            self.create_rectangle(x_leg, y - self.px(6), x_leg + self.px(12), y + self.px(6),
                                  fill=cor, outline=cor)
            pct = round(item[1] * 100 / total)
            texto = self.cortar(f"{item[0]}:  {item[1]} ({pct}%)", largura - x_leg - self.px(22))
            self.create_text(x_leg + self.px(20), y, text=texto, anchor="w",
                             fill=NAVY, font=self.fonte(11))
            y += espaco


class GraficoLinha(_Grafico):
    """Linha com pontos (evolução ao longo do tempo)."""

    def _desenhar(self, largura, altura):
        esq, dir_, topo, base = self.px(32), self.px(14), self.px(20), self.px(30)
        area_l, area_a = largura - esq - dir_, altura - topo - base
        maximo = max(i[1] for i in self.itens)
        passo = _passo(maximo)
        teto = math.ceil(maximo / passo) * passo
        for valor in range(0, teto + 1, passo):
            y = topo + area_a - area_a * valor / teto
            self.create_line(esq, y, largura - dir_, y, fill=COR_GRADE)
            self.create_text(esq - self.px(5), y, text=str(valor), anchor="e",
                             fill=CINZA, font=self.fonte(10))
        n = len(self.itens)
        passo_x = area_l / max(n - 1, 1)
        pontos = []
        for k, item in enumerate(self.itens):
            x = esq + passo_x * k if n > 1 else esq + area_l / 2
            y = topo + area_a - area_a * item[1] / teto
            pontos.append((x, y))
        if n > 1:
            self.create_line(*[c for p in pontos for c in p], fill=AZUL,
                             width=max(2, self.px(2)))
        salto = 1 if n <= 8 else 2
        for k, ((x, y), item) in enumerate(zip(pontos, self.itens)):
            r = self.px(4)
            self.create_oval(x - r, y - r, x + r, y + r, fill=AZUL, outline=BRANCO, width=2)
            self.create_text(x, y - self.px(11), text=str(item[1]), fill=NAVY,
                             font=self.fonte(10, True))
            if k % salto == 0:
                self.create_text(x, topo + area_a + self.px(14), text=item[0],
                                 fill=CINZA, font=self.fonte(10))
