# -*- coding: utf-8 -*-
"""
EvoLink - Contas usadas nos relatórios, gráficos e no desempenho da IA.
Tudo sai das listas de dados.py (depois, de consultas ao banco).
"""

from collections import Counter, defaultdict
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


# ======================================================================
# Análise de recorrências (NOVO)
# ======================================================================
def _causa_efetiva(chamado):
    """Causa confirmada pelo técnico ou, se ainda não há, a sugerida pela IA."""
    return chamado["id_causa_real"] if chamado["id_causa_real"] is not None else chamado["id_causa"]


def reincidencia_por_computador(minimo=2):
    """Computadores com pelo menos `minimo` chamados, do maior para o menor."""
    contagem = Counter()
    causas_por_pc = defaultdict(Counter)
    for c in CHAMADOS:
        if c["id_computador"] is None:
            continue
        contagem[c["id_computador"]] += 1
        causas_por_pc[c["id_computador"]][_causa_efetiva(c)] += 1
    resultado = []
    for id_pc, total in contagem.items():
        if total < minimo:
            continue
        pc = dados.computador_por_id(id_pc)
        if not pc:
            continue
        causa_comum = causas_por_pc[id_pc].most_common(1)[0][0]
        resultado.append({
            "id_computador": id_pc,
            "descricao": f"{pc['marca']} {pc['modelo']} (IP {pc['ip']})",
            "total": total,
            "causa": nome_causa(causa_comum),
        })
    return sorted(resultado, key=lambda x: x["total"], reverse=True)


def reincidencia_por_usuario(minimo=2):
    """Usuários com pelo menos `minimo` chamados, do maior para o menor."""
    contagem = Counter()
    causas_por_usuario = defaultdict(Counter)
    for c in CHAMADOS:
        pc = dados.computador_por_id(c["id_computador"]) if c["id_computador"] else None
        if not pc:
            continue
        usuario = dados.usuario_por_id(pc["id_usuario"])
        if not usuario:
            continue
        contagem[usuario["id_usuario"]] += 1
        causas_por_usuario[usuario["id_usuario"]][_causa_efetiva(c)] += 1
    resultado = []
    for id_u, total in contagem.items():
        if total < minimo:
            continue
        usuario = dados.usuario_por_id(id_u)
        causa_comum = causas_por_usuario[id_u].most_common(1)[0][0]
        resultado.append({
            "id_usuario": id_u,
            "nome": usuario["nome"],
            "setor": usuario["setor"],
            "total": total,
            "causa": nome_causa(causa_comum),
        })
    return sorted(resultado, key=lambda x: x["total"], reverse=True)


def reincidencia_causa_por_computador(minimo=2):
    """Pares (computador, causa) que se repetem — a recorrência 'verdadeira'."""
    contagem = Counter()
    for c in CHAMADOS:
        if c["id_computador"] is None:
            continue
        contagem[(c["id_computador"], _causa_efetiva(c))] += 1
    resultado = []
    for (id_pc, id_causa), total in contagem.items():
        if total < minimo:
            continue
        pc = dados.computador_por_id(id_pc)
        if not pc:
            continue
        resultado.append({
            "descricao": f"{pc['marca']} {pc['modelo']} → {nome_causa(id_causa)}",
            "total": total,
        })
    return sorted(resultado, key=lambda x: x["total"], reverse=True)


def reincidencia_por_cliente(minimo=2):
    """Clientes com pelo menos `minimo` chamados, do maior para o menor."""
    contagem = Counter()
    for c in CHAMADOS:
        ctx = dados.contexto_chamado(c)
        if ctx["cliente"]:
            contagem[ctx["cliente"]["nome"]] += 1
    return [(nome, n) for nome, n in contagem.most_common() if n >= minimo]


def por_dia_semana():
    """Chamados abertos por dia da semana (Seg a Dom)."""
    nomes = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    contagem = Counter()
    for c in CHAMADOS:
        a = ler_data(c["data_abertura"])
        if a:
            contagem[a.weekday()] += 1
    return [(nomes[i], contagem.get(i, 0)) for i in range(7)]


def por_faixa_horaria():
    """Chamados por faixa de 3 horas (0-3h, 3-6h, ...)."""
    contagem = Counter()
    for c in CHAMADOS:
        a = ler_data(c["data_abertura"])
        if a:
            contagem[a.hour] += 1
    faixas = [("0-3h", 0), ("3-6h", 3), ("6-9h", 6), ("9-12h", 9),
              ("12-15h", 12), ("15-18h", 15), ("18-21h", 18), ("21-24h", 21)]
    return [(rotulo, sum(contagem.get(h, 0) for h in range(inicio, inicio + 3)))
            for rotulo, inicio in faixas]


def tempo_medio_entre_chamados_mesmo_pc():
    """Tempo médio (em dias) entre dois chamados seguidos do mesmo computador."""
    por_pc = defaultdict(list)
    for c in CHAMADOS:
        if c["id_computador"] is None:
            continue
        data = ler_data(c["data_abertura"])
        if data:
            por_pc[c["id_computador"]].append(data)
    difs = []
    for datas in por_pc.values():
        if len(datas) < 2:
            continue
        datas.sort()
        for i in range(1, len(datas)):
            difs.append((datas[i] - datas[i - 1]).total_seconds() / 86400)
    return sum(difs) / len(difs) if difs else None


def resumo_reincidencia():
    """Números gerais sobre reincidência (para os chips do topo da tela)."""
    total = len(CHAMADOS)
    if not total:
        return {"pct_reincidentes": None, "qtd_computadores_reincidentes": 0,
                "chamados_em_reincidentes": 0, "max_chamados_pc": 0, "tempo_medio": None}
    pcs = reincidencia_por_computador(2)
    em_reinc = sum(p["total"] for p in pcs)
    return {
        "pct_reincidentes": _percentual(em_reinc, total),
        "qtd_computadores_reincidentes": len(pcs),
        "chamados_em_reincidentes": em_reinc,
        "max_chamados_pc": pcs[0]["total"] if pcs else 0,
        "tempo_medio": tempo_medio_entre_chamados_mesmo_pc(),
    }