-- =====================================================================
-- EvoLink - Esquema do banco de dados (MySQL / MariaDB)
-- Gerado a partir do diagrama: evolink_populado_com_diagrama_ja_ligado_2_0.mwb
--
-- ATENÇÃO: este arquivo APAGA e recria as 12 tabelas (serve para zerar o banco).
-- Ajustes feitos em relação ao diagrama (todos de propósito):
--   1) Engine InnoDB (o diagrama estava em MyISAM, que ignora chaves
--      estrangeiras e não tem transação).
--   2) Uma coluna por relação: o diagrama tinha colunas duplicadas
--      (ex.: id_computador e computadores_id_computador). Ficou só a
--      id_computador, agora com a chave estrangeira de verdade.
--   3) causas ganhou categoria, urgencia, atencao e dicas (o app usa esses
--      campos nos 20 problemas).
--   4) diagnosticos.id_causa e chamados.id_causa podem ser NULL: é o caso
--      de "Meu problema não está na lista".
--   5) A causa 99 é "Outra causa (não listada)": o técnico escolhe essa opção
--      ao fechar um chamado cuja causa real não está entre as 20.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS evolink
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;
USE evolink;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS notificacoes;
DROP TABLE IF EXISTS chamados;
DROP TABLE IF EXISTS diagnosticos;
DROP TABLE IF EXISTS solucoes;
DROP TABLE IF EXISTS sintomas;
DROP TABLE IF EXISTS pagamentos;
DROP TABLE IF EXISTS computadores;
DROP TABLE IF EXISTS usuarios;
DROP TABLE IF EXISTS setores;
DROP TABLE IF EXISTS tecnicos;
DROP TABLE IF EXISTS causas;
DROP TABLE IF EXISTS clientes;
SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------------------------------------------------
-- Cadastros
-- ---------------------------------------------------------------------
CREATE TABLE clientes (
    id_cliente   INT          NOT NULL AUTO_INCREMENT,
    nome         VARCHAR(150) NOT NULL,
    telefone     VARCHAR(30)  NULL,
    email        VARCHAR(100) NULL,
    endereco     TEXT         NULL,
    PRIMARY KEY (id_cliente)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE setores (
    id_setor     INT          NOT NULL AUTO_INCREMENT,
    nome         VARCHAR(100) NOT NULL,
    id_cliente   INT          NOT NULL,
    PRIMARY KEY (id_setor),
    KEY idx_setores_cliente (id_cliente),
    CONSTRAINT fk_setores_clientes FOREIGN KEY (id_cliente)
        REFERENCES clientes (id_cliente)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE usuarios (
    id_usuario   INT          NOT NULL AUTO_INCREMENT,
    nome         VARCHAR(150) NOT NULL,
    telefone     VARCHAR(30)  NULL,
    email        VARCHAR(100) NULL,
    login        VARCHAR(50)  NOT NULL,
    senha_hash   VARCHAR(255) NOT NULL,
    id_cliente   INT          NOT NULL,
    id_setor     INT          NOT NULL,
    PRIMARY KEY (id_usuario),
    UNIQUE KEY uq_usuarios_login (login),
    KEY idx_usuarios_cliente (id_cliente),
    KEY idx_usuarios_setor (id_setor),
    CONSTRAINT fk_usuarios_clientes FOREIGN KEY (id_cliente)
        REFERENCES clientes (id_cliente),
    CONSTRAINT fk_usuarios_setores FOREIGN KEY (id_setor)
        REFERENCES setores (id_setor)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE computadores (
    id_computador        INT         NOT NULL AUTO_INCREMENT,
    marca                VARCHAR(50) NULL,
    modelo               VARCHAR(50) NULL,
    sistema_operacional  VARCHAR(50) NULL,
    tipo                 VARCHAR(50) NULL,
    ip                   VARCHAR(45) NULL,
    id_usuario           INT         NOT NULL,
    PRIMARY KEY (id_computador),
    KEY idx_computadores_usuario (id_usuario),
    CONSTRAINT fk_computadores_usuarios FOREIGN KEY (id_usuario)
        REFERENCES usuarios (id_usuario)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE tecnicos (
    id_tecnico   INT          NOT NULL AUTO_INCREMENT,
    nome         VARCHAR(100) NOT NULL,
    senha_hash   VARCHAR(255) NOT NULL,
    PRIMARY KEY (id_tecnico),
    UNIQUE KEY uq_tecnicos_nome (nome)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE pagamentos (
    id_pagamento       INT           NOT NULL AUTO_INCREMENT,
    preco_pago         DECIMAL(10,2) NOT NULL,
    tipo_pagamento     VARCHAR(50)   NULL,
    periodo_pagamento  VARCHAR(50)   NULL,
    recorrencia        VARCHAR(50)   NULL,
    desconto           DECIMAL(10,2) NULL DEFAULT 0.00,
    id_cliente         INT           NOT NULL,
    PRIMARY KEY (id_pagamento),
    KEY idx_pagamentos_cliente (id_cliente),
    CONSTRAINT fk_pagamentos_clientes FOREIGN KEY (id_cliente)
        REFERENCES clientes (id_cliente)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- Base de conhecimento (causas, sintomas e passo a passo)
-- ---------------------------------------------------------------------
CREATE TABLE causas (
    id_causa    INT          NOT NULL AUTO_INCREMENT,
    nome        VARCHAR(150) NOT NULL,
    categoria   VARCHAR(50)  NULL,
    urgencia    VARCHAR(20)  NOT NULL DEFAULT 'Média',
    atencao     TEXT         NULL,
    dicas       TEXT         NULL,          -- uma dica por linha
    PRIMARY KEY (id_causa)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE sintomas (
    id_sintoma         INT  NOT NULL AUTO_INCREMENT,
    descricao_sintoma  TEXT NOT NULL,
    id_causa           INT  NOT NULL,
    PRIMARY KEY (id_sintoma),
    KEY idx_sintomas_causa (id_causa),
    CONSTRAINT fk_sintomas_causas FOREIGN KEY (id_causa)
        REFERENCES causas (id_causa)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE solucoes (
    id_solucao       INT  NOT NULL AUTO_INCREMENT,
    passo_a_passo    TEXT NOT NULL,           -- texto de UM passo
    ordem            INT  NULL,               -- posição do passo (1, 2, 3...)
    id_causa         INT  NOT NULL,
    PRIMARY KEY (id_solucao),
    KEY idx_solucoes_causa (id_causa),
    CONSTRAINT fk_solucoes_causas FOREIGN KEY (id_causa)
        REFERENCES causas (id_causa)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- Atendimento
-- ---------------------------------------------------------------------
CREATE TABLE diagnosticos (
    id_diagnostico  INT           NOT NULL AUTO_INCREMENT,
    texto_digitado  TEXT          NOT NULL,
    probabilidade   DECIMAL(5,2)  NULL,
    resolvido       TINYINT(1)    NOT NULL DEFAULT 0,
    data_hora       DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario      INT           NOT NULL,
    id_computador   INT           NOT NULL,
    id_causa        INT           NULL,
    PRIMARY KEY (id_diagnostico),
    KEY idx_diag_usuario (id_usuario),
    KEY idx_diag_computador (id_computador),
    KEY idx_diag_causa (id_causa),
    CONSTRAINT fk_diagnosticos_usuarios FOREIGN KEY (id_usuario)
        REFERENCES usuarios (id_usuario),
    CONSTRAINT fk_diagnosticos_computadores FOREIGN KEY (id_computador)
        REFERENCES computadores (id_computador),
    CONSTRAINT fk_diagnosticos_causas FOREIGN KEY (id_causa)
        REFERENCES causas (id_causa)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE chamados (
    id_chamado        INT         NOT NULL AUTO_INCREMENT,
    descricao         TEXT        NOT NULL,
    urgencia_ia       VARCHAR(20) NULL,
    urgencia_final    VARCHAR(20) NULL,       -- NULL = o técnico manteve a da IA
    situacao_chamado  VARCHAR(50) NOT NULL DEFAULT 'Aberto',
    data_abertura     DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    data_fechamento   DATETIME    NULL,
    id_diagnostico    INT         NULL,
    id_computador     INT         NOT NULL,
    id_tecnico        INT         NULL,
    id_causa          INT         NULL,       -- causa provável (sugerida pela IA)
    id_causa_real     INT         NULL,       -- causa real (informada pelo técnico)
    PRIMARY KEY (id_chamado),
    KEY idx_chamados_diagnostico (id_diagnostico),
    KEY idx_chamados_computador (id_computador),
    KEY idx_chamados_tecnico (id_tecnico),
    KEY idx_chamados_causa (id_causa),
    KEY idx_chamados_causa_real (id_causa_real),
    KEY idx_chamados_situacao (situacao_chamado),
    CONSTRAINT fk_chamados_diagnosticos FOREIGN KEY (id_diagnostico)
        REFERENCES diagnosticos (id_diagnostico),
    CONSTRAINT fk_chamados_computadores FOREIGN KEY (id_computador)
        REFERENCES computadores (id_computador),
    CONSTRAINT fk_chamados_tecnicos FOREIGN KEY (id_tecnico)
        REFERENCES tecnicos (id_tecnico),
    CONSTRAINT fk_chamados_causas FOREIGN KEY (id_causa)
        REFERENCES causas (id_causa),
    CONSTRAINT fk_chamados_causas_real FOREIGN KEY (id_causa_real)
        REFERENCES causas (id_causa)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE notificacoes (
    id_notificacao  INT        NOT NULL AUTO_INCREMENT,
    mensagem        TEXT       NOT NULL,
    lida            TINYINT(1) NOT NULL DEFAULT 0,
    data_hora       DATETIME   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_chamado      INT        NOT NULL,
    PRIMARY KEY (id_notificacao),
    KEY idx_notificacoes_chamado (id_chamado),
    CONSTRAINT fk_notificacoes_chamados FOREIGN KEY (id_chamado)
        REFERENCES chamados (id_chamado)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;