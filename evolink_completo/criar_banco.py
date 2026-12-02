# -*- coding: utf-8 -*-
"""
EvoLink - Cria o banco "evolink" e coloca os dados de exemplo.

Como usar (MySQL do WAMP ligado, terminal aberto NESTA pasta):
    python criar_banco.py            -> cria as 12 tabelas e os dados de exemplo
    python criar_banco.py --extra    -> o mesmo + 50 clientes extras para teste
    python criar_banco.py --vazio    -> cria só as tabelas (sem dados de exemplo)

ATENÇÃO: apaga as tabelas do banco evolink e cria de novo.
"""

import os
import sys

import banco

PASTA = os.path.dirname(os.path.abspath(__file__))


def rodar(nome_arquivo):
    caminho = os.path.join(PASTA, nome_arquivo)
    total = banco.executar_script(caminho)
    print(f"  {nome_arquivo}: {total} comandos executados")


def main():
    opcoes = set(sys.argv[1:])
    print(f"Conectando em {banco.CONFIG['host']}:{banco.CONFIG['port']} "
          f"como '{banco.CONFIG['user']}'...")
    try:
        rodar("schema_mysql.sql")
        if "--vazio" not in opcoes:
            rodar("populacao_mysql.sql")
        if "--extra" in opcoes:
            rodar("populacao_extra_50_clientes.sql")
    except Exception as erro:                        # noqa: BLE001
        print("\nDeu erro ao criar o banco:")
        print(erro)
        print("\nConfira se o MySQL do WAMP está ligado (ícone verde) e se o usuário/senha estão certos.")
        sys.exit(1)

    print("\nResumo do banco:")
    for tabela in ("tecnicos", "clientes", "setores", "usuarios", "computadores", "pagamentos",
                   "causas", "sintomas", "solucoes", "diagnosticos", "chamados", "notificacoes"):
        total = banco.consultar(f"SELECT COUNT(*) AS n FROM {tabela}")[0]["n"]
        print(f"  {tabela:<14} {total}")
    banco.fechar()
    print("\nPronto! Agora abra o app:  python main.py")


if __name__ == "__main__":
    main()