-- EvoLink - Views de análise de recorrências (OPCIONAL).
-- Rodar UMA vez, depois que o banco "evolink" já existir (criar_banco.py já foi rodado).
--
-- No phpMyAdmin: aba "SQL", cole o conteúdo e clique em Executar.
-- Ou no terminal (dentro da pasta do projeto):
--     mysql -u root evolink < views_analise_mysql.sql

USE evolink;

-- 1) Computadores com mais chamados
CREATE OR REPLACE VIEW vw_reincidencia_computador AS
SELECT
    cp.id_computador,
    CONCAT(cp.marca, ' ', cp.modelo, ' (IP ', cp.ip, ')') AS computador,
    u.nome                                              AS usuario,
    COUNT(*)                                            AS total_chamados,
    MAX(ch.data_abertura)                               AS ultimo_chamado
FROM chamados ch
JOIN computadores cp ON cp.id_computador = ch.id_computador
LEFT JOIN usuarios u ON u.id_usuario = cp.id_usuario
GROUP BY cp.id_computador, cp.marca, cp.modelo, cp.ip, u.nome
HAVING COUNT(*) >= 2
ORDER BY total_chamados DESC;

-- 2) Usuários que mais abrem chamados
CREATE OR REPLACE VIEW vw_reincidencia_usuario AS
SELECT
    u.id_usuario,
    u.nome          AS usuario,
    s.nome          AS setor,
    cl.nome         AS cliente,
    COUNT(*)        AS total_chamados
FROM chamados ch
JOIN computadores cp ON cp.id_computador = ch.id_computador
JOIN usuarios u     ON u.id_usuario       = cp.id_usuario
JOIN setores  s     ON s.id_setor         = u.id_setor
JOIN clientes cl    ON cl.id_cliente      = u.id_cliente
GROUP BY u.id_usuario, u.nome, s.nome, cl.nome
HAVING COUNT(*) >= 2
ORDER BY total_chamados DESC;

-- 3) Mesmo problema no mesmo computador (reincidência exata)
CREATE OR REPLACE VIEW vw_reincidencia_causa_pc AS
SELECT
    cp.id_computador,
    CONCAT(cp.marca, ' ', cp.modelo)                   AS computador,
    cp.ip,
    ca.id_causa,
    ca.nome                                            AS causa,
    COUNT(*)                                           AS vezes
FROM chamados ch
JOIN computadores cp ON cp.id_computador = ch.id_computador
JOIN causas ca       ON ca.id_causa      = COALESCE(ch.id_causa_real, ch.id_causa)
GROUP BY cp.id_computador, cp.marca, cp.modelo, cp.ip, ca.id_causa, ca.nome
HAVING COUNT(*) >= 2
ORDER BY vezes DESC;

-- 4) Clientes com mais chamados
CREATE OR REPLACE VIEW vw_reincidencia_cliente AS
SELECT
    cl.id_cliente,
    cl.nome        AS cliente,
    COUNT(*)       AS total_chamados
FROM chamados ch
JOIN computadores cp ON cp.id_computador = ch.id_computador
JOIN usuarios u     ON u.id_usuario       = cp.id_usuario
JOIN clientes cl    ON cl.id_cliente      = u.id_cliente
GROUP BY cl.id_cliente, cl.nome
HAVING COUNT(*) >= 2
ORDER BY total_chamados DESC;

-- 5) Chamados por dia da semana
CREATE OR REPLACE VIEW vw_chamados_por_dia_semana AS
SELECT
    WEEKDAY(data_abertura)              AS ordem,
    ELT(WEEKDAY(data_abertura) + 1,
        'Seg','Ter','Qua','Qui','Sex','Sáb','Dom')     AS dia_semana,
    COUNT(*)                            AS total
FROM chamados
WHERE data_abertura IS NOT NULL
GROUP BY ordem, dia_semana
ORDER BY ordem;

-- 6) Chamados por faixa de horário (blocos de 3 horas)
CREATE OR REPLACE VIEW vw_chamados_por_faixa_horaria AS
SELECT
    CONCAT(FLOOR(HOUR(data_abertura) / 3) * 3, 'h-',
           (FLOOR(HOUR(data_abertura) / 3) + 1) * 3, 'h')   AS faixa,
    COUNT(*)                                                AS total
FROM chamados
WHERE data_abertura IS NOT NULL
GROUP BY faixa
ORDER BY faixa;