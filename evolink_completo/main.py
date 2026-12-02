# -*- coding: utf-8 -*-
"""
EvoLink - Suporte técnico inteligente

Como instalar (uma vez só, no terminal do VS Code):
    pip install customtkinter pillow mysql-connector-python

Como criar o banco (uma vez só, com o MySQL do WAMP ligado):
    python criar_banco.py

Como rodar (abra ESTA pasta no VS Code):
    python main.py

Login de teste do usuário:  maria   |  1234
Login de teste do técnico:  carlos  |  1234
"""

import tkinter as tk
from tkinter import messagebox

import dados
from app import EvoLinkApp

if __name__ == "__main__":
    try:
        dados.iniciar()          # conecta no MySQL e carrega os dados
    except Exception as erro:                                      # noqa: BLE001
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror(
            "EvoLink",
            "Não foi possível abrir o banco de dados.\n\n" + str(erro) +
            "\n\nConfira se o MySQL do WAMP está ligado e se já rodou:  python criar_banco.py")
        raiz.destroy()
        raise SystemExit(1)
    EvoLinkApp().mainloop()