# -*- coding: utf-8 -*-
"""
EvoLink (usuário) - Ilustrações 2D do passo a passo.

Os desenhos são feitos pelo próprio programa (Pillow), então não precisa de
nenhum arquivo de imagem. Cada passo de cada problema tem uma cena em
ILUSTRACAO_PASSOS; imagem_passo(id_causa, numero_do_passo) devolve a imagem,
já com o número do passo no canto, no estilo de um guia visual (telas do
Windows, menus, botões e o cursor do mouse mostrando onde clicar).
"""

from PIL import Image, ImageDraw, ImageFilter, ImageFont

LARG, ALT = 320, 200          # tamanho do desenho (unidades lógicas)
ESC = 4                       # desenha em 4x e reduz (bordas suaves)
SAIDA = (960, 600)            # tamanho final da imagem
BORDA_Q = 7                   # espessura da moldura roxa

# paleta (a mesma do EvoLink + roxo da moldura)
FUNDO = "#F2F6FF"
BORDA = "#C9D8F5"
AZUL = "#1E6FFF"
NAVY = "#0B1F6B"
AZUL_CL = "#E1EBFF"
CINZA = "#5A6785"
CINZA_CL = "#D5DCEB"
BRANCO = "#FFFFFF"
VERDE = "#1E9E5A"
VERM = "#D93025"
LARANJA = "#F29900"
AMARELO = "#FFD84D"
ESCURO = "#2B3A67"
TELA = "#CFE0FF"
ROXO = "#7C4DFF"
ROXO_ESC = "#3A1D99"
JANELA_ESC = "#202638"
WIN_AZUL = "#0F6CBD"

_fontes = {}


def _fonte(tam, neg=True):
    chave = (tam, neg)
    if chave not in _fontes:
        nomes = (("seguisb.ttf", "segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf") if neg
                 else ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"))
        for nome in nomes:
            try:
                _fontes[chave] = ImageFont.truetype(nome, int(tam * ESC))
                break
            except OSError:
                continue
        else:
            _fontes[chave] = ImageFont.load_default(int(tam * ESC))
    return _fontes[chave]


def _hex(cor):
    cor = cor.lstrip("#")
    return tuple(int(cor[i:i + 2], 16) for i in (0, 2, 4))


def _degrade(w, h, c0, c1, diagonal=False):
    """Imagem com degradê vertical (ou diagonal) de c0 para c1."""
    a, b = _hex(c0), _hex(c1)
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    if diagonal:
        total = w + h
        for k in range(0, total, 2):
            t = k / total
            cor = tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
            d.line((k, 0, k - h, h), fill=cor, width=3)
    else:
        for y in range(h):
            t = y / max(1, h - 1)
            d.line((0, y, w, y), fill=tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)))
    return img


class Pincel:
    """Desenha em coordenadas lógicas (320x200)."""

    def __init__(self, numero=None, fundo="claro"):
        self.numero = numero
        W, H = LARG * ESC, ALT * ESC
        if fundo == "win":
            self.img = _degrade(W, H, "#0B2D86", "#3C8BFF", True)
            self.d = ImageDraw.Draw(self.img)
            for cx, cy, rx, ry, cor in ((250, 40, 150, 60, "#2F78F0"), (80, 190, 170, 70, "#1B54C8"),
                                         (300, 150, 120, 50, "#5BA2FF")):
                self.d.ellipse(((cx - rx) * ESC, (cy - ry) * ESC, (cx + rx) * ESC, (cy + ry) * ESC),
                               fill=cor)
            self.img = self.img.filter(ImageFilter.GaussianBlur(14 * ESC))
        elif fundo == "escuro":
            self.img = _degrade(W, H, "#241A63", "#4A33A8", True)
        else:
            self.img = _degrade(W, H, "#F4F2FF", "#D9D5F4")
        self.d = ImageDraw.Draw(self.img)

    def _s(self, v):
        return [c * ESC for c in v]

    def r(self, x0, y0, x1, y1, cor=BRANCO, borda=None, w=0, raio=0):
        self.d.rounded_rectangle(self._s((x0, y0, x1, y1)), radius=raio * ESC, fill=cor,
                                 outline=borda, width=int(w * ESC))

    def e(self, cx, cy, rx, ry=None, cor=BRANCO, borda=None, w=0):
        ry = rx if ry is None else ry
        self.d.ellipse(self._s((cx - rx, cy - ry, cx + rx, cy + ry)), fill=cor,
                       outline=borda, width=int(w * ESC))

    def l(self, pts, cor=NAVY, w=3):
        pts = [(pts[i] * ESC, pts[i + 1] * ESC) for i in range(0, len(pts), 2)]
        self.d.line(pts, fill=cor, width=int(w * ESC), joint="curve")
        raio = w * ESC / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse((x - raio, y - raio, x + raio, y + raio), fill=cor)

    def pg(self, pts, cor=NAVY, borda=None):
        self.d.polygon(self._s(pts), fill=cor, outline=borda)

    def arco(self, cx, cy, r, ini, fim, cor=NAVY, w=3):
        self.d.arc(self._s((cx - r, cy - r, cx + r, cy + r)), ini, fim, fill=cor, width=int(w * ESC))

    def t(self, x, y, texto, tam=12, cor=NAVY, ancora="mm", neg=True):
        self.d.text((x * ESC, y * ESC), texto, font=_fonte(tam, neg), fill=cor, anchor=ancora)

    def sombra(self, x0, y0, x1, y1, raio=8, desloc=3):
        """Sombra suave embaixo de uma janela ou objeto."""
        self.r(x0 + 1, y0 + desloc, x1 + 1, y1 + desloc + 2, "#1A1450", raio=raio)

    def seta(self, x0, y0, x1, y1, cor=LARANJA, w=5):
        import math
        ang = math.atan2(y1 - y0, x1 - x0)
        cab = 11
        bx, by = x1 - cab * 0.8 * math.cos(ang), y1 - cab * 0.8 * math.sin(ang)
        self.l((x0, y0, bx, by), cor, w)
        a1, a2 = ang + 2.6, ang - 2.6
        self.pg((x1, y1, x1 + cab * math.cos(a1), y1 + cab * math.sin(a1),
                 x1 + cab * math.cos(a2), y1 + cab * math.sin(a2)), cor)

    def anel(self, cx, cy, r, cor=LARANJA):
        self.e(cx, cy, r, cor=None, borda=cor, w=3.5)

    def legenda(self, texto, y=184):
        """Faixa escura com o texto de orientação, na parte de baixo."""
        larg = len(texto) * 5.4 + 22
        self.r(160 - larg / 2, y - 10, 160 + larg / 2, y + 10, "#1B1550", raio=10)
        self.t(160, y, texto, 9.5, BRANCO)

    def _acabamento(self):
        """Moldura roxa arredondada, número do passo e cantos transparentes."""
        W, H = self.img.size
        b = BORDA_Q * ESC
        raio = 22 * ESC
        moldura = _degrade(W, H, ROXO, ROXO_ESC, True)
        anel = Image.new("L", (W, H), 0)
        da = ImageDraw.Draw(anel)
        da.rounded_rectangle((0, 0, W - 1, H - 1), radius=raio, fill=255)
        da.rounded_rectangle((b, b, W - 1 - b, H - 1 - b), radius=raio - b, fill=0)
        self.img.paste(moldura, (0, 0), anel)
        if self.numero:
            cx, cy, rr = 27 * ESC, 27 * ESC, 14.5 * ESC
            self.d = ImageDraw.Draw(self.img)
            self.d.ellipse((cx - rr - 3, cy - rr - 3, cx + rr + 3, cy + rr + 3), fill="#2A1470")
            self.d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill="#8A4DFF", outline=BRANCO,
                           width=int(1.6 * ESC))
            self.d.text((cx, cy), str(self.numero), font=_fonte(16), fill=BRANCO, anchor="mm")
        recorte = Image.new("L", (W, H), 0)
        ImageDraw.Draw(recorte).rounded_rectangle((0, 0, W - 1, H - 1), radius=raio, fill=255)
        saida = self.img.convert("RGBA")
        saida.putalpha(recorte)
        return saida

    def imagem(self):
        return self._acabamento().resize(SAIDA, Image.LANCZOS)


# ======================================================================
# Peças reutilizáveis
# ======================================================================
def xis(p, cx, cy, r=11, cor=VERM):
    p.e(cx, cy, r, cor=cor)
    k = r * 0.45
    p.l((cx - k, cy - k, cx + k, cy + k), BRANCO, 3.5)
    p.l((cx - k, cy + k, cx + k, cy - k), BRANCO, 3.5)


def certo(p, cx, cy, r=11, cor=VERDE):
    p.e(cx, cy, r, cor=cor)
    p.l((cx - r * 0.45, cy, cx - r * 0.1, cy + r * 0.4, cx + r * 0.5, cy - r * 0.35), BRANCO, 3.5)


def monitor(p, x, y, w=110, h=70, tela=TELA, led=None):
    p.r(x, y, x + w, y + h, ESCURO, raio=7)
    p.r(x + 6, y + 6, x + w - 6, y + h - 8, tela, raio=3)
    p.r(x + w / 2 - 6, y + h, x + w / 2 + 6, y + h + 12, CINZA)
    p.r(x + w / 2 - 22, y + h + 12, x + w / 2 + 22, y + h + 18, CINZA, raio=3)
    if led:
        p.e(x + w - 12, y + h - 4, 2.5, cor=led)


def notebook(p, x, y, w=120, h=72, tela=TELA):
    p.r(x, y, x + w, y + h, ESCURO, raio=6)
    p.r(x + 6, y + 6, x + w - 6, y + h - 5, tela, raio=3)
    p.pg((x - 14, y + h + 1, x + w + 14, y + h + 1, x + w + 6, y + h + 12, x - 6, y + h + 12), CINZA)
    p.r(x + w / 2 - 12, y + h + 1, x + w / 2 + 12, y + h + 4, CINZA_CL)


def gabinete(p, x, y, w=56, h=96, luz=None):
    p.r(x, y, x + w, y + h, ESCURO, raio=7)
    p.r(x + 8, y + 10, x + w - 8, y + 16, CINZA)
    p.r(x + 8, y + 22, x + w - 8, y + 28, CINZA)
    p.e(x + w / 2, y + h - 22, 8, cor=luz or CINZA, borda=BRANCO, w=2)
    p.l((x + w / 2, y + h - 27, x + w / 2, y + h - 22), BRANCO, 2)


def tomada(p, x, y, s=1.0):
    p.r(x, y, x + 54 * s, y + 54 * s, BRANCO, CINZA, 2, raio=9)
    p.r(x + 15 * s, y + 18 * s, x + 21 * s, y + 34 * s, ESCURO, raio=2)
    p.r(x + 33 * s, y + 18 * s, x + 39 * s, y + 34 * s, ESCURO, raio=2)


def plugue(p, x, y, cor=NAVY):
    """Plugue apontando para a direita; (x, y) é o centro da ponta."""
    p.r(x - 36, y - 15, x - 4, y + 15, cor, raio=7)
    p.r(x - 4, y - 9, x + 14, y - 5, CINZA)
    p.r(x - 4, y + 5, x + 14, y + 9, CINZA)
    p.l((x - 36, y, x - 64, y, x - 76, y + 22), cor, 5)


def wifi(p, cx, cy, s=1.0, cor=AZUL):
    for r in (30, 20, 10):
        p.arco(cx, cy + 14 * s, r * s, 225, 315, cor, 5 * s)
    p.e(cx, cy + 14 * s, 4 * s, cor=cor)


def janela(p, x, y, w, h, titulo="", cor=AZUL):
    p.r(x, y, x + w, y + h, BRANCO, CINZA_CL, 2, raio=6)
    p.r(x, y, x + w, y + 16, cor, raio=6)
    p.r(x, y + 9, x + w, y + 16, cor)
    for i in range(3):
        p.e(x + w - 9 - i * 9, y + 8, 2.5, cor=BRANCO)
    if titulo:
        p.t(x + 8, y + 8, titulo, 8, BRANCO, "lm")


def pessoa(p, x, y, s=1.0, cor=AZUL):
    p.e(x, y - 12 * s, 7 * s, cor=cor)
    p.r(x - 12 * s, y - 2 * s, x + 12 * s, y + 24 * s, cor, raio=9 * s)


def teclas(p, x, y, rotulos, larg=40, alt=26):
    for i, rot in enumerate(rotulos):
        xi = x + i * (larg + 7)
        p.r(xi, y + 3, xi + larg, y + alt + 3, CINZA_CL, raio=6)
        p.r(xi, y, xi + larg, y + alt, BRANCO, CINZA, 2, raio=6)
        p.t(xi + larg / 2, y + alt / 2, rot, 10)


def engrenagem(p, cx, cy, r=22, cor=CINZA):
    import math
    for i in range(8):
        a = i * math.pi / 4
        p.l((cx + r * 0.7 * math.cos(a), cy + r * 0.7 * math.sin(a),
             cx + r * 1.15 * math.cos(a), cy + r * 1.15 * math.sin(a)), cor, r * 0.38)
    p.e(cx, cy, r * 0.85, cor=cor)
    p.e(cx, cy, r * 0.38, cor=FUNDO)


def relogio(p, cx, cy, r=26):
    p.e(cx, cy, r, cor=BRANCO, borda=NAVY, w=4)
    p.l((cx, cy, cx, cy - r * 0.6), NAVY, 3)
    p.l((cx, cy, cx + r * 0.45, cy + r * 0.2), AZUL, 3)


def lixeira(p, x, y, s=1.0):
    p.r(x + 6 * s, y + 12 * s, x + 44 * s, y + 56 * s, CINZA, raio=5)
    p.r(x, y + 4 * s, x + 50 * s, y + 12 * s, ESCURO, raio=3)
    p.r(x + 17 * s, y, x + 33 * s, y + 6 * s, ESCURO, raio=2)
    for i in (16, 25, 34):
        p.l((x + i * s, y + 20 * s, x + i * s, y + 48 * s), BRANCO, 2)


def pasta(p, x, y, w=60, h=44, cor=LARANJA):
    p.r(x, y, x + w * 0.45, y + 12, cor, raio=4)
    p.r(x, y + 7, x + w, y + h, cor, raio=6)
    p.r(x, y + 14, x + w, y + h, AMARELO, raio=6)


def pendrive(p, x, y, cor=AZUL):
    p.r(x, y - 12, x + 34, y + 12, cor, raio=6)
    p.r(x + 34, y - 8, x + 56, y + 8, CINZA_CL, CINZA, 2)
    p.r(x + 40, y - 3, x + 44, y + 1, CINZA)
    p.r(x + 48, y - 3, x + 52, y + 1, CINZA)
    p.e(x + 10, y, 3, cor=BRANCO)


def alto_falante(p, cx, cy, s=1.0, cor=NAVY, ondas=True):
    p.r(cx - 20 * s, cy - 9 * s, cx - 6 * s, cy + 9 * s, cor)
    p.pg((cx - 8 * s, cy - 9 * s, cx + 10 * s, cy - 22 * s, cx + 10 * s, cy + 22 * s,
          cx - 8 * s, cy + 9 * s), cor)
    if ondas:
        for r in (14, 24):
            p.arco(cx + 10 * s, cy, r * s, -50, 50, AZUL, 4 * s)


def envelope(p, x, y, w=70, h=48, cor=BRANCO):
    p.r(x, y, x + w, y + h, cor, NAVY, 3, raio=6)
    p.l((x + 4, y + 6, x + w / 2, y + h * 0.58, x + w - 4, y + 6), NAVY, 3)


def escudo(p, cx, cy, s=1.0, cor=AZUL):
    p.pg((cx - 26 * s, cy - 28 * s, cx, cy - 36 * s, cx + 26 * s, cy - 28 * s,
          cx + 24 * s, cy + 8 * s, cx, cy + 34 * s, cx - 24 * s, cy + 8 * s), cor)
    p.pg((cx - 18 * s, cy - 22 * s, cx, cy - 28 * s, cx + 18 * s, cy - 22 * s,
          cx + 17 * s, cy + 5 * s, cx, cy + 25 * s, cx - 17 * s, cy + 5 * s), AZUL_CL)


def cadeado(p, cx, cy, s=1.0, cor=NAVY):
    p.arco(cx, cy - 8 * s, 14 * s, 180, 360, cor, 5 * s)
    p.l((cx - 14 * s, cy - 8 * s, cx - 14 * s, cy), cor, 5 * s)
    p.l((cx + 14 * s, cy - 8 * s, cx + 14 * s, cy), cor, 5 * s)
    p.r(cx - 22 * s, cy, cx + 22 * s, cy + 30 * s, cor, raio=6)
    p.e(cx, cy + 14 * s, 4 * s, cor=AMARELO)


def aviso(p, cx, cy, s=1.0):
    p.pg((cx, cy - 30 * s, cx + 32 * s, cy + 24 * s, cx - 32 * s, cy + 24 * s), LARANJA)
    p.l((cx, cy - 12 * s, cx, cy + 6 * s), BRANCO, 5 * s)
    p.e(cx, cy + 15 * s, 3 * s, cor=BRANCO)


def mouse_obj(p, cx, cy, s=1.0, cor=ESCURO):
    p.r(cx - 16 * s, cy - 24 * s, cx + 16 * s, cy + 24 * s, cor, raio=16 * s)
    p.l((cx - 16 * s, cy - 6 * s, cx + 16 * s, cy - 6 * s), BRANCO, 2)
    p.l((cx, cy - 24 * s, cx, cy - 6 * s), BRANCO, 2)


def impressora_obj(p, x, y, s=1.0):
    p.r(x + 22 * s, y, x + 78 * s, y + 24 * s, BRANCO, CINZA, 3 * s, raio=3)
    p.r(x, y + 22 * s, x + 100 * s, y + 62 * s, ESCURO, raio=9 * s)
    p.r(x + 16 * s, y + 52 * s, x + 84 * s, y + 78 * s, BRANCO, CINZA, 3 * s, raio=2)
    for i in (60, 67):
        p.l((x + 24 * s, y + i * s, x + 76 * s, y + i * s), CINZA_CL, 2 * s)
    p.e(x + 86 * s, y + 34 * s, 3.5 * s, cor=VERDE)


def texto_chip(p, x, y, texto, cor=AZUL, tam=11, larg=None):
    larg = larg or (len(texto) * tam * 0.62 + 18)
    p.r(x - larg / 2, y - 12, x + larg / 2, y + 12, cor, raio=12)
    p.t(x, y, texto, tam, BRANCO)


# ======================================================================
# Peças de tela (estilo Windows 11): janelas, menus, botões, cursor...
# ======================================================================
def cursor(p, x, y):
    """Setinha do mouse; (x, y) é a ponta."""
    pts = (x, y, x, y + 17, x + 4.5, y + 13, x + 8, y + 20, x + 11, y + 18.5, x + 7.5, y + 12, x + 13, y + 12)
    p.pg(pts, BRANCO, "#101010")
    p.l(pts + pts[:2], "#101010", 1.1)


def win(p, x, y, w, h, titulo="", escuro=False, sombra=True):
    """Janela com barra de título e botões - □ ✕."""
    if sombra:
        p.sombra(x, y, x + w, y + h, 7, 3)
    p.r(x, y, x + w, y + h, JANELA_ESC if escuro else "#F7F8FC", raio=7)
    cor_t = BRANCO if escuro else "#1B1F2A"
    if titulo:
        tx = x + (34 if (x < 46 and y < 36) else 8)       # desvia do número do passo
        p.t(tx, y + 9, titulo, 8, cor_t, "lm", neg=False)
    cx = x + w - 9
    p.l((cx - 3, y + 6, cx + 3, y + 12), cor_t, 1)
    p.l((cx - 3, y + 12, cx + 3, y + 6), cor_t, 1)
    p.r(cx - 22, y + 6, cx - 16, y + 12, None, cor_t, 1)
    p.l((cx - 38, y + 9, cx - 32, y + 9), cor_t, 1)


def botao(p, x, y, w, h, texto, tipo="neutro", tam=8.5):
    if tipo == "primario":
        p.r(x, y, x + w, y + h, WIN_AZUL, raio=4)
        cor = BRANCO
    elif tipo == "perigo":
        p.r(x, y, x + w, y + h, VERM, raio=4)
        cor = BRANCO
    else:
        p.r(x, y, x + w, y + h, BRANCO, "#9AA3B8", 1, raio=4)
        cor = "#1B1F2A"
    p.t(x + w / 2, y + h / 2, texto, tam, cor, neg=False)


def toggle(p, x, y, ligado, w=24, h=12):
    if ligado:
        p.r(x, y, x + w, y + h, WIN_AZUL, raio=h / 2)
        p.e(x + w - h / 2, y + h / 2, h / 2 - 2.5, cor=BRANCO)
    else:
        p.r(x, y, x + w, y + h, None, "#4A5168", 1.2, raio=h / 2)
        p.e(x + h / 2, y + h / 2, h / 2 - 3.5, cor="#4A5168")


def logo_win(p, cx, cy, s=7, cor=AZUL):
    for dx in (-1, 1):
        for dy in (-1, 1):
            p.r(cx + dx * s * 0.55 - s * 0.5, cy + dy * s * 0.55 - s * 0.5,
                cx + dx * s * 0.55 + s * 0.5, cy + dy * s * 0.55 + s * 0.5, cor, raio=0.8)


def barra_tarefas(p, destaque=None, wifi_ok=True, mudo=False, y=172):
    """Barra de tarefas do Windows 11 na parte de baixo."""
    p.r(BORDA_Q, y, LARG - BORDA_Q, ALT - BORDA_Q, "#E9EDF7", raio=0)
    p.l((BORDA_Q, y, LARG - BORDA_Q, y), "#C4CCDD", 1)
    logo_win(p, 120, y + 10.5, 6)
    p.e(142, y + 10, 4, cor=None, borda="#394055", w=1.4)
    p.l((145, y + 13, 148, y + 16), "#394055", 1.4)
    p.r(158, y + 5, 172, y + 16, "#F2B53A", raio=2)
    p.e(190, y + 10.5, 6, cor="#2B8CE0")
    # bandeja do sistema
    wifi(p, 247, y + 2, 0.25, "#2B3350" if wifi_ok else "#9AA3B8")
    if not wifi_ok:
        p.l((241, y + 15, 253, y + 6), VERM, 1.4)
    alto_falante(p, 266, y + 10.5, 0.28, "#2B3350" if not mudo else VERM, ondas=False)
    p.t(298, y + 7, "14:32", 7, "#1B1F2A", neg=False)
    p.t(298, y + 15, "01/12", 6, "#1B1F2A", neg=False)
    if destaque:
        p.anel(destaque[0], destaque[1], 10)


def menu(p, x, y, w, itens, sel=None, escuro=True, h=14):
    """Menu de contexto; `sel` é o índice do item marcado."""
    total = len(itens) * h + 6
    p.sombra(x, y, x + w, y + total, 6, 3)
    p.r(x, y, x + w, y + total, "#2B2F3E" if escuro else BRANCO, "#434A5E" if escuro else "#C9D0E0",
        1, raio=6)
    for i, item in enumerate(itens):
        yi = y + 3 + i * h
        if i == sel:
            p.r(x + 3, yi, x + w - 3, yi + h - 1, "#3D63B8" if escuro else "#CFE0FF", raio=3)
        p.t(x + 10, yi + h / 2 - 0.5, item, 8, BRANCO if escuro else "#1B1F2A", "lm", neg=False)


def campo_texto(p, x, y, w, h, texto, cor="#1B1F2A", foco=False):
    p.r(x, y, x + w, y + h, BRANCO, WIN_AZUL if foco else "#9AA3B8", 1.4 if foco else 1, raio=4)
    p.t(x + 6, y + h / 2, texto, 8.5, cor, "lm", neg=False)


def progresso(p, x, y, w, h, pct, cor=VERDE, fundo="#D5DAE6"):
    p.r(x, y, x + w, y + h, fundo, raio=h / 2)
    p.r(x, y, x + max(h, w * pct), y + h, cor, raio=h / 2)


def logo_app(p, cx, cy, r, cor, letra=""):
    p.e(cx, cy, r, cor=cor)
    if letra:
        p.t(cx, cy, letra, r * 1.15, BRANCO)


def linha(p, x, y, w, h, texto, sel=False, cor="#1B1F2A", tam=8.5, neg=False):
    if sel:
        p.r(x, y, x + w, y + h, "#CFE0FF", raio=3)
    p.t(x + 6, y + h / 2, texto, tam, cor, "lm", neg=neg)


def icone_pasta(p, x, y, s=1.0):
    p.r(x, y, x + 9 * s, y + 4 * s, "#E0A026", raio=1.5)
    p.r(x, y + 2 * s, x + 18 * s, y + 13 * s, "#F6C945", raio=2)


def chip_tecla(p, x, y, texto, w=None):
    w = w or (len(texto) * 5 + 12)
    p.r(x, y + 2, x + w, y + 17, "#161A2B", raio=4)
    p.r(x, y, x + w, y + 15, "#2E3550", "#6F7BA6", 1, raio=4)
    p.t(x + w / 2, y + 7.5, texto, 8, BRANCO)
    return w


def teclas_atalho(p, x, y, teclas_):
    """Desenha 'Ctrl + Shift + Esc'; devolve onde terminou."""
    for i, tk in enumerate(teclas_):
        w = chip_tecla(p, x, y, tk)
        x += w + 3
        if i < len(teclas_) - 1:
            p.t(x + 2, y + 8, "+", 9, BRANCO)
            x += 9
    return x


# ======================================================================
# Cenas
# ======================================================================
CENAS = {}
FUNDOS = {}


def cena(nome, fundo="claro"):
    def reg(f):
        CENAS[nome] = f
        FUNDOS[nome] = fundo
        return f
    return reg


@cena("generico")
def _generico(p):
    p.e(160, 100, 40, cor=AZUL_CL, borda=AZUL, w=4)
    p.t(160, 100, "?", 44, AZUL)


@cena("ligar_sinais")
def _ligar(p):
    gabinete(p, 70, 40, 62, 112, luz=VERDE)
    p.anel(101, 125, 17)
    p.seta(212, 70, 152, 120)
    p.r(180, 28, 296, 70, BRANCO, CINZA_CL, 2, raio=10)
    p.t(238, 42, "Luz acende?", 11)
    p.t(238, 58, "Ventilador gira?", 11)


@cena("cabo_energia")
def _cabo(p):
    tomada(p, 232, 70)
    plugue(p, 214, 97)
    p.seta(120, 150, 180, 112)
    p.t(100, 52, "Empurre até o fim", 12, NAVY)
    p.anel(226, 97, 30)


@cena("tomada_teste")
def _tomada_teste(p):
    tomada(p, 60, 60, 1.4)
    p.r(170, 82, 232, 122, ESCURO, raio=8)
    p.r(232, 92, 250, 99, CINZA)
    p.r(232, 107, 250, 114, CINZA)
    p.l((250, 96, 250, 96), CINZA, 1)
    p.l((136, 102, 170, 102), NAVY, 5)
    p.t(201, 102, "USB", 11, BRANCO)
    certo(p, 270, 62, 15)
    p.t(160, 165, "Teste direto na parede", 12)


@cena("chave_fonte")
def _chave(p):
    p.r(60, 30, 260, 170, ESCURO, raio=10)
    p.r(84, 56, 144, 144, CINZA, raio=6)
    p.r(100, 78, 128, 122, BRANCO, raio=5)
    p.r(100, 78, 128, 98, VERDE, raio=5)
    p.t(114, 88, "I", 14, BRANCO)
    p.t(114, 112, "O", 14, CINZA)
    p.seta(200, 96, 150, 86)
    p.t(210, 120, "Deixe em  I", 13, BRANCO, "lm")
    p.anel(114, 88, 20)


@cena("segurar30")
def _segurar30(p):
    notebook(p, 60, 36, 110, 66)
    p.e(242, 80, 22, cor=BRANCO, borda=NAVY, w=4)
    p.arco(242, 80, 11, -60, 240, AZUL, 4)
    p.l((242, 68, 242, 80), AZUL, 4)
    p.anel(242, 80, 30)
    relogio(p, 242, 152, 18)
    p.t(272, 152, "30 s", 14, NAVY, "lm")
    p.l((70, 160, 96, 160, 106, 172), CINZA, 4)
    xis(p, 120, 164, 10)
    p.t(70, 182, "Sem carregador", 10, CINZA, "lm")


@cena("segurar10")
def _segurar10(p):
    p.e(110, 100, 36, cor=BRANCO, borda=NAVY, w=5)
    p.arco(110, 100, 18, -60, 240, AZUL, 5)
    p.l((110, 82, 110, 100), AZUL, 5)
    p.anel(110, 100, 48)
    relogio(p, 236, 100, 30)
    p.t(236, 150, "10 segundos", 13, NAVY)
    p.seta(158, 100, 200, 100)


@cena("desconectar_usb")
def _desc_usb(p):
    gabinete(p, 40, 40, 62, 112)
    p.r(102, 62, 110, 72, CINZA)
    pendrive(p, 160, 66)
    p.seta(220, 86, 262, 86)
    p.l((102, 118, 140, 118, 150, 140, 180, 140), NAVY, 5)
    p.r(180, 130, 214, 150, ESCURO, raio=4)
    p.seta(212, 150, 262, 168)
    xis(p, 272, 172, 11)


@cena("chamado")
def _chamado(p):
    p.e(100, 92, 40, cor=AZUL)
    p.e(100, 92, 30, cor=AZUL_CL)
    p.e(100, 86, 12, cor=AZUL)
    p.r(84, 98, 116, 120, AZUL, raio=10)
    p.arco(100, 88, 40, 180, 360, NAVY, 9)
    p.r(56, 84, 66, 108, NAVY, raio=4)
    p.r(134, 84, 144, 108, NAVY, raio=4)
    p.l((140, 106, 140, 122, 118, 124), NAVY, 4)
    p.r(176, 52, 286, 142, BRANCO, AZUL, 3, raio=10)
    p.t(231, 70, "CHAMADO", 12, AZUL)
    for i, y in enumerate((88, 102, 116)):
        p.r(190, y, 272 - i * 16, y + 6, CINZA_CL, raio=3)
    certo(p, 266, 130, 11)
    p.t(160, 176, "Abra um chamado", 13, NAVY)


@cena("anotar")
def _anotar(p):
    p.r(80, 34, 200, 168, BRANCO, CINZA, 3, raio=8)
    for i in range(5):
        p.l((96, 62 + i * 20, 184, 62 + i * 20), CINZA_CL, 3)
    p.t(140, 48, "Anote", 12, AZUL)
    p.pg((222, 60, 238, 52, 262, 124, 246, 134), LARANJA)
    p.pg((246, 134, 262, 124, 236, 146), AMARELO)
    p.pg((222, 60, 238, 52, 246, 66, 230, 74), AZUL)


@cena("calor_mao")
def _calor(p):
    notebook(p, 50, 56, 110, 62)
    for x in (172, 190, 208):
        p.l((x, 120, x + 8, 106, x, 92, x + 8, 78), VERM, 4)
    p.r(236, 50, 248, 130, BRANCO, VERM, 3, raio=6)
    p.e(242, 136, 12, cor=VERM)
    p.r(239, 84, 245, 130, VERM)
    p.t(160, 172, "Ar muito quente?", 12)


@cena("ventilacao")
def _vent(p):
    notebook(p, 90, 40, 110, 62)
    for i in range(4):
        p.l((220, 80 + i * 8, 260, 80 + i * 8), AZUL, 4)
    p.seta(212, 112, 270, 112, AZUL, 4)
    p.seta(30, 112, 84, 112, AZUL, 4)
    p.t(160, 170, "Deixe as saídas de ar livres", 12)


@cena("superficie")
def _superficie(p):
    p.r(30, 126, 290, 142, "#C9A06B", raio=3)
    p.r(60, 142, 72, 178, "#C9A06B")
    p.r(248, 142, 260, 178, "#C9A06B")
    notebook(p, 100, 52, 110, 56)
    p.seta(80, 120, 80, 100, AZUL, 4)
    p.seta(250, 120, 250, 100, AZUL, 4)
    certo(p, 266, 52, 13)
    p.t(100, 24, "Mesa dura e plana", 12)


@cena("cabo_firme")
def _cabo_firme(p):
    notebook(p, 40, 60, 110, 62)
    p.l((150, 128, 184, 138, 200, 110), NAVY, 5)
    p.r(196, 76, 236, 112, ESCURO, raio=6)
    plugue(p, 252, 150)
    p.e(292, 90, 14, cor=AMARELO)
    p.l((292, 82, 286, 92, 296, 90, 290, 100), NAVY, 3)
    p.t(236, 56, "Sem fios descascados", 11, NAVY)


@cena("extensao")
def _extensao(p):
    p.r(70, 84, 250, 118, BRANCO, CINZA, 3, raio=8)
    for i in range(4):
        p.r(86 + i * 40, 92, 108 + i * 40, 110, ESCURO, raio=4)
    p.l((70, 100, 40, 100, 30, 140), NAVY, 5)
    xis(p, 160, 50, 15)
    p.t(160, 160, "Evite extensões longas", 12)


@cena("esperar")
def _esperar(p):
    relogio(p, 110, 100, 46)
    p.t(220, 84, "Espere", 18, NAVY)
    p.t(220, 112, "um pouco", 14, CINZA)
    p.arco(110, 100, 58, 200, 340, AZUL, 4)


@cena("lampada")
def _lampada(p):
    p.e(160, 84, 30, cor=AMARELO, borda=LARANJA, w=3)
    p.r(146, 108, 174, 128, CINZA, raio=4)
    p.r(150, 128, 170, 138, ESCURO, raio=4)
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        p.l((160 + 42 * math.cos(a), 84 + 42 * math.sin(a),
             160 + 54 * math.cos(a), 84 + 54 * math.sin(a)), LARANJA, 3)
    p.t(160, 170, "O que mudou antes?", 12)


@cena("cabo_rede")
def _cabo_rede(p):
    p.r(212, 60, 276, 128, ESCURO, raio=8)
    p.r(224, 72, 264, 96, CINZA, raio=3)
    p.r(232, 108, 244, 116, VERDE, raio=2)
    p.r(250, 108, 262, 116, AMARELO, raio=2)
    p.r(130, 74, 206, 106, AZUL, raio=5)
    p.r(206, 80, 220, 100, CINZA_CL)
    p.l((130, 90, 80, 90, 60, 130), NAVY, 6)
    p.seta(150, 150, 198, 112, LARANJA, 4)
    p.t(236, 150, "Luz acesa?", 11, NAVY)


@cena("colegas")
def _colegas(p):
    for i, x in enumerate((70, 130, 190)):
        pessoa(p, x, 100, 1.3, (AZUL, NAVY, CINZA)[i])
        p.e(x + 20, 62, 12, cor=LARANJA)
        p.t(x + 20, 62, "?", 14, BRANCO)
    p.t(160, 170, "Todos estão sem internet?", 12)


@cena("roteador")
def _roteador(p):
    p.r(70, 98, 250, 140, ESCURO, raio=10)
    for i in range(4):
        p.e(98 + i * 18, 119, 4, cor=VERDE if i < 2 else CINZA)
    p.l((90, 98, 78, 50), ESCURO, 7)
    p.l((230, 98, 242, 50), ESCURO, 7)
    p.r(254, 56, 300, 94, BRANCO, CINZA, 2, raio=6)
    p.t(277, 75, "30 s", 11)
    relogio(p, 276, 150, 14)
    p.l((120, 140, 120, 170, 160, 170), NAVY, 5)


@cena("barras_sinal")
def _barras(p):
    for i in range(5):
        alt = 16 + i * 16
        p.r(80 + i * 34, 150 - alt, 102 + i * 34, 150, AZUL if i < 2 else CINZA_CL, raio=3)
    wifi(p, 250, 54, 1.0, AZUL)
    p.t(160, 176, "Poucas barras = sinal fraco", 11, CINZA)


@cena("perto_roteador")
def _perto(p):
    p.r(150, 30, 164, 170, "#B7C2DB")
    p.r(40, 126, 110, 150, ESCURO, raio=5)
    wifi(p, 75, 70, 1.2, AZUL)
    pessoa(p, 250, 120, 1.4, NAVY)
    p.seta(240, 100, 190, 100)
    p.t(210, 70, "Aproxime-se", 11)


@cena("downloads")
def _downloads(p):
    for i, x in enumerate((56, 130, 204)):
        p.r(x, 50, x + 60, 100, BRANCO, CINZA, 2, raio=6)
        p.l((x + 30, 60, x + 30, 84), AZUL, 5)
        p.pg((x + 20, 82, x + 40, 82, x + 30, 94), AZUL)
    wifi(p, 160, 138, 0.9, CINZA)
    p.t(160, 182, "Downloads dividem a velocidade", 11, CINZA)


@cena("monitor_luz")
def _monitor_luz(p):
    monitor(p, 80, 34, 160, 100, "#10173A", led=VERDE)
    p.anel(228, 126, 14)
    p.seta(270, 160, 236, 138)
    p.t(180, 172, "Tem luzinha?", 12)


@cena("cabo_video")
def _cabo_video(p):
    monitor(p, 190, 36, 100, 66)
    p.pg((76, 78, 140, 78, 148, 92, 140, 106, 76, 106, 68, 92), NAVY)
    for i in range(5):
        p.r(86 + i * 10, 88, 91 + i * 10, 96, CINZA_CL)
    p.l((68, 92, 36, 92, 26, 132), NAVY, 6)
    p.seta(150, 150, 190, 118)
    p.t(100, 52, "HDMI / VGA / DP", 11)


@cena("tecla_mouse")
def _tecla_mouse(p):
    mouse_obj(p, 90, 96, 1.5)
    for i in range(3):
        p.arco(90, 96, 44 + i * 10, 200 + i * 8, 340 - i * 8, ORANGE if False else LARANJA, 3)
    teclas(p, 168, 82, ["Tecla"], 100, 36)


@cena("outro_monitor")
def _outro_monitor(p):
    monitor(p, 30, 40, 100, 64)
    monitor(p, 190, 40, 100, 64, "#8FD6B0")
    p.seta(138, 70, 182, 70, LARANJA, 5)
    p.t(160, 168, "Teste outro cabo ou monitor", 12)


@cena("desligar")
def _desligar(p):
    p.e(160, 90, 38, cor=BRANCO, borda=NAVY, w=5)
    p.arco(160, 90, 18, -60, 240, VERM, 6)
    p.l((160, 70, 160, 90), VERM, 6)
    p.t(160, 160, "Desligue o computador", 12)


@cena("esfriar")
def _esfriar(p):
    p.e(100, 92, 34, cor=BRANCO, borda=NAVY, w=5)
    p.arco(100, 92, 16, -60, 240, VERM, 5)
    p.l((100, 74, 100, 92), VERM, 5)
    relogio(p, 220, 92, 32)
    p.t(220, 142, "10 a 15 min", 12)
    p.t(160, 176, "Espere esfriar", 11, CINZA)


@cena("espaco_gabinete")
def _espaco_gab(p):
    p.r(30, 30, 44, 170, "#B7C2DB")
    gabinete(p, 120, 50, 62, 110)
    p.seta(114, 104, 54, 104, AZUL, 4)
    p.seta(188, 104, 248, 104, AZUL, 4)
    p.t(84, 80, "10 cm", 11)
    p.t(222, 80, "10 cm", 11)


@cena("ouvir_ventilador")
def _ouvir_vent(p):
    p.e(110, 100, 44, cor=BRANCO, borda=NAVY, w=4)
    import math
    for k in range(3):
        a = k * 2 * math.pi / 3
        p.pg((110, 100, 110 + 36 * math.cos(a - .5), 100 + 36 * math.sin(a - .5),
              110 + 36 * math.cos(a + .5), 100 + 36 * math.sin(a + .5)), AZUL)
    p.e(110, 100, 6, cor=NAVY)
    for r in (14, 24):
        p.arco(190, 100, r, -50, 50, AZUL, 4)
    p.t(240, 100, "Som suave", 12, NAVY, "lm")
    certo(p, 280, 62, 11)


@cena("impressora_status")
def _imp_status(p):
    impressora_obj(p, 110, 50)
    p.e(196, 84, 5, cor=VERM)
    p.t(160, 160, "Ligada? Tem papel? Alguma luz?", 12)


@cena("papel_preso")
def _preso(p):
    impressora_obj(p, 60, 56)
    p.pg((124, 34, 150, 30, 168, 80, 136, 84), BRANCO, CINZA)
    p.seta(190, 56, 156, 44, LARANJA, 4)
    xis(p, 250, 96, 16)
    p.t(250, 130, "Papel preso", 12)


@cena("conexao_impressora")
def _conexao_imp(p):
    impressora_obj(p, 20, 74)
    notebook(p, 180, 56, 90, 54)
    p.l((120, 114, 160, 114, 176, 140), NAVY, 5)
    p.t(230, 36, "USB ou Wi-Fi", 11)
    wifi(p, 160, 40, 0.8, AZUL)


@cena("teste_pagina")
def _teste_pagina(p):
    impressora_obj(p, 40, 56)
    p.r(170, 50, 260, 150, BRANCO, CINZA, 3, raio=4)
    p.t(215, 74, "Página", 11)
    p.t(215, 90, "de teste", 11)
    for i in range(3):
        p.l((184, 108 + i * 10, 246, 108 + i * 10), CINZA_CL, 3)
    certo(p, 262, 52, 12)


@cena("caixas_som")
def _caixas(p):
    for x in (30, 224):
        p.r(x, 44, x + 66, 150, ESCURO, raio=9)
        p.e(x + 33, 74, 13, cor=CINZA)
        p.e(x + 33, 116, 22, cor=CINZA)
        p.e(x + 33, 116, 8, cor=ESCURO)
    p.r(120, 100, 200, 132, ESCURO, raio=6)
    p.e(138, 116, 7, cor=VERDE)
    p.t(172, 116, "verde", 11, BRANCO)
    p.l((120, 116, 100, 116, 96, 130), VERDE, 4)
    p.seta(160, 170, 160, 140)


@cena("fone")
def _fone(p):
    p.arco(160, 100, 50, 180, 360, NAVY, 10)
    p.r(100, 96, 124, 140, AZUL, raio=10)
    p.r(196, 96, 220, 140, AZUL, raio=10)
    p.seta(250, 70, 226, 100)
    p.t(160, 172, "Tire e coloque de novo", 12)


@cena("pilhas")
def _pilhas(p):
    mouse_obj(p, 100, 100, 2.0)
    p.r(180, 70, 262, 118, BRANCO, CINZA, 3, raio=6)
    p.r(262, 84, 270, 104, CINZA)
    p.r(190, 80, 216, 108, VERDE, raio=3)
    p.r(222, 80, 248, 108, VERDE, raio=3)
    p.t(220, 142, "Troque as pilhas", 12)
    p.seta(220, 62, 220, 72, LARANJA, 3)


@cena("receptor_usb")
def _receptor(p):
    gabinete(p, 40, 40, 62, 112)
    p.r(102, 80, 112, 92, CINZA)
    p.r(140, 78, 190, 98, ESCURO, raio=3)
    p.r(190, 82, 210, 94, CINZA_CL, CINZA, 2)
    p.seta(150, 130, 190, 100)
    p.t(236, 128, "Receptor USB", 12)


@cena("porta_usb")
def _porta_usb(p):
    p.r(40, 36, 280, 140, ESCURO, raio=10)
    for i in range(4):
        p.r(66 + i * 52, 70, 100 + i * 52, 88, CINZA_CL, CINZA, 2, raio=2)
        p.r(74 + i * 52, 76, 92 + i * 52, 80, CINZA)
    p.anel(144, 79, 24)
    p.seta(230, 170, 150, 106)
    p.t(100, 160, "Outra porta USB", 12)


@cena("luz_mouse")
def _luz_mouse(p):
    mouse_obj(p, 76, 96, 1.5)
    p.e(76, 134, 8, cor=LARANJA)
    for i in range(6):
        p.r(130 + i * 28, 70, 130 + i * 28 + 22, 92, BRANCO, CINZA, 2, raio=4)
    p.e(142, 120, 5, cor=VERDE)
    p.e(170, 120, 5, cor=VERDE)
    p.t(142, 138, "Caps", 9)
    p.t(170, 138, "Num", 9)


@cena("outro_pc")
def _outro_pc(p):
    notebook(p, 20, 50, 80, 48)
    notebook(p, 220, 50, 80, 48)
    mouse_obj(p, 160, 100, 1.0)
    p.seta(132, 80, 108, 80, LARANJA, 3)
    p.seta(188, 80, 212, 80, LARANJA, 3)
    p.t(160, 160, "Teste em outro computador", 12)


@cena("arquivo_danificado")
def _arq_danificado(p):
    p.pg((90, 40, 160, 40, 190, 70, 190, 160, 90, 160), BRANCO, CINZA)
    p.pg((160, 40, 160, 70, 190, 70), CINZA_CL)
    p.l((110, 96, 170, 96), CINZA_CL, 3)
    p.l((110, 116, 150, 116), CINZA_CL, 3)
    p.l((86, 130, 120, 122, 112, 140, 150, 134, 140, 150, 192, 140), VERM, 4)
    p.t(236, 100, "Só este", 12)
    p.t(236, 118, "arquivo?", 12)


@cena("backup")
def _backup(p):
    pasta(p, 30, 80, 74, 54)
    p.seta(112, 106, 170, 106, LARANJA, 5)
    pendrive(p, 184, 96)
    p.e(260, 60, 22, cor=AZUL_CL, borda=AZUL, w=3)
    p.e(276, 66, 18, cor=AZUL_CL, borda=AZUL, w=3)
    p.e(246, 68, 16, cor=AZUL_CL, borda=AZUL, w=3)
    p.r(236, 62, 290, 84, AZUL_CL)
    p.t(160, 166, "Copie o que é importante", 12)


@cena("barulho_hd")
def _barulho_hd(p):
    p.r(60, 56, 190, 150, CINZA_CL, CINZA, 4, raio=10)
    p.e(118, 102, 32, cor=ESCURO)
    p.e(118, 102, 8, cor=CINZA)
    p.l((118, 102, 160, 70), CINZA, 5)
    for r in (14, 26, 38):
        p.arco(204, 100, r, -50, 50, VERM, 4)
    p.t(262, 100, "Clic!", 14, VERM)


@cena("usb_luz")
def _usb_luz(p):
    pendrive(p, 70, 100)
    p.e(80, 100, 3, cor=AMARELO)
    for i in range(4):
        import math
        a = math.radians(-70 + i * 30)
        p.l((80 + 10 * math.cos(a), 100 + 10 * math.sin(a), 80 + 24 * math.cos(a), 100 + 24 * math.sin(a)), AMARELO, 3)
    p.t(230, 90, "A luz", 13)
    p.t(230, 108, "acende?", 13)


@cena("mover_arquivos")
def _mover(p):
    pasta(p, 20, 70, 76, 56)
    p.seta(104, 98, 158, 98)
    pendrive(p, 170, 98)
    p.t(160, 160, "Depois de copiar, apague", 12)


# ======================================================================
# Cenas de tela (Windows) - estilo guia visual
# ======================================================================
@cena("gerenciador", "win")
def _gerenciador(p):
    teclas_atalho(p, 112, 16, ["Ctrl", "Shift", "Esc"])
    win(p, 28, 40, 264, 140, "Gerenciador de Tarefas")
    p.t(40, 62, "Processos", 9, "#1B1F2A", "lm")
    p.l((36, 70, 284, 70), "#D3D8E5", 1)
    for x, tx in ((196, "CPU"), (232, "Memória"), (272, "Disco")):
        p.t(x, 78, tx, 7.5, "#4A5168", "mm", neg=False)
    p.t(40, 78, "Nome", 7.5, "#4A5168", "lm", neg=False)
    p.r(214, 84, 250, 172, "#FFF1C2")
    linhas_ = (("Google Chrome", "#E8453C", "2,1%", "152 MB", "0%"),
               ("Discord", "#5865F2", "1,3%", "99 MB", "0%"),
               ("Explorador", "#F2B53A", "0,5%", "70 MB", "0%"),
               ("Antivírus", "#1E9E5A", "0,8%", "64 MB", "1%"))
    for i, (nome, cor, c, m, dk) in enumerate(linhas_):
        y = 86 + i * 21
        if i == 0:
            p.r(36, y, 288, y + 19, "#CFE0FF", raio=3)
        p.e(46, y + 9.5, 5, cor=cor)
        p.t(56, y + 9.5, nome, 8, "#1B1F2A", "lm", neg=False)
        p.t(196, y + 9.5, c, 8, "#1B1F2A", neg=False)
        p.t(232, y + 9.5, m, 8, "#1B1F2A", neg=False)
        p.t(272, y + 9.5, dk, 8, "#1B1F2A", neg=False)
    cursor(p, 100, 90)


@cena("finalizar_tarefa", "win")
def _finalizar(p):
    win(p, 20, 22, 190, 120, "Gerenciador de Tarefas")
    for i, (nome, cor) in enumerate((("Google Chrome", "#E8453C"), ("Discord", "#5865F2"),
                                      ("Explorador", "#F2B53A"))):
        y = 48 + i * 22
        if i == 1:
            p.r(26, y, 204, y + 19, "#CFE0FF", raio=3)
        p.e(38, y + 9.5, 5, cor=cor)
        p.t(48, y + 9.5, nome, 8, "#1B1F2A", "lm", neg=False)
    menu(p, 116, 74, 110, ["Expandir", "Alternar para", "Finalizar tarefa", "Propriedades"], sel=2)
    p.r(120, 103, 222, 117, "#D93025", raio=3)
    p.t(130, 110, "Finalizar tarefa", 8, BRANCO, "lm", neg=False)
    cursor(p, 196, 108)
    p.legenda("Botão direito > Finalizar tarefa")


@cena("inicializacao", "win")
def _inicializacao(p):
    win(p, 30, 20, 260, 152, "Configurações")
    logo_app(p, 52, 46, 7, "#5A6785")
    p.t(66, 46, "Aplicativos de inicialização", 10, "#1B1F2A", "lm")
    p.t(42, 66, "Desative o que não precisa abrir junto com o Windows.", 7.5, "#4A5168", "lm", neg=False)
    for i, (nome, cor, ligado) in enumerate((("Discord", "#5865F2", False), ("Spotify", "#1DB954", False),
                                              ("Microsoft Teams", "#6264A7", True))):
        y = 78 + i * 28
        p.r(40, y, 280, y + 24, "#EEF1F8", raio=5)
        logo_app(p, 54, y + 12, 7, cor)
        p.t(68, y + 12, nome, 8.5, "#1B1F2A", "lm", neg=False)
        p.t(222, y + 12, "Ativado" if ligado else "Desativado", 7.5, "#4A5168", "rm", neg=False)
        toggle(p, 228, y + 6, ligado)
    cursor(p, 238, 124)
    p.legenda("Desligue o que não usa", 186)


@cena("disco", "win")
def _disco(p):
    win(p, 28, 20, 264, 150, "Este Computador")
    p.t(40, 46, "Unidades e dispositivos", 8.5, "#1B1F2A", "lm")
    unidades = (("Disco Local (C:)", 0.93, VERM, "12 GB livres de 237 GB"),
                ("Dados (D:)", 0.35, WIN_AZUL, "310 GB livres de 465 GB"))
    for i, (nome, pct, cor, info) in enumerate(unidades):
        y = 60 + i * 50
        p.r(38, y, 282, y + 44, "#EEF1F8", raio=5)
        p.r(46, y + 8, 66, y + 28, "#8793AD", raio=3)
        p.r(49, y + 22, 63, y + 25, "#5A6785")
        p.t(74, y + 12, nome, 8.5, "#1B1F2A", "lm", neg=False)
        progresso(p, 74, y + 20, 196, 8, pct, cor)
        p.t(74, y + 36, info, 7.5, VERM if i == 0 else "#4A5168", "lm", neg=False)
    p.legenda("Barra vermelha = disco quase cheio", 186)


@cena("este_computador", "win")
def _este_pc(p):
    win(p, 28, 20, 264, 150, "Este Computador")
    p.t(40, 46, "Unidades e dispositivos", 8.5, "#1B1F2A", "lm")
    p.r(38, 56, 282, 96, "#EEF1F8", raio=5)
    p.r(46, 66, 66, 86, "#8793AD", raio=3)
    p.t(74, 70, "Disco Local (C:)", 8.5, "#1B1F2A", "lm", neg=False)
    progresso(p, 74, 78, 196, 7, 0.5, WIN_AZUL)
    p.r(38, 104, 282, 146, "#CFE0FF", WIN_AZUL, 1.4, raio=5)
    pendrive(p, 44, 125, "#7B8499")
    p.t(112, 118, "Disco Removível (E:)", 8.5, "#1B1F2A", "lm", neg=False)
    progresso(p, 112, 126, 160, 7, 0.2, WIN_AZUL)
    p.t(112, 139, "27 GB livres de 29 GB", 7.5, "#4A5168", "lm", neg=False)
    cursor(p, 236, 126)
    p.legenda("A unidade aparece aqui?", 186)


@cena("lixeira", "win")
def _lixeira(p):
    lixeira(p, 38, 40, 1.9)
    p.t(70, 150, "Lixeira", 9, BRANCO, neg=False)
    menu(p, 150, 52, 124, ["Abrir", "Esvaziar Lixeira", "Fixar em Iniciar", "Propriedades"], sel=1)
    cursor(p, 212, 86)
    p.legenda("Botão direito > Esvaziar Lixeira", 184)


@cena("downloads_pasta", "win")
def _downloads(p):
    win(p, 26, 18, 268, 154, "Downloads")
    p.r(32, 32, 288, 50, "#E9EDF7", raio=4)
    p.t(42, 41, "▸ Downloads", 8, "#1B1F2A", "lm", neg=False)
    p.r(236, 34, 284, 48, "#FDE8E6", raio=3)
    p.t(244, 41, "Excluir", 8, VERM, "lm")
    arquivos = (("instalador_antigo.exe", "128 MB"), ("filme_baixado.mp4", "1,4 GB"),
                ("relatorio_2019.pdf", "3 MB"), ("foto_festa.zip", "220 MB"))
    for i, (nome, tam) in enumerate(arquivos):
        y = 58 + i * 24
        p.r(32, y, 288, y + 21, "#CFE0FF" if i < 2 else "#EEF1F8", raio=3)
        p.r(40, y + 5, 50, y + 16, WIN_AZUL if i < 2 else BRANCO, "#7B8499", 1, raio=2)
        if i < 2:
            p.l((42, y + 10, 44.5, y + 13, 48.5, y + 7), BRANCO, 1.3)
        p.t(58, y + 10.5, nome, 8, "#1B1F2A", "lm", neg=False)
        p.t(280, y + 10.5, tam, 7.5, "#4A5168", "rm", neg=False)
    cursor(p, 254, 46)
    p.legenda("Apague o que não usa mais", 186)


@cena("limpeza_disco", "win")
def _limpeza(p):
    win(p, 40, 16, 240, 160, "Limpeza de Disco (C:)")
    p.t(50, 40, "Arquivos a serem excluídos:", 8, "#1B1F2A", "lm", neg=False)
    itens = (("Arquivos temporários", "1,2 GB", True), ("Lixeira", "540 MB", True),
             ("Miniaturas", "86 MB", True), ("Relatórios de erro", "12 MB", False))
    for i, (nome, tam, marcado) in enumerate(itens):
        y = 52 + i * 20
        p.r(50, y + 3, 61, y + 14, WIN_AZUL if marcado else BRANCO, "#7B8499", 1, raio=2)
        if marcado:
            p.l((52, y + 8.5, 54.5, y + 11.5, 59, y + 5.5), BRANCO, 1.4)
        p.t(68, y + 8.5, nome, 8, "#1B1F2A", "lm", neg=False)
        p.t(262, y + 8.5, tam, 8, "#4A5168", "rm", neg=False)
    p.t(50, 138, "Espaço total a liberar: 1,8 GB", 8, "#1B1F2A", "lm")
    botao(p, 150, 150, 54, 18, "OK", "primario")
    botao(p, 210, 150, 62, 18, "Cancelar")
    cursor(p, 182, 158)


@cena("armazenamento", "win")
def _armaz(p):
    win(p, 28, 18, 264, 154, "Configurações")
    p.t(40, 44, "Sistema > Armazenamento", 9.5, "#1B1F2A", "lm")
    p.t(40, 60, "Disco C: - 211 GB usados de 237 GB", 8, "#4A5168", "lm", neg=False)
    x = 40
    for pct, cor in ((0.40, "#2B7CF0"), (0.25, "#F2B53A"), (0.20, "#1E9E5A"), (0.07, "#8793AD")):
        p.r(x, 68, x + 240 * pct, 82, cor)
        x += 240 * pct
    p.r(x, 68, 280, 82, "#D5DAE6")
    for i, (nome, tam, cor) in enumerate((("Aplicativos e recursos", "98 GB", "#2B7CF0"),
                                           ("Fotos e vídeos", "62 GB", "#F2B53A"),
                                           ("Documentos", "46 GB", "#1E9E5A"),
                                           ("Arquivos temporários", "5 GB", "#8793AD"))):
        y = 92 + i * 17
        p.e(46, y + 6, 4, cor=cor)
        p.t(56, y + 6, nome, 8, "#1B1F2A", "lm", neg=False)
        p.t(278, y + 6, tam, 8, "#4A5168", "rm", neg=False)
    cursor(p, 214, 118)
    p.legenda("Veja o que ocupa mais espaço", 186)


@cena("wu_verificar", "win")
def _wu_verificar(p):
    win(p, 30, 18, 260, 154, "Configurações")
    p.arco(66, 66, 15, 30, 300, WIN_AZUL, 4)
    p.pg((77, 50, 87, 58, 74, 62), WIN_AZUL)
    p.arco(66, 66, 15, 210, 480, WIN_AZUL, 0)
    p.t(94, 58, "Windows Update", 12, "#1B1F2A", "lm")
    p.t(94, 74, "Última verificação: hoje, 19:45", 8, "#4A5168", "lm", neg=False)
    p.r(40, 92, 280, 130, "#EEF1F8", raio=6)
    p.t(52, 106, "Você está atualizado", 9, "#1B1F2A", "lm")
    p.t(52, 120, "Nenhuma atualização pendente", 7.5, "#4A5168", "lm", neg=False)
    botao(p, 188, 138, 92, 20, "Verificar atualizações", "primario", 8)
    cursor(p, 244, 150)


@cena("update_trabalhando", "win")
def _update_trab(p):
    p.r(7, 7, 313, 193, "#0A4FB8")
    import math
    for i in range(8):
        a = i * math.pi / 4
        p.e(160 + 22 * math.cos(a), 70 + 22 * math.sin(a), 3.2 - (i % 4) * 0.4, cor=BRANCO)
    p.t(160, 118, "Trabalhando nas atualizações", 12, BRANCO, neg=False)
    p.t(160, 136, "35% concluído", 10, BRANCO, neg=False)
    p.t(160, 156, "Não desligue o computador.", 9, "#CFE0FF", neg=False)
    p.legenda("Pode demorar até 1 hora - espere", 184)


@cena("reiniciar", "win")
def _reiniciar(p):
    barra_tarefas(p)
    p.r(100, 48, 220, 106, JANELA_ESC, "#434A5E", 1, raio=8)
    p.t(160, 58, "Energia", 8, "#9AA3B8", neg=False)
    for i, nome in enumerate(("Suspender", "Desligar", "Reiniciar")):
        y = 66 + i * 12
        if i == 2:
            p.r(106, y, 214, y + 11, "#3D63B8", raio=3)
        p.t(114, y + 5.5, nome, 8.5, BRANCO, "lm", neg=False)
    cursor(p, 188, 96)
    p.legenda("Iniciar > Energia > Reiniciar", 150)


@cena("fechar_programas", "win")
def _fechar(p):
    win(p, 24, 24, 150, 100, "Planilha - Excel")
    p.r(30, 44, 168, 118, BRANCO, raio=2)
    for i in range(4):
        p.l((30, 56 + i * 15, 168, 56 + i * 15), "#D3D8E5", 1)
    win(p, 110, 56, 160, 106, "Navegador - 14 abas")
    for i in range(4):
        p.r(116 + i * 38, 70, 150 + i * 38, 80, "#D5DAE6", raio=3)
    p.r(116, 86, 264, 154, BRANCO, raio=2)
    p.r(236, 58, 262, 76, VERM, raio=3)
    p.l((244, 62, 254, 72), BRANCO, 1.6)
    p.l((244, 72, 254, 62), BRANCO, 1.6)
    cursor(p, 252, 68)
    p.legenda("Feche o que você não usa", 184)


@cena("tela_azul", "win")
def _tela_azul(p):
    p.r(7, 7, 313, 193, "#0A5BD7")
    p.t(50, 48, ":(", 34, BRANCO, "lm", neg=False)
    p.t(42, 82, "Seu PC encontrou um problema e", 9, BRANCO, "lm", neg=False)
    p.t(42, 95, "precisa ser reiniciado.", 9, BRANCO, "lm", neg=False)
    p.r(42, 112, 74, 144, BRANCO)
    for i in range(5):
        for j in range(5):
            if (i * 3 + j * 5) % 4 < 2:
                p.r(44 + i * 5.6, 114 + j * 5.6, 49 + i * 5.6, 119 + j * 5.6, "#0A5BD7")
    p.t(82, 120, "Se ligar para o suporte, informe:", 7.5, BRANCO, "lm", neg=False)
    p.r(82, 128, 250, 142, "#073F99", raio=3)
    p.t(88, 135, "CRITICAL_PROCESS_DIED", 8.5, "#FFE08A", "lm")
    p.legenda("Tire foto ou anote o código", 176)


@cena("salvar", "win")
def _salvar(p):
    win(p, 30, 18, 260, 156, "Documento1 - Word")
    p.r(30, 32, 290, 56, "#2B579A")
    for i, n in enumerate(("Arquivo", "Página Inicial", "Inserir", "Layout")):
        p.t(40 + i * 56, 44, n, 7.5, BRANCO, "lm", neg=False)
    p.r(60, 62, 260, 170, BRANCO, "#C9D0E0", 1)
    for i in range(6):
        p.r(72, 76 + i * 14, 248 - (i % 3) * 24, 80 + i * 14, "#D5DAE6", raio=2)
    teclas_atalho(p, 120, 148, ["Ctrl", "S"])
    p.t(236, 157, "Salvo", 8, VERDE, "lm")
    p.legenda("Salve seu trabalho", 186)


@cena("icone_rede_ruim", "win")
def _rede_ruim(p):
    barra_tarefas(p, destaque=(247, 183), wifi_ok=False)
    p.r(176, 80, 304, 166, "#F3F6FC", "#C9D0E0", 1, raio=8)
    p.t(240, 92, "Rede", 8.5, "#1B1F2A")
    p.r(184, 102, 242, 134, "#E1E5F0", raio=5)
    p.t(213, 113, "Wi-Fi", 8, "#4A5168")
    p.t(213, 125, "Sem conexão", 7, VERM, neg=False)
    p.r(248, 102, 296, 134, "#E1E5F0", raio=5)
    p.t(272, 118, "Avião", 8, "#4A5168", neg=False)
    p.r(184, 140, 296, 158, "#FDE8E6", raio=4)
    p.t(240, 149, "Sem Internet", 8.5, VERM)
    p.t(92, 60, "Globo ou X = sem conexão", 9, BRANCO, "mm", neg=False)
    cursor(p, 252, 172)


@cena("testar_sites", "win")
def _sites(p):
    win(p, 20, 22, 136, 130, "google.com")
    p.r(26, 36, 150, 48, "#E9EDF7", raio=6)
    p.t(34, 42, "google.com", 7, "#1B1F2A", "lm", neg=False)
    p.t(88, 78, "Google", 14, "#4285F4")
    p.r(40, 96, 136, 110, BRANCO, "#9AA3B8", 1, raio=7)
    certo(p, 88, 132, 11)
    win(p, 164, 22, 136, 130, "outro-site.com")
    p.r(170, 36, 294, 48, "#E9EDF7", raio=6)
    p.t(178, 42, "outro-site.com", 7, "#1B1F2A", "lm", neg=False)
    p.t(232, 80, ":(", 18, "#5A6785", neg=False)
    p.t(232, 100, "Não é possível acessar", 7.5, "#1B1F2A", neg=False)
    xis(p, 232, 132, 11)
    p.legenda("Teste dois sites diferentes", 176)


@cena("wifi_reiniciar", "win")
def _wifi_re(p):
    for x0, ligado in ((16, False), (176, True)):
        p.r(x0, 30, x0 + 128, 128, "#F3F6FC", "#C9D0E0", 1, raio=8)
        p.t(x0 + 64, 42, "Wi-Fi", 9, "#1B1F2A")
        toggle(p, x0 + 88, 36, ligado)
        wifi(p, x0 + 34, 54, 0.75, WIN_AZUL if ligado else "#9AA3B8")
        p.t(x0 + 70, 80, "Rede da empresa" if ligado else "Desligado", 8, "#1B1F2A" if ligado else "#4A5168", "mm", neg=False)
        if ligado:
            p.t(x0 + 64, 94, "Conectado, seguro", 7, VERDE, neg=False)
            botao(p, x0 + 34, 104, 60, 16, "Desconectar", "neutro", 7)
        else:
            p.t(x0 + 64, 94, "Espere 10 segundos", 7, "#4A5168", neg=False)
    p.seta(146, 78, 170, 78, LARANJA, 5)
    cursor(p, 192, 38)
    relogio(p, 160, 150, 13)
    p.legenda("Desligue, espere e ligue de novo", 184)


@cena("esquecer_rede", "win")
def _esquecer(p):
    win(p, 28, 18, 264, 154, "Configurações")
    p.t(40, 44, "Gerenciar redes conhecidas", 9.5, "#1B1F2A", "lm")
    for i, (nome, esq) in enumerate((("Visitantes", False), ("Rede da empresa", True), ("Casa-5G", False))):
        y = 56 + i * 34
        p.r(38, y, 282, y + 30, "#EEF1F8", raio=5)
        wifi(p, 54, y + 6, 0.5, WIN_AZUL)
        p.t(72, y + 15, nome, 8.5, "#1B1F2A", "lm", neg=False)
        botao(p, 224, y + 7, 52, 16, "Esquecer", "perigo" if esq else "neutro", 7.5)
    cursor(p, 262, 108)
    p.legenda("Esqueça a rede e conecte de novo", 186)


@cena("rede_5g", "win")
def _5g(p):
    p.r(40, 22, 280, 160, "#F3F6FC", "#C9D0E0", 1, raio=8)
    p.t(160, 36, "Redes Wi-Fi disponíveis", 9, "#1B1F2A")
    for i, (nome, barras, sel) in enumerate((("MinhaRede", 2, False), ("MinhaRede-5G", 4, True),
                                              ("Vizinho", 1, False))):
        y = 48 + i * 34
        p.r(48, y, 272, y + 30, "#CFE0FF" if sel else "#EEF1F8", WIN_AZUL if sel else None, 1.4, raio=5)
        for b in range(4):
            p.r(58 + b * 5, y + 22 - b * 3.5 - 4, 61 + b * 5, y + 22, WIN_AZUL if b < barras else "#B9C1D6")
        p.t(88, y + 15, nome, 8.5, "#1B1F2A", "lm", neg=False)
        if sel:
            botao(p, 214, y + 7, 52, 16, "Conectar", "primario", 7.5)
    cursor(p, 244, 120)
    p.legenda("A rede 5G é mais rápida", 178)


@cena("sem_sinal", "escuro")
def _sem_sinal(p):
    monitor(p, 50, 24, 220, 128, "#0B0F20")
    p.r(98, 58, 222, 108, "#1D2542", "#5A6785", 1, raio=4)
    p.t(160, 76, "Sem sinal", 13, BRANCO, neg=False)
    p.t(160, 94, "Verifique o cabo de vídeo", 8, "#9AA3B8", neg=False)
    p.e(262, 138, 2.5, cor=LARANJA)
    p.legenda("O monitor não recebe imagem", 184)


@cena("input_fonte", "escuro")
def _input(p):
    monitor(p, 40, 22, 170, 112, "#0B0F20")
    p.r(54, 36, 196, 118, "#EEF1F8", raio=4)
    p.t(125, 46, "Entrada", 8.5, "#1B1F2A")
    for i, nome in enumerate(("HDMI 1", "HDMI 2", "VGA")):
        sel = i == 1
        p.r(60, 54 + i * 19, 190, 70 + i * 19, WIN_AZUL if sel else "#DDE3F0", raio=3)
        p.t(68, 62 + i * 19, nome, 8.5, BRANCO if sel else "#1B1F2A", "lm", neg=False)
        if sel:
            p.t(182, 62 + i * 19, "ok", 8, BRANCO, "rm")
    p.r(228, 60, 288, 82, "#1D2542", "#6F7BA6", 1, raio=5)
    p.t(258, 71, "INPUT", 9, BRANCO)
    p.seta(258, 124, 258, 90, LARANJA, 4)
    p.t(258, 138, "Botão do monitor", 8, "#CFD6F5", neg=False)
    p.legenda("Escolha a entrada do cabo", 184)


@cena("config_impressoras", "win")
def _config_imp(p):
    win(p, 26, 16, 268, 158, "Configurações")
    p.t(38, 40, "Bluetooth e dispositivos > Impressoras", 8.5, "#1B1F2A", "lm")
    p.r(36, 50, 284, 92, "#CFE0FF", WIN_AZUL, 1.4, raio=5)
    impressora_obj(p, 42, 52, 0.38)
    p.t(88, 64, "Impressora do escritório", 8.5, "#1B1F2A", "lm", neg=False)
    p.r(88, 74, 128, 86, "#D5F0E0", raio=6)
    p.t(108, 80, "Pronta", 7.5, VERDE)
    p.r(36, 98, 284, 128, "#EEF1F8", raio=5)
    p.t(88, 113, "Impressora PDF  -  Offline", 8, "#4A5168", "lm", neg=False)
    botao(p, 150, 138, 130, 20, "Abrir fila de impressão", "primario", 8)
    cursor(p, 236, 150)


@cena("fila_cancelar", "win")
def _fila(p):
    win(p, 24, 16, 272, 158, "Impressora do escritório")
    p.r(24, 30, 296, 44, "#EEF1F8")
    p.t(34, 37, "Impressora", 8, "#1B1F2A", "lm", neg=False)
    p.t(86, 37, "Documento", 8, "#1B1F2A", "lm", neg=False)
    menu(p, 30, 44, 138, ["Conectar...", "Pausar impressão", "Cancelar todos os documentos"], sel=2, h=14)
    for i, (nome, st) in enumerate((("documento_1.pdf", "Erro"), ("planilha.xlsx", "Parado"),
                                     ("contrato.docx", "Parado"))):
        y = 96 + i * 20
        p.t(34, y + 8, nome, 8, "#1B1F2A", "lm", neg=False)
        p.t(180, y + 8, st, 8, VERM, "lm", neg=False)
        p.t(250, y + 8, "1 pág.", 7.5, "#4A5168", "lm", neg=False)
    cursor(p, 100, 82)
    p.legenda("Cancele os documentos parados", 186)


@cena("som_mudo", "win")
def _som_mudo(p):
    barra_tarefas(p, destaque=(266, 183), mudo=True)
    p.r(170, 90, 304, 164, "#F3F6FC", "#C9D0E0", 1, raio=8)
    alto_falante(p, 188, 116, 0.55, VERM, ondas=False)
    xis(p, 200, 106, 6)
    p.r(210, 112, 292, 119, "#D5DAE6", raio=3.5)
    p.r(210, 112, 236, 119, WIN_AZUL, raio=3.5)
    p.e(236, 115.5, 6, cor=BRANCO, borda=WIN_AZUL, w=2)
    p.t(237, 136, "Alto-falantes", 8, "#1B1F2A", neg=False)
    p.t(237, 150, "Volume no mudo", 7.5, VERM, neg=False)
    cursor(p, 250, 124)
    p.t(86, 70, "Aumente o volume", 9.5, BRANCO, neg=False)
    p.seta(122, 80, 168, 108, LARANJA, 4)


@cena("volume_programa", "win")
def _vol_prog(p):
    win(p, 22, 16, 276, 160, "Vídeo - Navegador")
    p.r(28, 30, 292, 140, "#10141F")
    p.pg((140, 62, 140, 100, 172, 81), "#E8ECF8")
    p.r(28, 142, 292, 172, "#1D2236")
    p.pg((40, 150, 40, 164, 52, 157), BRANCO)
    alto_falante(p, 74, 157, 0.38, BRANCO, ondas=False)
    p.r(90, 155, 190, 159, "#5A6785", raio=2)
    p.r(90, 155, 150, 159, "#FFFFFF", raio=2)
    p.e(150, 157, 5, cor=BRANCO)
    p.r(210, 148, 280, 166, "#2F3752", raio=4)
    p.t(245, 157, "Volume do programa", 7, "#CFD6F5", neg=False)
    cursor(p, 160, 163)


@cena("saida_som", "win")
def _saida_som(p):
    barra_tarefas(p, destaque=(266, 183))
    p.r(110, 22, 304, 166, "#F3F6FC", "#C9D0E0", 1, raio=8)
    p.t(207, 36, "Escolha onde ouvir o som", 9, "#1B1F2A")
    for i, (nome, sel) in enumerate((("Alto-falantes (Realtek)", True), ("Fones de ouvido", False),
                                      ("Monitor (HDMI)", False))):
        y = 48 + i * 36
        p.r(118, y, 296, y + 32, "#CFE0FF" if sel else "#EEF1F8", WIN_AZUL if sel else None, 1.4, raio=5)
        p.e(132, y + 16, 5, cor=BRANCO, borda=WIN_AZUL if sel else "#7B8499", w=1.6)
        if sel:
            p.e(132, y + 16, 2.6, cor=WIN_AZUL)
        p.t(146, y + 16, nome, 8.5, "#1B1F2A", "lm", neg=False)
    cursor(p, 250, 108)


@cena("teste_som", "win")
def _teste_som(p):
    win(p, 26, 18, 190, 120, "Vídeo - YouTube")
    p.r(32, 32, 210, 100, "#10141F")
    p.pg((112, 52, 112, 80, 136, 66), "#E8ECF8")
    p.r(32, 102, 210, 132, BRANCO)
    p.t(38, 112, "Teste o som aqui", 8, "#1B1F2A", "lm")
    alto_falante(p, 252, 80, 1.3, BRANCO)
    p.t(250, 130, "Outro programa", 8.5, BRANCO, neg=False)
    p.t(250, 144, "ou site", 8.5, BRANCO, neg=False)


@cena("janela_estranha", "win")
def _janela_estranha(p):
    win(p, 28, 18, 250, 150, "Seu computador está infectado!")
    p.r(28, 32, 278, 48, VERM)
    p.t(153, 40, "ALERTA DE VÍRUS!", 10, BRANCO)
    aviso(p, 62, 90, 0.9)
    p.t(100, 74, "Seu PC corre perigo!", 8.5, "#1B1F2A", "lm")
    p.t(100, 88, "Clique agora para limpar.", 8.5, "#1B1F2A", "lm", neg=False)
    botao(p, 100, 104, 70, 18, "Permitir", "primario")
    botao(p, 176, 104, 66, 18, "Instalar", "primario")
    xis(p, 290, 24, 11)
    p.legenda("NÃO clique! Feche pelo navegador", 184)


@cena("antivirus", "win")
def _antivirus(p):
    win(p, 28, 18, 264, 154, "Segurança do Windows")
    escudo(p, 66, 84, 0.9, WIN_AZUL)
    p.l((54, 82, 63, 91, 79, 70), BRANCO, 4)
    p.t(104, 52, "Verificação completa", 11, "#1B1F2A", "lm")
    p.t(104, 68, "Verificando arquivos...", 8, "#4A5168", "lm", neg=False)
    progresso(p, 104, 80, 170, 9, 0.38, VERDE)
    p.t(104, 100, "38% - pode levar de 30 min a horas", 7.5, "#4A5168", "lm", neg=False)
    botao(p, 104, 114, 72, 18, "Pausar", "neutro")
    botao(p, 182, 114, 72, 18, "Cancelar", "neutro")
    p.legenda("Faça uma verificação completa", 184)


@cena("remover_ameaca", "win")
def _ameaca(p):
    win(p, 28, 18, 264, 154, "Segurança do Windows")
    p.t(40, 44, "Ameaças encontradas (2)", 10, VERM, "lm")
    for i, (nome, nivel) in enumerate((("Trojan:Win32/Falso", "Alto"), ("Adware.Janelas", "Médio"))):
        y = 56 + i * 32
        p.r(38, y, 282, y + 28, "#FDECEA", raio=5)
        p.e(52, y + 14, 6, cor=VERM)
        p.t(52, y + 14, "!", 9, BRANCO)
        p.t(66, y + 10, nome, 8.5, "#1B1F2A", "lm")
        p.t(66, y + 21, f"Gravidade: {nivel}", 7.5, "#4A5168", "lm", neg=False)
    botao(p, 150, 128, 130, 20, "Remover e iniciar ações", "primario", 8)
    cursor(p, 236, 140)


@cena("desinstalar", "win")
def _desinstalar(p):
    win(p, 26, 16, 268, 158, "Configurações")
    p.t(38, 40, "Aplicativos instalados", 9.5, "#1B1F2A", "lm")
    for i, (nome, cor, marcado) in enumerate((("Microsoft Office", "#D83B01", False),
                                               ("BuscaRapida Pro", "#8A8A8A", True),
                                               ("Google Chrome", "#4285F4", False))):
        y = 50 + i * 28
        p.r(36, y, 284, y + 25, "#FDECEA" if marcado else "#EEF1F8", VERM if marcado else None, 1.2, raio=5)
        logo_app(p, 50, y + 12.5, 7, cor)
        p.t(64, y + 12.5, nome, 8.5, "#1B1F2A", "lm", neg=False)
        if marcado:
            botao(p, 222, y + 4, 56, 17, "Desinstalar", "perigo", 7.5)
    p.t(160, 142, "Programa que você não reconhece?", 8, "#4A5168", neg=False)
    cursor(p, 250, 94)


@cena("extensoes", "win")
def _extensoes(p):
    win(p, 26, 16, 268, 158, "Extensões - Navegador")
    p.t(38, 40, "Extensões instaladas", 9.5, "#1B1F2A", "lm")
    for i, (nome, cor, desc) in enumerate((("Bloqueador", "#1E9E5A", "Ativado"),
                                            ("OfertasFácil", VERM, "Desconhecida"),
                                            ("Tradutor", WIN_AZUL, "Ativado"))):
        y = 50 + i * 30
        p.r(36, y, 284, y + 26, "#FDECEA" if i == 1 else "#EEF1F8", VERM if i == 1 else None, 1.2, raio=5)
        p.r(44, y + 6, 58, y + 20, cor, raio=3)
        p.t(66, y + 8, nome, 8.5, "#1B1F2A", "lm")
        p.t(66, y + 19, desc, 7, VERM if i == 1 else "#4A5168", "lm", neg=False)
        if i == 1:
            botao(p, 226, y + 5, 52, 16, "Remover", "perigo", 7.5)
    cursor(p, 254, 100)
    p.legenda("Remova as extensões desconhecidas", 186)


@cena("capslock", "win")
def _caps(p):
    p.r(70, 24, 250, 130, "#F7F8FC", raio=10)
    p.e(160, 54, 14, cor="#9AA3B8")
    p.e(160, 50, 5, cor=BRANCO)
    p.r(148, 56, 172, 68, BRANCO, raio=6)
    p.t(160, 82, "Maria", 9, "#1B1F2A")
    campo_texto(p, 100, 92, 120, 18, "• • • • • •", foco=True)
    p.r(100, 112, 220, 124, "#FFF4D6", "#E0B13A", 1, raio=4)
    p.t(160, 118, "Caps Lock está ativado", 7.5, "#7A5A00", neg=False)
    p.r(100, 142, 156, 164, BRANCO, "#8793AD", 1.4, raio=5)
    p.t(128, 153, "Caps Lock", 8, "#1B1F2A")
    p.e(146, 147, 2.5, cor=LARANJA)
    p.r(172, 142, 228, 164, "#1B1F2A", raio=5)
    p.t(200, 153, "POR  PTB", 8, BRANCO)
    p.legenda("Veja o Caps Lock e o idioma", 184)


@cena("olho_senha", "win")
def _olho(p):
    p.r(60, 28, 260, 150, "#F7F8FC", raio=10)
    p.t(160, 46, "Digite sua senha", 10, "#1B1F2A")
    campo_texto(p, 82, 62, 156, 22, "• • • • • • • •", foco=True)
    p.e(222, 73, 9, cor=None, borda=WIN_AZUL, w=1.6)
    p.e(222, 73, 3, cor=WIN_AZUL)
    campo_texto(p, 82, 94, 156, 22, "MinhaSenha2026", "#1B1F2A")
    botao(p, 124, 124, 72, 18, "Entrar", "primario")
    cursor(p, 224, 76)
    p.legenda("O olho mostra o que você digitou", 182)


@cena("tentativas", "win")
def _tentativas(p):
    p.r(60, 24, 260, 156, "#F7F8FC", raio=10)
    p.t(160, 42, "Entrar", 10, "#1B1F2A")
    campo_texto(p, 82, 54, 156, 20, "• • • • • •")
    p.r(82, 80, 238, 100, "#FDECEA", VERM, 1, raio=4)
    p.t(160, 90, "Senha incorreta. Tentativa 3 de 5", 7.5, VERM, neg=False)
    cadeado(p, 160, 128, 0.55, "#5A6785")
    p.legenda("Evite errar muitas vezes seguidas", 182)


@cena("esqueci_link", "win")
def _esqueci(p):
    p.r(60, 20, 260, 158, "#F7F8FC", raio=10)
    p.t(160, 38, "Entrar no Windows", 10, "#1B1F2A")
    campo_texto(p, 82, 50, 156, 20, "Maria")
    campo_texto(p, 82, 76, 156, 20, "Senha")
    botao(p, 124, 104, 72, 18, "Entrar", "primario")
    p.t(160, 136, "Esqueci minha senha", 8.5, WIN_AZUL, neg=False)
    p.l((118, 141, 202, 141), WIN_AZUL, 1)
    cursor(p, 208, 138)


@cena("senha_sistema", "win")
def _senha_sist(p):
    win(p, 28, 16, 264, 160, "Sistema da empresa")
    p.r(34, 30, 286, 42, "#E9EDF7", raio=6)
    p.t(42, 36, "sistema.empresa.com.br", 7, "#1B1F2A", "lm", neg=False)
    p.t(160, 60, "Acesso ao sistema", 10, "#1B1F2A")
    campo_texto(p, 92, 72, 136, 18, "usuário")
    campo_texto(p, 92, 96, 136, 18, "senha")
    botao(p, 122, 122, 76, 18, "Entrar", "primario")
    p.t(160, 154, "Esqueci minha senha", 8.5, WIN_AZUL, neg=False)
    p.l((120, 159, 200, 159), WIN_AZUL, 1)
    cursor(p, 194, 156)


@cena("mensagem_erro", "win")
def _msg_erro(p):
    win(p, 40, 28, 240, 116, "Programa parou de funcionar")
    p.e(66, 76, 14, cor=VERM)
    p.l((60, 70, 72, 82), BRANCO, 3)
    p.l((60, 82, 72, 70), BRANCO, 3)
    p.t(90, 62, "O programa parou de funcionar", 9, "#1B1F2A", "lm")
    p.t(90, 78, "Erro 0xC0000005: falha ao", 8, "#4A5168", "lm", neg=False)
    p.t(90, 90, "acessar a memória.", 8, "#4A5168", "lm", neg=False)
    botao(p, 196, 118, 70, 18, "Fechar", "primario")
    p.legenda("Tire foto ou anote a mensagem", 172)


@cena("admin", "win")
def _admin(p):
    p.r(40, 28, 78, 66, "#D83B01", raio=8)
    p.t(59, 47, "W", 18, BRANCO)
    p.t(59, 78, "Programa", 8, BRANCO, neg=False)
    menu(p, 100, 28, 150, ["Abrir", "Executar como administrador", "Fixar na barra", "Propriedades"], sel=1)
    cursor(p, 200, 52)
    p.legenda("Botão direito > Executar como administrador", 150)


@cena("atualizar_programa", "win")
def _atu_prog(p):
    win(p, 26, 16, 268, 158, "Programa")
    p.r(26, 30, 294, 44, "#EEF1F8")
    for i, n in enumerate(("Arquivo", "Editar", "Exibir", "Ajuda")):
        p.t(36 + i * 44, 37, n, 8, "#1B1F2A", "lm", neg=(n == "Ajuda"), )
    menu(p, 176, 44, 112, ["Central de ajuda", "Verificar atualizações", "Sobre"], sel=1, escuro=False)
    p.r(32, 56, 190, 168, BRANCO, raio=2)
    cursor(p, 230, 62)
    p.legenda("Ajuda > Verificar atualizações", 186)


@cena("reabrir", "win")
def _reabrir(p):
    win(p, 28, 16, 264, 158, "Documento1 - Word")
    p.r(28, 30, 130, 174, "#F0F3FA")
    p.t(36, 42, "Recuperação de", 8, "#1B1F2A", "lm")
    p.t(36, 53, "Documentos", 8, "#1B1F2A", "lm")
    p.r(34, 62, 124, 100, BRANCO, WIN_AZUL, 1.2, raio=4)
    p.t(40, 74, "Relatorio.docx", 8, "#1B1F2A", "lm")
    p.t(40, 88, "Salvo às 14:20", 7, "#4A5168", "lm", neg=False)
    botao(p, 34, 110, 90, 18, "Abrir arquivo", "primario", 8)
    p.r(142, 40, 284, 168, BRANCO, "#C9D0E0", 1)
    for i in range(5):
        p.r(152, 52 + i * 16, 270 - (i % 2) * 30, 57 + i * 16, "#D5DAE6", raio=2)
    cursor(p, 84, 120)
    p.legenda("Aceite recuperar o arquivo", 186)


@cena("nao_formatar", "win")
def _nao_formatar(p):
    win(p, 36, 26, 248, 128, "Formatar disco")
    p.e(62, 72, 12, cor="#F2B53A")
    p.t(62, 72, "!", 14, BRANCO)
    p.t(84, 60, "Você precisa formatar o disco", 8.5, "#1B1F2A", "lm")
    p.t(84, 72, "na unidade E: antes de usá-lo.", 8.5, "#1B1F2A", "lm", neg=False)
    p.t(84, 84, "Todos os dados serão apagados.", 7.5, VERM, "lm", neg=False)
    botao(p, 84, 104, 78, 18, "Formatar disco", "neutro", 7.5)
    xis(p, 160, 104, 7)
    botao(p, 176, 104, 70, 18, "Cancelar", "primario")
    cursor(p, 216, 116)
    p.legenda("NÃO formate: escolha Cancelar", 176)


@cena("caixa_cheia", "win")
def _caixa_cheia(p):
    win(p, 26, 16, 268, 158, "Caixa de entrada - E-mail")
    p.r(26, 30, 294, 54, "#FDECEA")
    p.t(36, 42, "Sua caixa de entrada está 99% cheia", 8.5, VERM, "lm")
    progresso(p, 36, 62, 248, 8, 0.99, VERM)
    for i, (rem, ass) in enumerate((("Promoção", "Ofertas imperdíveis"), ("Newsletter", "Resumo da semana"),
                                     ("Spam", "Você ganhou!"))):
        y = 80 + i * 24
        p.r(34, y, 286, y + 21, "#EEF1F8", raio=4)
        p.t(42, y + 10.5, rem, 8, "#1B1F2A", "lm")
        p.t(110, y + 10.5, ass, 8, "#4A5168", "lm", neg=False)
    lixeira(p, 256, 142, 0.4)
    p.legenda("Apague mensagens e esvazie a Lixeira", 186)


@cena("caixa_saida", "win")
def _caixa_saida(p):
    win(p, 26, 16, 268, 158, "Caixa de saída - E-mail")
    p.t(36, 42, "Mensagens aguardando envio (1)", 8.5, "#1B1F2A", "lm")
    p.r(34, 52, 286, 90, "#EEF1F8", raio=5)
    p.t(44, 64, "Para: cliente@empresa.com", 8, "#1B1F2A", "lm", neg=False)
    p.t(44, 78, "Anexo: Apresentacao.pptx  (35 MB)", 8, "#4A5168", "lm", neg=False)
    p.r(34, 100, 286, 130, "#FDECEA", VERM, 1, raio=5)
    p.t(44, 111, "Não enviado: anexo muito grande", 8.5, VERM, "lm")
    p.t(44, 122, "O limite costuma ser de 20 MB.", 7.5, "#4A5168", "lm", neg=False)
    botao(p, 170, 138, 114, 18, "Enviar de novo", "primario", 8)
    cursor(p, 262, 148)


@cena("destinatario", "win")
def _dest(p):
    win(p, 26, 16, 268, 158, "Nova mensagem")
    p.t(36, 44, "Para:", 8.5, "#4A5168", "lm", neg=False)
    p.r(66, 36, 284, 52, "#FDECEA", VERM, 1.2, raio=4)
    p.t(72, 44, "nome@empresa.con", 8.5, VERM, "lm")
    xis(p, 270, 44, 6)
    p.l((72, 51, 150, 51), VERM, 1)
    p.t(36, 76, "Certo:", 8.5, "#4A5168", "lm", neg=False)
    p.r(66, 68, 284, 84, "#E6F6EC", VERDE, 1.2, raio=4)
    p.t(72, 76, "nome@empresa.com", 8.5, VERDE, "lm")
    certo(p, 270, 76, 6)
    p.r(34, 98, 286, 146, BRANCO, "#C9D0E0", 1, raio=3)
    p.t(42, 108, "Assunto: Relatório", 8, "#1B1F2A", "lm", neg=False)
    p.legenda("Confira .com e não .con", 186)


@cena("email_senha", "win")
def _email_senha(p):
    win(p, 40, 22, 240, 130, "E-mail - Credenciais")
    p.e(160, 54, 12, cor=WIN_AZUL)
    p.t(160, 54, "@", 14, BRANCO)
    p.t(160, 76, "Atualize a senha do e-mail", 9, "#1B1F2A")
    campo_texto(p, 92, 88, 136, 18, "• • • • • • • •", foco=True)
    botao(p, 124, 114, 72, 18, "Salvar", "primario")
    cursor(p, 176, 122)
    p.legenda("Se trocou a senha, atualize aqui", 172)


@cena("naveg_fechar", "win")
def _naveg_fechar(p):
    win(p, 26, 22, 190, 124, "E-mail - Navegador")
    p.r(32, 36, 210, 130, BRANCO, raio=2)
    for i in range(4):
        p.r(40, 48 + i * 20, 200 - (i % 2) * 40, 54 + i * 20, "#D5DAE6", raio=2)
    p.r(190, 24, 216, 42, VERM, raio=3)
    p.l((198, 28, 208, 38), BRANCO, 1.6)
    p.l((198, 38, 208, 28), BRANCO, 1.6)
    cursor(p, 204, 34)
    p.arco(258, 84, 26, 40, 330, BRANCO, 7)
    p.pg((276, 56, 300, 68, 272, 76), BRANCO)
    p.t(258, 126, "Abra de novo", 8.5, BRANCO, neg=False)
    p.legenda("Feche por completo e abra de novo", 172)


@cena("internet_ok", "win")
def _internet_ok(p):
    win(p, 40, 20, 240, 140, "google.com - Navegador")
    p.r(46, 34, 274, 46, "#E9EDF7", raio=6)
    p.t(54, 40, "google.com", 7.5, "#1B1F2A", "lm", neg=False)
    p.t(160, 76, "Google", 18, "#4285F4")
    p.r(80, 98, 240, 114, BRANCO, "#9AA3B8", 1, raio=8)
    certo(p, 160, 138, 11)
    p.legenda("Abra um site para testar", 182)


@cena("senhas", "win")
def _senhas(p):
    p.r(96, 18, 224, 172, "#1B1F2A", raio=14)
    p.r(102, 30, 218, 160, "#F7F8FC", raio=6)
    p.t(160, 44, "Alterar senha", 9.5, "#1B1F2A")
    cadeado(p, 160, 70, 0.55, WIN_AZUL)
    campo_texto(p, 112, 96, 96, 16, "Senha nova", "#4A5168")
    campo_texto(p, 112, 118, 96, 16, "Repita a senha", "#4A5168")
    botao(p, 126, 140, 68, 16, "Salvar", "primario", 8)
    p.t(54, 100, "Use outro", 9, BRANCO, neg=False)
    p.t(54, 113, "aparelho", 9, BRANCO, neg=False)
    p.seta(88, 106, 94, 106, LARANJA, 3)
    p.t(268, 96, "Celular", 9, BRANCO, neg=False)
    p.seta(250, 92, 228, 92, LARANJA, 3)


@cena("desligar_wifi", "win")
def _desligar_wifi(p):
    barra_tarefas(p, destaque=(247, 183))
    p.r(150, 30, 304, 164, "#F3F6FC", "#C9D0E0", 1, raio=8)
    p.t(227, 44, "Configurações rápidas", 8.5, "#1B1F2A")
    p.r(158, 54, 226, 90, "#E1E5F0", "#9AA3B8", 1, raio=6)
    wifi(p, 180, 60, 0.45, "#7B8499")
    p.t(206, 80, "Wi-Fi", 8, "#4A5168", neg=False)
    p.t(180, 100, "Desativado", 7.5, VERM, neg=False)
    p.r(232, 54, 296, 90, WIN_AZUL, raio=6)
    p.t(264, 72, "Modo avião", 8, BRANCO, neg=False)
    cursor(p, 212, 64)
    p.t(72, 90, "Desligue", 11, BRANCO, neg=False)
    p.t(72, 106, "o Wi-Fi", 11, BRANCO, neg=False)
    p.seta(104, 100, 148, 78, LARANJA, 4)


@cena("abrir_configuracoes", "win")
def _abrir_config(p):
    teclas_atalho(p, 124, 14, ["Win", "I"])
    win(p, 24, 38, 272, 140, "Configurações")
    for i, nome in enumerate(("Sistema", "Bluetooth", "Rede", "Aplicativos", "Contas")):
        y = 60 + i * 22
        if nome == "Aplicativos":
            p.r(30, y, 108, y + 19, "#CFE0FF", raio=4)
            p.r(30, y + 4, 33, y + 15, WIN_AZUL)
        p.t(40, y + 9.5, nome, 8, "#1B1F2A", "lm", neg=(nome == "Aplicativos"))
    p.t(124, 62, "Aplicativos", 11, "#1B1F2A", "lm")
    for i, (nome, sel) in enumerate((("Aplicativos instalados", False), ("Inicialização", True),
                                      ("Aplicativos padrão", False))):
        y = 74 + i * 30
        p.r(122, y, 288, y + 26, "#CFE0FF" if sel else "#EEF1F8", WIN_AZUL if sel else None, 1.4, raio=5)
        p.t(132, y + 13, nome, 8.5, "#1B1F2A", "lm", neg=sel)
    cursor(p, 236, 112)


def _buscar(p, termo, resultado):
    barra_tarefas(p)
    p.r(60, 14, 260, 166, "#F3F6FC", "#C9D0E0", 1, raio=10)
    p.r(72, 24, 248, 44, BRANCO, WIN_AZUL, 1.4, raio=10)
    p.e(83, 34, 4, cor=None, borda="#394055", w=1.2)
    p.l((86, 37, 89, 40), "#394055", 1.2)
    p.t(96, 34, termo, 8.5, "#1B1F2A", "lm", neg=False)
    p.t(74, 58, "Melhor correspondência", 7.5, "#4A5168", "lm", neg=False)
    p.r(72, 66, 248, 92, "#CFE0FF", raio=5)
    p.r(80, 71, 96, 87, WIN_AZUL, raio=4)
    p.t(104, 74, resultado, 8.5, "#1B1F2A", "lm")
    p.t(104, 85, "Aplicativo", 7, "#4A5168", "lm", neg=False)
    p.t(74, 108, "Pesquisas recentes", 7.5, "#4A5168", "lm", neg=False)
    for i in range(2):
        p.r(72, 116 + i * 20, 248, 132 + i * 20, "#EEF1F8", raio=4)
    cursor(p, 200, 80)


@cena("buscar_limpeza", "win")
def _buscar_limpeza(p):
    _buscar(p, "Limpeza de Disco", "Limpeza de Disco")


@cena("buscar_seguranca", "win")
def _buscar_seguranca(p):
    _buscar(p, "Segurança do Windows", "Segurança do Windows")


@cena("ficou_rapido")
def _ficou_rapido(p):
    p.arco(160, 120, 62, 180, 240, VERM, 14)
    p.arco(160, 120, 62, 240, 300, AMARELO, 14)
    p.arco(160, 120, 62, 300, 360, VERDE, 14)
    p.l((160, 120, 196, 78), NAVY, 5)
    p.e(160, 120, 8, cor=NAVY)
    certo(p, 232, 52, 13)
    p.t(160, 154, "Mais rápido!", 13, NAVY)
    p.t(160, 172, "Se melhorou, o problema foi resolvido", 8.5, CINZA, neg=False)


# ======================================================================
# Qual cena vai em cada passo de cada problema (id_causa -> lista)
# ======================================================================
ILUSTRACAO_PASSOS = {
    1: ["ligar_sinais", "cabo_energia", "tomada_teste", "chave_fonte", "segurar30",
        "desconectar_usb", "chamado"],
    2: ["anotar", "salvar", "calor_mao", "ventilacao", "cabo_firme", "extensao", "chamado"],
    3: ["tela_azul", "esperar", "fechar_programas", "desconectar_usb", "wu_verificar",
        "lampada", "chamado"],
    4: ["reiniciar", "fechar_programas", "gerenciador", "finalizar_tarefa", "inicializacao",
        "disco", "chamado"],
    5: ["esperar", "gerenciador", "reabrir", "atualizar_programa", "arquivo_danificado",
        "reiniciar", "chamado"],
    6: ["icone_rede_ruim", "testar_sites", "wifi_reiniciar", "cabo_rede", "colegas",
        "roteador", "chamado"],
    7: ["barras_sinal", "perto_roteador", "downloads", "esquecer_rede", "rede_5g",
        "roteador", "chamado"],
    8: ["ligar_sinais", "monitor_luz", "sem_sinal", "cabo_video", "tecla_mouse",
        "input_fonte", "outro_monitor"],
    9: ["esfriar", "ventilacao", "superficie", "espaco_gabinete", "ouvir_ventilador",
        "fechar_programas", "chamado"],
    10: ["impressora_status", "papel_preso", "conexao_impressora", "config_impressoras",
         "fila_cancelar", "teste_pagina", "chamado"],
    11: ["som_mudo", "volume_programa", "caixas_som", "fone", "saida_som", "teste_som",
         "reiniciar"],
    12: ["pilhas", "receptor_usb", "porta_usb", "luz_mouse", "outro_pc", "reiniciar",
         "chamado"],
    13: ["janela_estranha", "desligar_wifi", "antivirus", "remover_ameaca", "desinstalar",
         "extensoes", "senhas", "chamado"],
    14: ["capslock", "olho_senha", "tentativas", "esqueci_link", "senha_sistema", "chamado"],
    15: ["disco", "lixeira", "downloads_pasta", "limpeza_disco", "armazenamento",
         "mover_arquivos", "chamado"],
    16: ["esperar", "gerenciador", "reiniciar", "admin", "mensagem_erro",
         "atualizar_programa", "chamado"],
    17: ["backup", "barulho_hd", "desligar", "disco", "reiniciar", "nao_formatar", "chamado"],
    18: ["porta_usb", "esperar", "este_computador", "usb_luz", "outro_pc", "nao_formatar",
         "reiniciar"],
    19: ["internet_ok", "mensagem_erro", "caixa_cheia", "caixa_saida", "destinatario",
         "naveg_fechar", "email_senha"],
    20: ["esperar", "cabo_energia", "update_trabalhando", "segurar10", "esperar",
         "wu_verificar", "chamado"],
}

_cache = {}


def imagem_cena(nome, numero=None):
    """Imagem (PIL) de uma cena, com o número do passo no canto."""
    if nome not in CENAS:
        nome = "generico"
    chave = (nome, numero)
    if chave not in _cache:
        p = Pincel(numero, FUNDOS.get(nome, "claro"))
        CENAS[nome](p)
        _cache[chave] = p.imagem()
    return _cache[chave]


def imagem_passo(id_causa, numero):
    """Imagem do passo `numero` (começa em 1) do problema `id_causa`."""
    cenas = ILUSTRACAO_PASSOS.get(id_causa, [])
    nome = cenas[numero - 1] if 0 < numero <= len(cenas) else "generico"
    return imagem_cena(nome, numero)