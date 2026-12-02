# -*- coding: utf-8 -*-
"""
EvoLink - Dados e regras, agora ligados ao banco MySQL (as 12 tabelas do modelo).

As telas continuam usando as mesmas listas e funções de antes (CHAMADOS, PROBLEMAS,
autenticar_usuario, cadastrar_cliente...). Por baixo:
  * as listas são uma cópia (cache) do que está no banco, atualizada com recarregar();
  * toda gravação vai primeiro para o banco e depois a cópia é recarregada;
  * o app recarrega a cópia a cada troca de tela (ver app.py), então o técnico vê
    na hora os chamados abertos por usuários em outros computadores.
"""

import hashlib
from datetime import datetime

import banco

FORMATO = "%d/%m/%Y %H:%M"
SITUACOES = ["Aberto", "Em atendimento", "Resolvido"]
URGENCIAS = ["Baixa", "Média", "Alta"]

# Código da empresa: só quem sabe consegue se cadastrar como técnico
# (o primeiro técnico se cadastra livremente; depois disso o código é exigido).
CODIGO_TECNICO = "evolink2026"

# No app, "Outra causa (não listada)" é a causa 0. No banco ela é uma linha real da
# tabela causas (id 99), porque id_causa_real tem chave estrangeira para causas.
ID_OUTRA_CAUSA_BD = 99


def gerar_hash(senha):
    """Nunca guardar a senha pura: guardamos só o hash (campo senha_hash)."""
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()


# Cópia (cache) das tabelas. São sempre atualizadas "no lugar" (lista[:] = ...),
# por isso os "from dados import CHAMADOS" das telas continuam valendo.
TECNICOS = []        # id_tecnico, nome, senha_hash
CLIENTES = []        # id_cliente, nome, telefone, email, endereco
SETORES = []         # id_setor, nome, id_cliente
USUARIOS = {}        # chave = login; id_usuario, nome, telefone, email, login, senha_hash,
                     #   id_cliente, id_setor, setor (nome), computador (dict ou None)
COMPUTADORES = []    # id_computador, marca, modelo, sistema_operacional, tipo, ip, id_usuario
PAGAMENTOS = []      # id_pagamento, preco_pago, tipo_pagamento, periodo_pagamento, recorrencia, desconto, id_cliente
PROBLEMAS = []       # as causas: id_causa, nome, categoria, urgencia, passos, atencao, dicas
DIAGNOSTICOS = []
CHAMADOS = []
NOTIFICACOES = []


# ======================================================================
# Utilidades
# ======================================================================
def agora():
    return datetime.now().strftime(FORMATO)


def ler_data(texto):
    try:
        return datetime.strptime(texto, FORMATO)
    except (TypeError, ValueError):
        return None


def proximo_id(lista, chave):
    return max((item[chave] for item in lista), default=0) + 1


def formatar_real(valor):
    texto = f"{valor:,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


def _texto_data(valor):
    """datetime (ou texto do banco) -> 'dd/mm/aaaa hh:mm'."""
    if valor is None:
        return None
    if isinstance(valor, str):
        valor = datetime.fromisoformat(valor)
    return valor.strftime(FORMATO)


def _txt(valor):
    """Colunas TEXT: alguns drivers devolvem bytes; o app sempre usa str."""
    if isinstance(valor, (bytes, bytearray)):
        return bytes(valor).decode("utf-8")
    return valor


def _causa_do_banco(id_causa):
    return 0 if id_causa == ID_OUTRA_CAUSA_BD else id_causa


def _causa_para_banco(id_causa):
    return ID_OUTRA_CAUSA_BD if id_causa == 0 else id_causa


def _vazio(valor):
    return "" if valor is None else _txt(valor)


# ======================================================================
# Leitura do banco (uma função por tabela)
# ======================================================================
def _carregar_tecnicos():
    TECNICOS[:] = banco.consultar(
        "SELECT id_tecnico, nome, senha_hash FROM tecnicos ORDER BY id_tecnico")


def _carregar_clientes():
    CLIENTES[:] = [
        {"id_cliente": r["id_cliente"], "nome": r["nome"], "telefone": _vazio(r["telefone"]),
         "email": _vazio(r["email"]), "endereco": _vazio(r["endereco"])}
        for r in banco.consultar(
            "SELECT id_cliente, nome, telefone, email, endereco FROM clientes ORDER BY id_cliente")]


def _carregar_setores():
    SETORES[:] = banco.consultar(
        "SELECT id_setor, nome, id_cliente FROM setores ORDER BY id_setor")


def _carregar_computadores():
    COMPUTADORES[:] = [
        {"id_computador": r["id_computador"], "marca": _vazio(r["marca"]),
         "modelo": _vazio(r["modelo"]), "sistema_operacional": _vazio(r["sistema_operacional"]),
         "tipo": _vazio(r["tipo"]), "ip": _vazio(r["ip"]), "id_usuario": r["id_usuario"]}
        for r in banco.consultar(
            "SELECT id_computador, marca, modelo, sistema_operacional, tipo, ip, id_usuario "
            "FROM computadores ORDER BY id_computador")]


def _carregar_usuarios():
    primeiro_pc = {}                       # computador "do atendimento" = o primeiro cadastrado
    for pc in COMPUTADORES:
        primeiro_pc.setdefault(pc["id_usuario"], pc)
    USUARIOS.clear()
    for r in banco.consultar(
            "SELECT u.id_usuario, u.nome, u.telefone, u.email, u.login, u.senha_hash, "
            "u.id_cliente, u.id_setor, s.nome AS setor "
            "FROM usuarios u JOIN setores s ON s.id_setor = u.id_setor ORDER BY u.id_usuario"):
        USUARIOS[r["login"].lower()] = {
            "id_usuario": r["id_usuario"], "nome": r["nome"], "telefone": _vazio(r["telefone"]),
            "email": _vazio(r["email"]), "login": r["login"], "senha_hash": r["senha_hash"],
            "id_cliente": r["id_cliente"], "id_setor": r["id_setor"], "setor": r["setor"],
            "computador": primeiro_pc.get(r["id_usuario"]),
        }


def _carregar_pagamentos():
    PAGAMENTOS[:] = [
        {"id_pagamento": r["id_pagamento"], "preco_pago": float(r["preco_pago"]),
         "tipo_pagamento": _vazio(r["tipo_pagamento"]),
         "periodo_pagamento": _vazio(r["periodo_pagamento"]),
         "recorrencia": _vazio(r["recorrencia"]),
         "desconto": float(r["desconto"] or 0), "id_cliente": r["id_cliente"]}
        for r in banco.consultar(
            "SELECT id_pagamento, preco_pago, tipo_pagamento, periodo_pagamento, recorrencia, "
            "desconto, id_cliente FROM pagamentos ORDER BY id_pagamento")]


def _carregar_problemas():
    """Causas (menos a 'Outra causa') com o passo a passo vindo da tabela solucoes."""
    passos = {}
    for r in banco.consultar(
            "SELECT id_causa, passo_a_passo FROM solucoes ORDER BY id_causa, ordem, id_solucao"):
        passos.setdefault(r["id_causa"], []).append(_txt(r["passo_a_passo"]))
    PROBLEMAS[:] = [
        {"id_causa": r["id_causa"], "nome": r["nome"], "categoria": _vazio(r["categoria"]),
         "urgencia": r["urgencia"], "passos": passos.get(r["id_causa"], []),
         "atencao": _vazio(r["atencao"]),
         "dicas": [linha for linha in _vazio(r["dicas"]).split("\n") if linha.strip()]}
        for r in banco.consultar(
            "SELECT id_causa, nome, categoria, urgencia, atencao, dicas FROM causas "
            "WHERE id_causa <> %s ORDER BY id_causa", (ID_OUTRA_CAUSA_BD,))]


def _carregar_diagnosticos():
    DIAGNOSTICOS[:] = [
        {"id_diagnostico": r["id_diagnostico"], "texto_digitado": _txt(r["texto_digitado"]),
         "resolvido": bool(r["resolvido"]), "data_hora": _texto_data(r["data_hora"]),
         "id_usuario": r["id_usuario"], "id_computador": r["id_computador"],
         "id_causa": r["id_causa"]}
        for r in banco.consultar(
            "SELECT id_diagnostico, texto_digitado, resolvido, data_hora, id_usuario, "
            "id_computador, id_causa FROM diagnosticos ORDER BY id_diagnostico")]


def _carregar_chamados():
    CHAMADOS[:] = [
        {"id_chamado": r["id_chamado"], "descricao": _txt(r["descricao"]),
         "urgencia_ia": r["urgencia_ia"], "urgencia_final": r["urgencia_final"],
         "situacao_chamado": r["situacao_chamado"],
         "data_abertura": _texto_data(r["data_abertura"]),
         "data_fechamento": _texto_data(r["data_fechamento"]),
         "id_diagnostico": r["id_diagnostico"], "id_computador": r["id_computador"],
         "id_tecnico": r["id_tecnico"], "id_causa": r["id_causa"],
         "id_causa_real": _causa_do_banco(r["id_causa_real"])}
        for r in banco.consultar(
            "SELECT id_chamado, descricao, urgencia_ia, urgencia_final, situacao_chamado, "
            "data_abertura, data_fechamento, id_diagnostico, id_computador, id_tecnico, "
            "id_causa, id_causa_real FROM chamados ORDER BY id_chamado")]


def _carregar_notificacoes():
    NOTIFICACOES[:] = [
        {"id_notificacao": r["id_notificacao"], "mensagem": _txt(r["mensagem"]),
         "lida": bool(r["lida"]), "data_hora": _texto_data(r["data_hora"]),
         "id_chamado": r["id_chamado"]}
        for r in banco.consultar(
            "SELECT id_notificacao, mensagem, lida, data_hora, id_chamado "
            "FROM notificacoes ORDER BY id_notificacao")]


# Ordem importa: computadores antes de usuarios (cada usuário guarda o seu computador).
_CARREGADORES = {
    "tecnicos": _carregar_tecnicos, "clientes": _carregar_clientes, "setores": _carregar_setores,
    "computadores": _carregar_computadores, "usuarios": _carregar_usuarios,
    "pagamentos": _carregar_pagamentos, "diagnosticos": _carregar_diagnosticos,
    "chamados": _carregar_chamados, "notificacoes": _carregar_notificacoes,
    "problemas": _carregar_problemas,
}
_DINAMICAS = [nome for nome in _CARREGADORES if nome != "problemas"]


def recarregar(*tabelas):
    """Atualiza a cópia das listas com o que está no banco.
    Sem argumentos recarrega tudo que muda durante o uso (as causas ficam de fora)."""
    escolhidas = set(tabelas) if tabelas else set(_DINAMICAS)
    if "usuarios" in escolhidas:
        escolhidas.add("computadores")
    for nome in _CARREGADORES:                    # sempre na ordem certa
        if nome in escolhidas:
            _CARREGADORES[nome]()


def iniciar():
    """Chamada uma vez ao abrir o app: confere o banco e carrega tudo."""
    recarregar(*_CARREGADORES)
    if not PROBLEMAS:
        raise RuntimeError("O banco está vazio (sem as causas dos problemas).\n"
                           "Rode antes:  python criar_banco.py")


# ======================================================================
# Buscas
# ======================================================================
def causa_por_id(id_causa):
    return next((p for p in PROBLEMAS if p["id_causa"] == id_causa), None)


def cliente_por_id(id_cliente):
    return next((c for c in CLIENTES if c["id_cliente"] == id_cliente), None)


def setor_por_id(id_setor):
    return next((s for s in SETORES if s["id_setor"] == id_setor), None)


def usuario_por_id(id_usuario):
    return next((u for u in USUARIOS.values() if u["id_usuario"] == id_usuario), None)


def computador_por_id(id_computador):
    return next((c for c in COMPUTADORES if c["id_computador"] == id_computador), None)


def tecnico_por_id(id_tecnico):
    return next((t for t in TECNICOS if t["id_tecnico"] == id_tecnico), None)


def setores_do_cliente(id_cliente):
    return [s for s in SETORES if s["id_cliente"] == id_cliente]


def contexto_chamado(chamado):
    """Junta tudo que se liga a um chamado: computador, usuário, cliente, causas, técnico."""
    pc = computador_por_id(chamado["id_computador"])
    usuario = usuario_por_id(pc["id_usuario"]) if pc else None
    cliente = cliente_por_id(usuario["id_cliente"]) if usuario else None
    return {
        "computador": pc,
        "usuario": usuario,
        "cliente": cliente,
        "causa": causa_por_id(chamado["id_causa"]),
        "causa_real": causa_por_id(chamado["id_causa_real"]),
        "tecnico": tecnico_por_id(chamado["id_tecnico"]),
    }


def urgencia_do(chamado):
    """Urgência valendo: a ajustada pelo técnico ou, se não mudou, a da IA."""
    return chamado["urgencia_final"] or chamado["urgencia_ia"]


# ======================================================================
# Login
# ======================================================================
def autenticar_usuario(login, senha):
    """Confere login e senha. Devolve o usuário ou None se estiver errado."""
    usuario = USUARIOS.get(login.strip().lower())
    if usuario and usuario["senha_hash"] == gerar_hash(senha):
        return usuario
    return None


def autenticar_tecnico(nome, senha):
    """Confere nome e senha do técnico. Devolve o técnico ou None."""
    nome = nome.strip().lower()
    for tecnico in TECNICOS:
        if tecnico["nome"].lower() == nome and tecnico["senha_hash"] == gerar_hash(senha):
            return tecnico
    return None


# ======================================================================
# Cadastros (cada função devolve (deu_certo, mensagem))
# ======================================================================
def _erro_banco(erro):
    texto = str(erro)
    if "Duplicate entry" in texto:
        return False, "Esse registro já existe (nome ou login repetido)."
    return False, f"Não foi possível salvar no banco de dados.\n{texto}"


def cadastrar_tecnico(nome, senha, codigo=""):
    nome = nome.strip()
    if len(nome) < 3:
        return False, "O nome precisa ter pelo menos 3 letras."
    if len(senha) < 4:
        return False, "A senha precisa ter pelo menos 4 caracteres."
    if TECNICOS and codigo.strip() != CODIGO_TECNICO:
        return False, "Código do técnico incorreto."
    if any(t["nome"].lower() == nome.lower() for t in TECNICOS):
        return False, "Já existe um técnico com esse nome."
    try:
        banco.executar("INSERT INTO tecnicos (nome, senha_hash) VALUES (%s, %s)",
                       (nome, gerar_hash(senha)))
        recarregar("tecnicos")
    except Exception as erro:                                  # noqa: BLE001
        return _erro_banco(erro)
    return True, "Técnico cadastrado! Agora faça o login."


def cadastrar_cliente(nome, telefone="", email="", endereco=""):
    nome = nome.strip()
    if len(nome) < 2:
        return False, "Digite o nome do cliente."
    if any(c["nome"].lower() == nome.lower() for c in CLIENTES):
        return False, "Já existe um cliente com esse nome."
    try:
        banco.executar("INSERT INTO clientes (nome, telefone, email, endereco) VALUES (%s, %s, %s, %s)",
                       (nome, telefone.strip(), email.strip(), endereco.strip()))
        recarregar("clientes")
    except Exception as erro:                                  # noqa: BLE001
        return _erro_banco(erro)
    return True, "Cliente cadastrado!"


def cadastrar_setor(nome, id_cliente):
    nome = nome.strip()
    if cliente_por_id(id_cliente) is None:
        return False, "Cadastre e escolha um cliente primeiro."
    if len(nome) < 2:
        return False, "Digite o nome do setor."
    if any(s["nome"].lower() == nome.lower() for s in setores_do_cliente(id_cliente)):
        return False, "Esse cliente já tem um setor com esse nome."
    try:
        banco.executar("INSERT INTO setores (nome, id_cliente) VALUES (%s, %s)", (nome, id_cliente))
        recarregar("setores")
    except Exception as erro:                                  # noqa: BLE001
        return _erro_banco(erro)
    return True, "Setor cadastrado!"


def cadastrar_usuario(nome, telefone, email, login, senha, id_cliente, id_setor):
    nome, login = nome.strip(), login.strip().lower()
    if cliente_por_id(id_cliente) is None:
        return False, "Cadastre e escolha um cliente primeiro."
    setor = setor_por_id(id_setor)
    if setor is None or setor["id_cliente"] != id_cliente:
        return False, "Escolha um setor desse cliente (cadastre o setor antes)."
    if len(nome) < 3:
        return False, "Digite o nome do usuário."
    if len(login) < 3 or " " in login:
        return False, "O login precisa ter pelo menos 3 letras, sem espaços."
    if len(senha) < 4:
        return False, "A senha precisa ter pelo menos 4 caracteres."
    if login in USUARIOS:
        return False, "Esse login já está em uso."
    try:
        banco.executar(
            "INSERT INTO usuarios (nome, telefone, email, login, senha_hash, id_cliente, id_setor) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (nome, telefone.strip(), email.strip(), login, gerar_hash(senha), id_cliente, id_setor))
        recarregar("usuarios")
    except Exception as erro:                                  # noqa: BLE001
        return _erro_banco(erro)
    return True, "Usuário cadastrado! Agora cadastre o computador dele."


def cadastrar_computador(marca, modelo, sistema_operacional, tipo, ip, id_usuario):
    if usuario_por_id(id_usuario) is None:
        return False, "Cadastre e escolha um usuário primeiro."
    if not marca.strip() or not modelo.strip():
        return False, "Digite a marca e o modelo."
    partes = ip.strip().split(".")
    if not (len(partes) == 4 and all(p.isdigit() and 0 <= int(p) <= 255 for p in partes)):
        return False, "IP inválido. Exemplo: 192.168.0.25"
    try:
        banco.executar(
            "INSERT INTO computadores (marca, modelo, sistema_operacional, tipo, ip, id_usuario) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (marca.strip(), modelo.strip(), sistema_operacional, tipo, ip.strip(), id_usuario))
        recarregar("computadores", "usuarios")   # o usuário passa a ter computador
    except Exception as erro:                                  # noqa: BLE001
        return _erro_banco(erro)
    return True, "Computador cadastrado!"


def cadastrar_pagamento(id_cliente, preco, tipo, periodo, recorrencia, desconto):
    if cliente_por_id(id_cliente) is None:
        return False, "Cadastre e escolha um cliente primeiro."
    try:
        preco = float(str(preco).strip().replace(".", "").replace(",", ".")) \
            if "," in str(preco) else float(str(preco).strip())
        desconto = float(str(desconto).strip().replace(",", ".") or 0)
    except ValueError:
        return False, "Digite números válidos no preço e no desconto."
    if preco <= 0:
        return False, "O preço pago precisa ser maior que zero."
    if not 0 <= desconto <= 100:
        return False, "O desconto deve ficar entre 0 e 100%."
    try:
        banco.executar(
            "INSERT INTO pagamentos (preco_pago, tipo_pagamento, periodo_pagamento, recorrencia, "
            "desconto, id_cliente) VALUES (%s, %s, %s, %s, %s, %s)",
            (preco, tipo, periodo, recorrencia, desconto, id_cliente))
        recarregar("pagamentos")
    except Exception as erro:                                  # noqa: BLE001
        return _erro_banco(erro)
    return True, "Pagamento registrado!"


# ======================================================================
# Atendimento: diagnósticos, chamados e avisos
# ======================================================================
def _mensagem_aviso(id_chamado, id_usuario, urgencia):
    usuario = usuario_por_id(id_usuario)
    quem = usuario["nome"] if usuario else "usuário"
    prefixo = "Chamado URGENTE" if urgencia == "Alta" else "Novo chamado"
    return f"{prefixo} #{id_chamado:04d} - {quem} ({urgencia})"


def registrar_diagnostico(texto, resolvido, id_usuario, id_computador, id_causa):
    """Grava um diagnóstico (ex.: o passo a passo resolveu). id_causa pode ser None."""
    id_diag = banco.executar(
        "INSERT INTO diagnosticos (texto_digitado, resolvido, data_hora, id_usuario, "
        "id_computador, id_causa) VALUES (%s, %s, %s, %s, %s, %s)",
        (texto, 1 if resolvido else 0, datetime.now().replace(microsecond=0),
         id_usuario, id_computador, id_causa))
    recarregar("diagnosticos")
    return id_diag


def abrir_chamado(descricao, urgencia_ia, id_usuario, id_computador, id_causa):
    """Grava, de uma vez só, o diagnóstico, o chamado e o aviso para o técnico.
    Se qualquer parte falhar, nada fica salvo. Devolve o chamado criado."""
    quando = datetime.now().replace(microsecond=0)
    with banco.transacao() as cur:
        cur.execute(
            "INSERT INTO diagnosticos (texto_digitado, resolvido, data_hora, id_usuario, "
            "id_computador, id_causa) VALUES (%s, %s, %s, %s, %s, %s)",
            (descricao, 0, quando, id_usuario, id_computador, id_causa))
        id_diag = cur.lastrowid
        cur.execute(
            "INSERT INTO chamados (descricao, urgencia_ia, urgencia_final, situacao_chamado, "
            "data_abertura, data_fechamento, id_diagnostico, id_computador, id_tecnico, id_causa, "
            "id_causa_real) VALUES (%s, %s, NULL, 'Aberto', %s, NULL, %s, %s, NULL, %s, NULL)",
            (descricao, urgencia_ia, quando, id_diag, id_computador, id_causa))
        id_chamado = cur.lastrowid
        cur.execute(
            "INSERT INTO notificacoes (mensagem, lida, data_hora, id_chamado) VALUES (%s, 0, %s, %s)",
            (_mensagem_aviso(id_chamado, id_usuario, urgencia_ia), quando, id_chamado))
    recarregar("diagnosticos", "chamados", "notificacoes")
    return next(c for c in CHAMADOS if c["id_chamado"] == id_chamado)


def notificar_chamado(chamado):
    """Cria o aviso para o técnico (chamado novo ou urgente) de um chamado já existente."""
    pc = computador_por_id(chamado["id_computador"])
    banco.executar(
        "INSERT INTO notificacoes (mensagem, lida, data_hora, id_chamado) VALUES (%s, 0, %s, %s)",
        (_mensagem_aviso(chamado["id_chamado"], pc["id_usuario"] if pc else None, urgencia_do(chamado)),
         ler_data(chamado["data_abertura"]) or datetime.now(), chamado["id_chamado"]))
    recarregar("notificacoes")


def atualizar_chamado(id_chamado, situacao, urgencia_final, id_causa_real, id_tecnico, data_fechamento):
    """Grava o atendimento do técnico. id_causa_real: None = não informada, 0 = outra causa.
    data_fechamento: texto 'dd/mm/aaaa hh:mm' ou None."""
    banco.executar(
        "UPDATE chamados SET situacao_chamado = %s, urgencia_final = %s, id_causa_real = %s, "
        "id_tecnico = %s, data_fechamento = %s WHERE id_chamado = %s",
        (situacao, urgencia_final,
         None if id_causa_real is None else _causa_para_banco(id_causa_real),
         id_tecnico, ler_data(data_fechamento), id_chamado))
    recarregar("chamados")


def marcar_aviso_lido(id_notificacao):
    banco.executar("UPDATE notificacoes SET lida = 1 WHERE id_notificacao = %s", (id_notificacao,))
    recarregar("notificacoes")


def marcar_avisos_do_chamado(id_chamado):
    banco.executar("UPDATE notificacoes SET lida = 1 WHERE id_chamado = %s", (id_chamado,))
    recarregar("notificacoes")


def marcar_todas_lidas():
    banco.executar("UPDATE notificacoes SET lida = 1 WHERE lida = 0")
    recarregar("notificacoes")