# -*- coding: utf-8 -*-
"""
EvoLink - Ranking dos passos: qual passo tem MAIS chance de resolver cada problema.

Para cada problema (id_causa), a lista tem um número por passo, na mesma ordem
de "passos" em dados.py:
    1 = passo com a maior chance de resolver (1°)
    2 = segundo com mais chance (2°) ... e assim por diante
    0 = passo que não entra no ranking (observar, guardar arquivos, abrir chamado...)

São estimativas baseadas em casos comuns de suporte. Para mudar a ordem de
um problema, é só editar os números da lista dele.
"""

RANKING_PASSOS = {
    1:  [0, 1, 2, 3, 4, 5, 0],      # O computador não liga
    2:  [0, 0, 0, 1, 2, 3, 0],      # O computador desliga sozinho
    3:  [0, 0, 3, 1, 2, 4, 0],      # Tela azul ou reinício repentino
    4:  [1, 2, 5, 6, 3, 4, 0],      # O computador está muito lento
    5:  [2, 1, 3, 5, 6, 4, 0],      # Programas travando ou congelando
    6:  [0, 0, 2, 3, 0, 1, 0],      # Sem conexão com a internet
    7:  [0, 2, 3, 4, 5, 1, 0],      # Wi-Fi lento ou caindo toda hora
    8:  [0, 3, 0, 1, 4, 2, 0],      # Sem imagem no monitor (tela preta)
    9:  [1, 3, 2, 4, 0, 5, 0],      # Computador esquentando ou com barulho
    10: [4, 6, 5, 3, 1, 2, 0],      # A impressora não imprime
    11: [1, 2, 4, 5, 3, 0, 6],      # Sem som no computador
    12: [2, 3, 1, 0, 0, 4, 0],      # Teclado ou mouse não funciona
    13: [0, 0, 1, 2, 3, 4, 0, 0],   # Vírus, anúncios ou janelas estranhas
    14: [1, 0, 2, 3, 4, 0],         # Esqueci a senha do computador
    15: [0, 4, 2, 3, 5, 1, 0],      # Disco cheio ou pouco espaço
    16: [3, 1, 2, 4, 0, 5, 0],      # Um programa não abre ou fecha sozinho
    17: [0, 0, 0, 1, 2, 0, 0],      # Arquivos demoram para abrir / HD com barulho
    18: [1, 3, 0, 0, 0, 0, 2],      # Pen drive ou HD externo não é reconhecido
    19: [2, 0, 3, 1, 4, 5, 6],      # E-mail não envia ou não recebe
    20: [1, 0, 2, 3, 4, 5, 0],      # Atualização do Windows travada
}


def ranking_do_problema(problema):
    """Devolve uma lista com a posição de cada passo (1, 2, 3...) ou None
    quando o passo não entra no ranking."""
    passos = problema["passos"]
    posicoes = RANKING_PASSOS.get(problema["id_causa"])
    if not posicoes or len(posicoes) != len(passos):
        return [None] * len(passos)      # sem ranking cadastrado: não mostra nada
    return [p or None for p in posicoes]