# -*- coding: utf-8 -*-
"""
EvoLink - Contas usadas nos relatórios, gráficos e no desempenho da IA.
Tudo sai das listas de dados.py (depois, de consultas ao banco).
"""

from collections import Counter
from datetime import datetime, timedelta

import dados
from dados import CHAMADOS, DIAGNOSTICOS, NOTIFICACOES, SITUACOES, URGENCIAS, ler_data, urgencia_do


def nome_causa(id_causa):
    if id_causa == 0:
        return "Outra causa"
    causa = dados.causa_por_id(id_causa)
    return causa["nome"] if causa else "Não identificada"


def _percentual(parte, total):
    return round(parte * 100 / total) if total else None


# ----------------------------------------------------------------------
# Contagens para tabelas e gráficos
# ----------------------------------------------------------------------
def por_situacao():
    contagem = Counter(c["situacao_chamado"] for c in CHAMADOS)
    return [(s, contagem.get(s, 0)) for s in SITUACOES]


def por_urgencia():
    contagem = Counter(urgencia_do(c) for c in CHAMADOS)
    return [(u, contagem.get(u, 0)) for u in ("Alta", "Média", "Baixa")]


def principais_causas(n=8):
    contagem = Counter(c["id_causa"] for c in CHAMADOS)
    return [(nome_causa(i), q) for i, q in contagem.most_common(n)]


def por_cliente():
    contagem = Counter()
    for chamado in CHAMADOS:
        cliente = dados.contexto_chamado(chamado)["cliente"]
        contagem[cliente["nome"] if cliente else "Sem cliente"] += 1
    return contagem.most_common()


def por_tecnico():
    contagem = Counter()
    for chamado in CHAMADOS:
        tecnico = dados.tecnico_por_id(chamado["id_tecnico"])
        contagem[tecnico["nome"].title() if tecnico else "Sem técnico"] += 1
    return contagem.most_common()


def por_semana(n=8):
    """Chamados abertos em cada uma das últimas n semanas."""
    hoje = datetime.now()
    segunda = (hoje - timedelta(days=hoje.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    resultado = []
    for i in range(n - 1, -1, -1):
        inicio = segunda - timedelta(days=7 * i)
        fim = inicio + timedelta(days=7)
        total = sum(1 for c in CHAMADOS
                    if (a := ler_data(c["data_abertura"])) and inicio <= a < fim)
        resultado.append((inicio.strftime("%d/%m"), total))
    return resultado


def diagnosticos_resolucao():
    """(resolvidos pelo passo a passo, viraram chamado)"""
    resolvidos = sum(1 for d in DIAGNOSTICOS if d["resolvido"])
    return resolvidos, len(DIAGNOSTICOS) - resolvidos


# ----------------------------------------------------------------------
# Números gerais
# ----------------------------------------------------------------------
def tempo_medio_horas():
    horas = []
    for c in CHAMADOS:
        abertura = ler_data(c["data_abertura"])
        fechamento = ler_data(c["data_fechamento"]) if c["data_fechamento"] else None
        if abertura and fechamento and fechamento >= abertura:
            horas.append((fechamento - abertura).total_seconds() / 3600)
    return sum(horas) / len(horas) if horas else None


def formatar_horas(horas):
    if horas is None:
        return "—"
    if horas < 1:
        return f"{round(horas * 60)} min"
    if horas < 48:
        return f"{horas:.1f}".replace(".", ",") + " h"
    return f"{horas / 24:.1f}".replace(".", ",") + " dias"


def resumo():
    resolvidos_diag, viraram = diagnosticos_resolucao()
    total_diag = resolvidos_diag + viraram
    return {
        "total": len(CHAMADOS),
        "abertos": sum(1 for c in CHAMADOS if c["situacao_chamado"] == "Aberto"),
        "em_atendimento": sum(1 for c in CHAMADOS if c["situacao_chamado"] == "Em atendimento"),
        "resolvidos": sum(1 for c in CHAMADOS if c["situacao_chamado"] == "Resolvido"),
        "urgentes": sum(1 for c in CHAMADOS
                        if c["situacao_chamado"] != "Resolvido" and urgencia_do(c) == "Alta"),
        "nao_lidas": sum(1 for n in NOTIFICACOES if not n["lida"]),
        "tempo_medio": tempo_medio_horas(),
        "diagnosticos": total_diag,
        "resolvidos_sem_chamado": _percentual(resolvidos_diag, total_diag),
    }


# ----------------------------------------------------------------------
# Desempenho da IA
# ----------------------------------------------------------------------
def _avaliados():
    """Chamados em que o técnico informou a causa real e a IA tinha sugerido uma."""
    return [c for c in CHAMADOS
            if c["id_causa_real"] is not None and c["id_causa"] is not None]


def desempenho_ia():
    avaliados = _avaliados()
    acertos = sum(1 for c in avaliados if c["id_causa"] == c["id_causa_real"])
    fechados = [c for c in CHAMADOS if c["situacao_chamado"] == "Resolvido"]
    urgencia_ok = sum(1 for c in fechados if c["urgencia_final"] in (None, c["urgencia_ia"]))
    return {
        "avaliados": len(avaliados), "acertos": acertos,
        "taxa_causa": _percentual(acertos, len(avaliados)),
        "urgencia_avaliados": len(fechados), "urgencia_acertos": urgencia_ok,
        "taxa_urgencia": _percentual(urgencia_ok, len(fechados)),
    }


def acerto_por_causa(minimo=2):
    grupos = {}
    for c in _avaliados():
        total, certos = grupos.get(c["id_causa"], (0, 0))
        grupos[c["id_causa"]] = (total + 1, certos + (c["id_causa"] == c["id_causa_real"]))
    itens = [(f"{nome_causa(i)} ({t})", _percentual(a, t))
             for i, (t, a) in grupos.items() if t >= minimo]
    return sorted(itens, key=lambda x: x[1], reverse=True)


# ----------------------------------------------------------------------
# Exportação
# ----------------------------------------------------------------------
def linhas_exportacao():
    cabecalho = ["Chamado", "Abertura", "Fechamento", "Usuário", "Cliente", "Setor",
                 "Computador", "IP", "Causa provável", "Causa real", "Urgência IA",
                 "Urgência final", "Situação", "Técnico", "Descrição"]
    linhas = [cabecalho]
    for c in sorted(CHAMADOS, key=lambda x: x["id_chamado"]):
        ctx = dados.contexto_chamado(c)
        pc, usuario, cliente = ctx["computador"], ctx["usuario"], ctx["cliente"]
        linhas.append([
            f"{c['id_chamado']:04d}", c["data_abertura"], c["data_fechamento"] or "",
            usuario["nome"] if usuario else "", cliente["nome"] if cliente else "",
            usuario["setor"] if usuario else "",
            f"{pc['marca']} {pc['modelo']}" if pc else "", pc["ip"] if pc else "",
            nome_causa(c["id_causa"]),
            nome_causa(c["id_causa_real"]) if c["id_causa_real"] is not None else "",
            c["urgencia_ia"], c["urgencia_final"] or "", c["situacao_chamado"],
            ctx["tecnico"]["nome"].title() if ctx["tecnico"] else "", c["descricao"],
        ])
    return linhas
