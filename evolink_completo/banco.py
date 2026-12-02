# -*- coding: utf-8 -*-
"""
EvoLink - Conexão com o MySQL.

Instalar o driver (uma vez só, no terminal do VS Code):
    pip install mysql-connector-python

Testar a conexão:
    python banco.py

Por padrão usa o MySQL local do WAMP (localhost:3306, usuário root, sem senha,
banco "evolink"). Para mudar, defina variáveis de ambiente antes de abrir o app:
    EVOLINK_DB_HOST, EVOLINK_DB_PORT, EVOLINK_DB_USER, EVOLINK_DB_PASSWORD, EVOLINK_DB_NAME
"""

import os
from contextlib import contextmanager

try:
    import mysql.connector
except ImportError:          # o erro aparece só quando for conectar, com instrução clara
    mysql = None

CONFIG = {
    "host": os.environ.get("EVOLINK_DB_HOST", "localhost"),
    "port": int(os.environ.get("EVOLINK_DB_PORT", "3306")),
    "user": os.environ.get("EVOLINK_DB_USER", "root"),
    "password": os.environ.get("EVOLINK_DB_PASSWORD", ""),
    "database": os.environ.get("EVOLINK_DB_NAME", "evolink"),
}

_conexao = None


def _nova_conexao(com_banco=True):
    if mysql is None:
        raise RuntimeError("Falta instalar o driver do MySQL.\n"
                           "No terminal do VS Code, digite:\n    pip install mysql-connector-python")
    cfg = dict(CONFIG, charset="utf8mb4", collation="utf8mb4_unicode_ci",
               autocommit=True, connection_timeout=5)
    if not com_banco:
        cfg.pop("database")
    return mysql.connector.connect(**cfg)


def conectar():
    """Devolve a conexão do app (cria ou refaz se tiver caído)."""
    global _conexao
    if _conexao is None or not _conexao.is_connected():
        _conexao = _nova_conexao()
    return _conexao


def fechar():
    global _conexao
    if _conexao is not None:
        try:
            _conexao.close()
        finally:
            _conexao = None


def consultar(sql, params=()):
    """SELECT: devolve uma lista de dicionários (um por linha)."""
    cursor = conectar().cursor(dictionary=True)
    try:
        cursor.execute(sql, params)
        return cursor.fetchall()
    finally:
        cursor.close()


def executar(sql, params=()):
    """INSERT / UPDATE / DELETE: devolve o id gerado (nos INSERTs)."""
    cursor = conectar().cursor()
    try:
        cursor.execute(sql, params)
        return cursor.lastrowid
    finally:
        cursor.close()


@contextmanager
def transacao():
    """Várias gravações que valem juntas: se uma falhar, nenhuma fica salva.

        with banco.transacao() as cur:
            cur.execute("INSERT ...", (...))
            novo_id = cur.lastrowid
    """
    conexao = conectar()
    conexao.start_transaction()
    cursor = conexao.cursor()
    try:
        yield cursor
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        cursor.close()


# ----------------------------------------------------------------------
# Scripts .sql (usados pelo criar_banco.py)
# ----------------------------------------------------------------------
def dividir_sql(texto):
    """Quebra um arquivo .sql em comandos (respeita textos entre aspas e comentários --)."""
    comandos, atual = [], []
    em_texto = False
    i, n = 0, len(texto)
    while i < n:
        c = texto[i]
        if em_texto:
            atual.append(c)
            if c == "\\" and i + 1 < n:
                atual.append(texto[i + 1])
                i += 2
                continue
            if c == "'":
                em_texto = False
        elif texto.startswith("--", i):          # comentário: vai até o fim da linha
            fim = texto.find("\n", i)
            i = n if fim == -1 else fim
            continue
        elif c == "'":
            em_texto = True
            atual.append(c)
        elif c == ";":
            comando = "".join(atual).strip()
            if comando:
                comandos.append(comando)
            atual = []
        else:
            atual.append(c)
        i += 1
    resto = "".join(atual).strip()
    if resto:
        comandos.append(resto)
    return comandos


def executar_script(caminho):
    """Roda um arquivo .sql inteiro. Devolve quantos comandos foram executados."""
    with open(caminho, encoding="utf-8") as arquivo:
        comandos = dividir_sql(arquivo.read())
    conexao = _nova_conexao(com_banco=False)       # o script cria/seleciona o banco
    try:
        cursor = conexao.cursor()
        for comando in comandos:
            cursor.execute(comando)
        cursor.close()
        conexao.commit()
    finally:
        conexao.close()
    return len(comandos)


if __name__ == "__main__":
    try:
        total = consultar("SELECT COUNT(*) AS n FROM chamados")[0]["n"]
        print(f"Conexão OK. Banco '{CONFIG['database']}' tem {total} chamado(s).")
    except Exception as erro:                       # noqa: BLE001
        print("Não foi possível conectar ao banco:")
        print(erro)
        print("\nConfira se o MySQL do WAMP está ligado e se você já rodou:  python criar_banco.py")