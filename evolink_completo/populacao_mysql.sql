-- =====================================================================
-- EvoLink - População do banco (dados de exemplo)
-- Rode DEPOIS do schema_mysql.sql. Gerado a partir do dados.py de exemplo:
--   * login de teste do usuário:  maria   | 1234  (e joao, ana, pedro, carla, bruno)
--   * login de teste do técnico:  carlos  | 1234  (e marina)
--   * as senhas ficam guardadas como hash SHA-256 (campo senha_hash)
--   * as datas dos chamados são relativas a NOW(): sempre parecem recentes
-- =====================================================================
USE evolink;
SET NAMES utf8mb4;

-- ---------------------------------------------------------------------
-- tecnicos
-- ---------------------------------------------------------------------
INSERT INTO tecnicos (id_tecnico, nome, senha_hash) VALUES
    (1, 'carlos', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4'),
    (2, 'marina', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4');

-- ---------------------------------------------------------------------
-- clientes e setores
-- ---------------------------------------------------------------------
INSERT INTO clientes (id_cliente, nome, telefone, email, endereco) VALUES
    (1, 'Clínica Vida Plena', '(91) 3222-1100', 'contato@vidaplena.com', 'Av. Nazaré, 450 - Belém'),
    (2, 'Escritório Lima & Souza', '(91) 3244-8800', 'adm@limasouza.com', 'Rua dos Mundurucus, 120 - Belém'),
    (3, 'Mercado Bom Preço', '(91) 3255-4300', 'gerencia@bompreco.com', 'Tv. Padre Eutíquio, 800 - Belém');

INSERT INTO setores (id_setor, nome, id_cliente) VALUES
    (1, 'Recepção', 1),
    (2, 'Atendimento', 1),
    (3, 'Financeiro', 1),
    (4, 'Financeiro', 2),
    (5, 'Jurídico', 2),
    (6, 'Administrativo', 2),
    (7, 'Caixa', 3),
    (8, 'Estoque', 3);

-- ---------------------------------------------------------------------
-- usuarios e computadores
-- ---------------------------------------------------------------------
INSERT INTO usuarios (id_usuario, nome, telefone, email, login, senha_hash, id_cliente, id_setor) VALUES
    (1, 'Maria Souza', '(91) 98663-3471', 'maria@exemplo.com', 'maria', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 2, 4),
    (2, 'João Pereira', '(91) 98808-1791', 'joao@exemplo.com', 'joao', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 1, 1),
    (3, 'Ana Ribeiro', '(91) 98148-9779', 'ana@exemplo.com', 'ana', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 1, 2),
    (4, 'Pedro Alves', '(91) 98192-6991', 'pedro@exemplo.com', 'pedro', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 2, 5),
    (5, 'Carla Mendes', '(91) 99193-1950', 'carla@exemplo.com', 'carla', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 3, 7),
    (6, 'Bruno Costa', '(91) 99863-9313', 'bruno@exemplo.com', 'bruno', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 3, 8);

INSERT INTO computadores (id_computador, marca, modelo, sistema_operacional, tipo, ip, id_usuario) VALUES
    (1, 'Dell', 'Inspiron 15', 'Windows 11', 'Notebook', '192.168.0.23', 1),
    (2, 'HP', 'ProDesk 400', 'Windows 10', 'Desktop', '192.168.0.31', 2),
    (3, 'Lenovo', 'IdeaPad 3', 'Windows 11', 'Notebook', '192.168.0.32', 3),
    (4, 'Acer', 'Aspire 5', 'Windows 10', 'Notebook', '192.168.0.41', 4),
    (5, 'Positivo', 'Master D3400', 'Windows 10', 'Desktop', '192.168.0.51', 5),
    (6, 'Dell', 'OptiPlex 3080', 'Windows 11', 'Desktop', '192.168.0.52', 6);

-- ---------------------------------------------------------------------
-- pagamentos
-- ---------------------------------------------------------------------
INSERT INTO pagamentos (id_pagamento, preco_pago, tipo_pagamento, periodo_pagamento, recorrencia, desconto, id_cliente) VALUES
    (1, 450.00, 'Pix', 'Mensal', 'Sim', 0.00, 1),
    (2, 1200.00, 'Boleto', 'Trimestral', 'Sim', 10.00, 1),
    (3, 4200.00, 'Cartão de crédito', 'Anual', 'Não', 15.00, 2),
    (4, 390.00, 'Pix', 'Mensal', 'Sim', 0.00, 2),
    (5, 980.00, 'Transferência', 'Trimestral', 'Sim', 5.00, 3),
    (6, 350.00, 'Pix', 'Mensal', 'Sim', 0.00, 3);

-- ---------------------------------------------------------------------
-- causas (os 20 problemas + a causa 99 'Outra causa')
-- ---------------------------------------------------------------------
INSERT INTO causas (id_causa, nome, categoria, urgencia, atencao, dicas) VALUES
    (1, 'O computador não liga', 'Energia', 'Alta', 'Se sentir cheiro de queimado, ouvir estalos ou ver faísca, tire da tomada na hora e não tente ligar de novo.', 'Use filtro de linha com proteção contra surtos de energia.
Não fique ligando e desligando várias vezes seguidas para "fazer pegar".'),
    (2, 'O computador desliga sozinho', 'Energia', 'Alta', 'Se o notebook estiver com a base estufada (bateria inchada) ou muito quente, pare de usar e avise o técnico.', 'Limpeza interna uma vez por ano evita a maioria dos desligamentos por calor.
Evite usar o computador em locais abafados ou com luz do sol direta.'),
    (3, 'Tela azul ou reinício repentino', 'Desempenho', 'Média', 'Se a tela azul aparecer toda hora e o computador nem chegar a ligar, desligue e não insista: abra um chamado.', 'Mantenha o Windows e os programas sempre atualizados.
Não instale programas de origem desconhecida.'),
    (4, 'O computador está muito lento', 'Desempenho', 'Média', 'Não baixe "programas de limpeza" ou "aceleradores de PC" da internet: muitos são golpes ou instalam vírus.', 'Reinicie o computador pelo menos uma vez por semana.
Mantenha poucas abas abertas no navegador.'),
    (5, 'Programas travando ou congelando', 'Desempenho', 'Média', 'Não force o desligamento do computador por um programa travado, pois você pode perder arquivos não salvos.', 'Ative o salvamento automático dos programas que permitirem.
Evite abrir muitos programas pesados ao mesmo tempo.'),
    (6, 'Sem conexão com a internet', 'Rede', 'Baixa', 'Não mexa nos cabos ou nas configurações do roteador se não for o responsável por ele.', 'Fique perto do roteador quando o sinal estiver fraco.
Não conecte em redes Wi-Fi desconhecidas ou sem senha.'),
    (7, 'Wi-Fi lento ou caindo toda hora', 'Rede', 'Baixa', 'Não use aplicativos que prometem "turbinar" o Wi-Fi: não funcionam e podem ser perigosos.', 'O roteador funciona melhor em lugar alto e aberto, longe de micro-ondas.
Reinicie o roteador uma vez por semana.'),
    (8, 'Sem imagem no monitor (tela preta)', 'Vídeo', 'Média', 'Não puxe o cabo de vídeo com força nem troque cabos com o computador ligado, se não tiver certeza do que está fazendo.', 'Deixe os cabos de vídeo sem dobras e fora de lugares de passagem.
Desligue o monitor ao sair para aumentar a vida útil dele.'),
    (9, 'Computador esquentando ou com barulho no ventilador', 'Energia', 'Média', 'Nunca sopre ar, passe pano molhado ou use aspirador dentro do computador. Isso pode causar danos.', 'Uma base com ventiladores ajuda notebooks que esquentam muito.
Faça limpeza interna pelo menos uma vez por ano.'),
    (10, 'A impressora não imprime', 'Periféricos', 'Baixa', 'Não puxe o papel preso com força nem com objetos pontiagudos: você pode danificar a impressora.', 'Use sempre o papel do tamanho e da qualidade indicados.
Anote o modelo da impressora: isso agiliza o atendimento.'),
    (11, 'Sem som no computador', 'Periféricos', 'Baixa', 'Nunca coloque o volume no máximo com o fone no ouvido ao testar: o som pode sair muito alto.', 'Cada fone Bluetooth precisa ser reconectado depois de usado em outro aparelho.
Evite puxar o cabo do fone pelo fio.'),
    (12, 'Teclado ou mouse não funciona', 'Periféricos', 'Baixa', 'Se o mouse não funciona, use o teclado: aperte Ctrl + Alt + Delete para acessar opções como reiniciar.', 'Não derrube líquidos sobre o teclado.
Tenha pilhas reserva para teclados e mouses sem fio.'),
    (13, 'Vírus, anúncios ou janelas estranhas aparecendo', 'Segurança', 'Média', 'Se alguém ligar ou mandar mensagem pedindo para você instalar algo ou passar senha, não faça. Avise o técnico.', 'Não baixe programas piratas ou de sites desconhecidos.
Desconfie de e-mails com anexos inesperados ou links suspeitos.'),
    (14, 'Esqueci a senha do computador', 'Segurança', 'Média', 'Nunca passe sua senha para ninguém por telefone, mensagem ou e-mail, nem para quem diz ser do suporte.', 'Use senhas longas, com letras, números e símbolos, mas que você consiga lembrar (por exemplo, uma frase).
Guarde suas senhas em um gerenciador seguro, e não em papel colado no monitor.'),
    (15, 'Disco cheio ou pouco espaço', 'Armazenamento', 'Média', 'Não apague pastas do sistema (Windows, Program Files, Users) nem arquivos que você não reconhece.', 'Mantenha pelo menos 15% do disco livre.
Faça uma limpeza dos Downloads uma vez por mês.'),
    (16, 'Um programa não abre ou fecha sozinho', 'Software', 'Baixa', 'Não baixe o programa de sites desconhecidos para "consertar" o problema.', 'Sempre feche os programas pelo botão Fechar, em vez de desligar o computador com eles abertos.
Anote mensagens de erro, pois elas agilizam o atendimento.'),
    (17, 'Arquivos demoram para abrir ou o HD faz barulho', 'Armazenamento', 'Alta', 'Se ouvir cliques estranhos, desligue o computador e não volte a usá-lo até falar com o técnico.', 'Faça cópia de segurança dos arquivos importantes toda semana.
Não mexa nem balance o computador de mesa enquanto ele estiver ligado.'),
    (18, 'Pen drive ou HD externo não é reconhecido', 'Armazenamento', 'Baixa', 'Se o Windows disser que é preciso formatar o disco, clique em Cancelar e não formate: seus arquivos podem ser recuperados.', 'Sempre use "Remover com segurança" (ícone na barra perto do relógio) antes de tirar o pen drive.
Não use pen drives desconhecidos: podem conter vírus.'),
    (19, 'E-mail não envia ou não recebe', 'Software', 'Baixa', 'Não abra anexos ou links de e-mails que você não esperava, mesmo que pareçam ser de colegas.', 'Envie arquivos grandes por um link da nuvem em vez de anexo.
Esvazie a Caixa de Spam e a Lixeira regularmente.'),
    (20, 'Atualização do Windows travada', 'Software', 'Média', 'Só force o desligamento depois de esperar bastante. Desligar no meio de uma atualização pode danificar o Windows.', 'Deixe as atualizações para o fim do expediente, com o notebook na tomada.
Mantenha pelo menos 20 GB livres no disco para atualizar sem problemas.'),
    (99, 'Outra causa (não listada)', 'Outros', 'Média', NULL, NULL);

-- ---------------------------------------------------------------------
-- solucoes (um registro por passo, na ordem)
-- ---------------------------------------------------------------------
INSERT INTO solucoes (id_solucao, passo_a_passo, ordem, id_causa) VALUES
    (1, 'Observe se há sinais de vida: alguma luz acende, o ventilador gira ou sai algum barulho ao apertar o botão de ligar? Anote o que viu, pois isso ajuda o técnico.', 1, 1),
    (2, 'Confira o cabo de energia: ele precisa estar bem encaixado no computador (ou no carregador, se for notebook) e na tomada. Empurre as duas pontas até o fim.', 2, 1),
    (3, 'Teste outra tomada, ligando direto na parede, sem filtro de linha ou extensão. Para saber se a tomada funciona, ligue nela um carregador de celular ou um abajur.', 3, 1),
    (4, 'Computador de mesa: olhe atrás do gabinete e veja se a chave da fonte está na posição I (ligada) e não na O (desligada).', 4, 1),
    (5, 'Notebook: tire o carregador, segure o botão de ligar por 30 segundos, solte, conecte o carregador de novo e tente ligar. Isso descarrega a energia que fica presa no aparelho.', 5, 1),
    (6, 'Desconecte tudo que for USB (impressora, pen drive, mouse extra) e o cabo do monitor, e tente ligar só com o cabo de energia.', 6, 1),
    (7, 'Se nada funcionou, não abra o computador nem fique insistindo. Abra um chamado e conte o que você observou no primeiro passo.', 7, 1),
    (8, 'Anote quando acontece: logo ao ligar, depois de um tempo de uso, ao abrir algum programa específico ou ao mexer no cabo.', 1, 2),
    (9, 'Salve seu trabalho com frequência até resolver (Ctrl + S) para não perder arquivos.', 2, 2),
    (10, 'Passe a mão perto das saídas de ar. Se o ar sair muito quente, o computador pode estar desligando para se proteger do calor.', 3, 2),
    (11, 'Deixe as entradas e saídas de ar livres e retire o notebook de cima de cama, sofá ou tapete. Use uma superfície dura e plana.', 4, 2),
    (12, 'Confira se o cabo de energia ou o carregador estão bem firmes e sem fios descascados. No notebook, veja se a bateria está carregando (ícone de raio).', 5, 2),
    (13, 'Teste outra tomada e retire adaptadores em T ou extensões muito longas.', 6, 2),
    (14, 'Se voltar a desligar, abra um chamado e informe o que você anotou no primeiro passo.', 7, 2),
    (15, 'Se a tela azul aparecer, tire uma foto com o celular ou anote o código de erro (ex.: CRITICAL_PROCESS_DIED ou MEMORY_MANAGEMENT). Esse código é a pista mais importante.', 1, 3),
    (16, 'Deixe o computador reiniciar sozinho. Não aperte o botão de energia, a menos que fique parado mais de 5 minutos.', 2, 3),
    (17, 'Depois que ligar, salve o que for importante e feche programas que você não esteja usando.', 3, 3),
    (18, 'Desconecte pen drives, HDs externos e outros aparelhos USB que foram colocados recentemente, pois um deles pode estar causando o erro.', 4, 3),
    (19, 'Abra Configurações > Windows Update > Verificar atualizações e instale o que estiver pendente. Reinicie depois.', 5, 3),
    (20, 'Pense no que mudou antes dos erros começarem: programa novo, atualização, aparelho novo. Se lembrar, anote.', 6, 3),
    (21, 'Se a tela azul voltar, abra um chamado com o código anotado e com a informação do passo anterior.', 7, 3),
    (22, 'Salve seu trabalho e reinicie o computador. Muitos computadores passam dias ligados e ficam lentos por isso.', 1, 4),
    (23, 'Feche programas e abas do navegador que você não está usando. Muitas abas abertas consomem bastante memória.', 2, 4),
    (24, 'Abra o Gerenciador de Tarefas (Ctrl + Shift + Esc), clique em Processos e ordene pela coluna Memória ou Disco. Veja qual programa está usando mais.', 3, 4),
    (25, 'Se um programa que você não está usando ocupa muito, clique nele com o direito e escolha Finalizar tarefa. Não finalize itens que tenham "Windows" ou "System" no nome.', 4, 4),
    (26, 'Em Configurações > Aplicativos > Inicialização, desative os programas que não precisam abrir junto com o Windows.', 5, 4),
    (27, 'Confira o espaço livre do disco em Este Computador. Se estiver quase cheio (barra vermelha), o computador fica lento: libere espaço.', 6, 4),
    (28, 'Se continuar lento mesmo depois disso, abra um chamado para o técnico avaliar memória e disco.', 7, 4),
    (29, 'Espere até 2 minutos, pois às vezes o programa só está processando algo pesado (a tela fica branca ou o mouse vira um círculo girando).', 1, 5),
    (30, 'Se não responder, abra o Gerenciador de Tarefas (Ctrl + Shift + Esc), clique no programa que travou e em Finalizar tarefa.', 2, 5),
    (31, 'Abra o programa de novo. O Word, o Excel e outros costumam oferecer recuperar o arquivo que estava aberto: aceite a recuperação.', 3, 5),
    (32, 'Veja se existe atualização para o programa (menu Ajuda > Verificar atualizações) e instale.', 4, 5),
    (33, 'Teste se trava só com um arquivo específico ou com qualquer arquivo. Se for só um arquivo, ele pode estar danificado.', 5, 5),
    (34, 'Reinicie o computador e abra somente esse programa, para ver se o travamento continua.', 6, 5),
    (35, 'Se continuar travando, abra um chamado informando o nome do programa e o que você estava fazendo.', 7, 5),
    (36, 'Veja o ícone de rede no canto da tela, perto do relógio. Um globo ou um X indica que não há conexão; um sinal de Wi-Fi indica que está conectado.', 1, 6),
    (37, 'Tente abrir dois sites diferentes (por exemplo, google.com e outro). Se só um não abre, o problema é no site e não na sua internet.', 2, 6),
    (38, 'Se usa Wi-Fi: clique no ícone de rede, desligue o Wi-Fi, espere 10 segundos e ligue de novo. Escolha a rede da empresa e conecte.', 3, 6),
    (39, 'Se usa cabo: confira se o cabo de rede está bem encaixado nas duas pontas e se a luzinha da entrada está acesa.', 4, 6),
    (40, 'Veja se outros colegas ou o seu celular na mesma rede também estão sem internet. Se todos estão sem, o problema é geral: avise o técnico.', 5, 6),
    (41, 'Reinicie o computador. Se puder, reinicie também o roteador: tire da tomada, espere 30 segundos e ligue de novo. Aguarde 2 minutos.', 6, 6),
    (42, 'Se continuar sem internet, abra um chamado e informe se os outros também estão sem conexão.', 7, 6),
    (43, 'Veja quantas barras de sinal aparecem no ícone do Wi-Fi. Com 1 ou 2 barras, a internet fica lenta e cai com frequência.', 1, 7),
    (44, 'Aproxime-se do roteador e teste de novo. Paredes, portas e armários enfraquecem o sinal.', 2, 7),
    (45, 'Pergunte se alguém está baixando arquivos grandes, assistindo a vídeos ou fazendo videochamadas, pois isso divide a velocidade da rede.', 3, 7),
    (46, 'Clique no ícone do Wi-Fi, escolha sua rede, clique com o direito em Esquecer e conecte de novo, digitando a senha.', 4, 7),
    (47, 'Se a rede tiver duas opções (por exemplo, nome e nome-5G), teste a outra. A 5G é mais rápida, mas alcança menos distância.', 5, 7),
    (48, 'Reinicie o roteador: tire da tomada por 30 segundos, ligue de novo e espere 2 minutos.', 6, 7),
    (49, 'Se o problema continuar, abra um chamado dizendo em quais horários ou lugares acontece.', 7, 7),
    (50, 'Veja se o computador está ligado (luzes acesas, ventilador funcionando). Se estiver desligado, o problema é outro: veja "O computador não liga".', 1, 8),
    (51, 'Veja se o monitor tem luzinha. Se estiver apagada, confira o cabo de energia do monitor e o botão de ligar dele.', 2, 8),
    (52, 'Se a luzinha estiver piscando ou mostrar "Sem sinal", o monitor não está recebendo imagem do computador.', 3, 8),
    (53, 'Confira o cabo de vídeo (HDMI, VGA ou DisplayPort): desconecte e conecte de novo nas duas pontas, com firmeza. Se tiver parafusos, aperte.', 4, 8),
    (54, 'Aperte qualquer tecla ou mexa o mouse. O computador pode estar apenas em modo de espera.', 5, 8),
    (55, 'Se o monitor tiver botão de fonte de entrada (Input ou Source), selecione a entrada em que o cabo está ligado (HDMI 1, HDMI 2, VGA...).', 6, 8),
    (56, 'Se puder, teste outro cabo ou outro monitor. Se continuar sem imagem, abra um chamado dizendo o que você testou.', 7, 8),
    (57, 'Salve seu trabalho e desligue o computador normalmente. Espere uns 10 a 15 minutos para ele esfriar.', 1, 9),
    (58, 'Olhe as saídas de ar (nas laterais ou atrás do notebook, atrás do gabinete) e veja se há poeira visível ou se estão bloqueadas.', 2, 9),
    (59, 'Retire o computador de cima de cama, sofá, tapete ou do colo. Use uma mesa dura e plana, de preferência com apoio que deixe passar ar por baixo.', 3, 9),
    (60, 'Em computador de mesa, deixe uns 10 cm livres atrás e dos lados do gabinete, longe da parede.', 4, 9),
    (61, 'Ligue de novo e ouça: o ventilador deve fazer um som constante e suave. Barulho forte, chiado ou batidas indicam problema.', 5, 9),
    (62, 'Feche programas pesados (jogos, vídeos, muitas abas), pois eles fazem o computador esquentar mais.', 6, 9),
    (63, 'Se o calor ou o barulho voltarem, abra um chamado: provavelmente é necessário fazer limpeza interna ou trocar o ventilador.', 7, 9),
    (64, 'Olhe a impressora: ela está ligada? Tem papel na bandeja? Há alguma luz vermelha ou mensagem de erro no visor?', 1, 10),
    (65, 'Se houver papel preso, abra as tampas e retire o papel com cuidado, puxando devagar e no sentido do caminho do papel.', 2, 10),
    (66, 'Confira a conexão: se for USB, veja se o cabo está firme; se for Wi-Fi, veja se a impressora está na mesma rede do computador.', 3, 10),
    (67, 'No computador, abra Configurações > Bluetooth e dispositivos > Impressoras e scanners e veja se a impressora aparece como Pronta. Se aparecer Offline, clique nela e escolha Abrir fila de impressão.', 4, 10),
    (68, 'Na fila de impressão, cancele os documentos que estão parados (menu Impressora > Cancelar todos os documentos).', 5, 10),
    (69, 'Desligue a impressora, espere 30 segundos e ligue de novo. Tente imprimir uma página de teste.', 6, 10),
    (70, 'Se não imprimir, abra um chamado informando o modelo da impressora e a mensagem de erro, se houver.', 7, 10),
    (71, 'Veja o ícone de som perto do relógio. Se tiver um X, o som está no mudo: clique nele e aumente o volume.', 1, 11),
    (72, 'Confira se o volume do programa também está alto (YouTube, Teams, Zoom etc. têm controles próprios de volume).', 2, 11),
    (73, 'Se usa caixas de som, veja se estão ligadas na tomada, com o botão de volume aberto e o cabo no encaixe verde do computador.', 3, 11),
    (74, 'Se usa fone de ouvido, tire e coloque de novo. Se for Bluetooth, confira se está carregado e conectado.', 4, 11),
    (75, 'Clique no ícone de som e escolha a seta ao lado do volume para selecionar o dispositivo de saída correto (alto-falantes, fone ou monitor).', 5, 11),
    (76, 'Teste o som em outro programa ou site para saber se o problema é geral ou só em um.', 6, 11),
    (77, 'Reinicie o computador. Se continuar sem som, abra um chamado.', 7, 11),
    (78, 'Se for sem fio, troque as pilhas ou carregue o aparelho. Veja se há um botão de liga/desliga embaixo do mouse ou do teclado.', 1, 12),
    (79, 'Em aparelhos sem fio, verifique se o receptor USB (pequeno pen drive) está bem encaixado. Tente outra porta USB.', 2, 12),
    (80, 'Se for com cabo, desconecte e conecte em outra porta USB do computador, de preferência uma atrás do gabinete.', 3, 12),
    (81, 'Olhe se a luz do mouse (embaixo) acende ou se as luzes do teclado (Caps Lock, Num Lock) respondem quando você as aperta.', 4, 12),
    (82, 'Se puder, teste o aparelho em outro computador. Se funcionar lá, o problema é no seu computador; se não, o aparelho está com defeito.', 5, 12),
    (83, 'Reinicie o computador com o aparelho já conectado.', 6, 12),
    (84, 'Se continuar sem funcionar, abra um chamado dizendo se o aparelho é com ou sem fio.', 7, 12),
    (85, 'Não clique em nada dentro das janelas que apareceram sozinhas, nem em Fechar, Cancelar ou Permitir. Feche pelo X da janela do navegador ou pelo Gerenciador de Tarefas (Ctrl + Shift + Esc).', 1, 13),
    (86, 'Desconecte da internet (desligue o Wi-Fi ou tire o cabo de rede) para evitar que algo mais seja baixado.', 2, 13),
    (87, 'Abra o antivírus e faça uma verificação completa (pode levar de 30 minutos a algumas horas). Se não tiver antivírus, use o Windows Security.', 3, 13),
    (88, 'Remova o que o antivírus encontrar, seguindo as instruções na tela.', 4, 13),
    (89, 'Em Configurações > Aplicativos > Aplicativos instalados, desinstale programas que você não reconhece ou que foram instalados recentemente sem você saber.', 5, 13),
    (90, 'No navegador, remova extensões desconhecidas (menu de três pontinhos > Extensões).', 6, 13),
    (91, 'Troque as senhas importantes (e-mail, banco, sistemas da empresa) usando outro aparelho, como o celular.', 7, 13),
    (92, 'Se as janelas continuarem aparecendo, abra um chamado.', 8, 13),
    (93, 'Respire e tente de novo com calma. Verifique se a tecla Caps Lock está ligada e se o teclado está no idioma certo (PT ou EN, no canto da tela).', 1, 14),
    (94, 'Clique no ícone do olho ao lado do campo de senha (se houver) para ver o que está digitando.', 2, 14),
    (95, 'Tente as senhas que você costuma usar no trabalho. Evite tentar mais de 4 ou 5 vezes seguidas, para não bloquear a conta.', 3, 14),
    (96, 'Se aparecer "Não lembro minha senha" ou "Esqueci minha senha" na tela de login, clique e siga as instruções. Se a conta for da Microsoft, você pode redefinir pelo celular em account.live.com/password/reset.', 4, 14),
    (97, 'Se for senha de algum sistema da empresa, procure a opção "Esqueci minha senha" na própria tela de login do sistema.', 5, 14),
    (98, 'Se não conseguir entrar de jeito nenhum, abra um chamado pedindo redefinição de senha.', 6, 14),
    (99, 'Abra Este Computador e veja o disco C:. Se a barra estiver vermelha, ele está quase cheio.', 1, 15),
    (100, 'Abra a Lixeira, confira se não há nada que você precise e esvazie (botão direito > Esvaziar Lixeira).', 2, 15),
    (101, 'Abra a pasta Downloads e apague instaladores e arquivos antigos que você não usa mais.', 3, 15),
    (102, 'No menu Iniciar, digite "Limpeza de Disco" ou "Liberador de Espaço", abra o programa, marque os itens e clique em OK.', 4, 15),
    (103, 'Em Configurações > Sistema > Armazenamento, veja o que ocupa mais espaço (aplicativos, fotos, vídeos) e remova o que não precisa.', 5, 15),
    (104, 'Mova fotos, vídeos e arquivos grandes que você quer guardar para um pen drive, HD externo ou nuvem. Depois de conferir que foram copiados, apague do computador.', 6, 15),
    (105, 'Se o espaço continuar acabando, abra um chamado: talvez seja necessário um disco maior.', 7, 15),
    (106, 'Aguarde um minuto depois de clicar para abrir: programas pesados demoram um pouco.', 1, 16),
    (107, 'Abra o Gerenciador de Tarefas (Ctrl + Shift + Esc) e veja se o programa já aparece em execução. Se aparecer sem janela, finalize a tarefa e abra de novo.', 2, 16),
    (108, 'Reinicie o computador e tente abrir o programa outra vez.', 3, 16),
    (109, 'Clique com o direito no ícone do programa e escolha Executar como administrador. Se pedir senha de administrador e você não tiver, pare aqui e abra um chamado.', 4, 16),
    (110, 'Veja se há uma mensagem de erro. Tire foto ou anote exatamente o que está escrito.', 5, 16),
    (111, 'Verifique se o programa tem atualização disponível ou se algum arquivo importante foi apagado ou movido recentemente.', 6, 16),
    (112, 'Abra um chamado informando o nome do programa e a mensagem de erro.', 7, 16),
    (113, 'Primeiro, proteja seus arquivos: copie agora os mais importantes para um pen drive, HD externo ou nuvem.', 1, 17),
    (114, 'Preste atenção no barulho: cliques repetidos, estalos ou um zumbido alto vindo do computador indicam que o disco pode estar falhando.', 2, 17),
    (115, 'Se o barulho for de cliques ou batidas, salve o que puder rapidamente e desligue o computador. Quanto mais ele funciona, maior o risco de perder dados.', 3, 17),
    (116, 'Se não houver barulho, veja o espaço livre em Este Computador (botão direito no disco C: > Propriedades).', 4, 17),
    (117, 'Reinicie o computador e observe se os arquivos ainda demoram para abrir ou se o computador congela.', 5, 17),
    (118, 'Não faça formatação nem tente "consertar" o disco por conta própria.', 6, 17),
    (119, 'Abra um chamado marcando que há risco de perda de dados, para o técnico verificar a saúde do disco com prioridade.', 7, 17),
    (120, 'Retire o pen drive com cuidado e conecte de novo, desta vez em outra porta USB do computador.', 1, 18),
    (121, 'Espere uns 10 segundos. Na primeira vez, o Windows pode levar um tempo para reconhecer.', 2, 18),
    (122, 'Abra Este Computador e veja se a unidade aparece (às vezes aparece sem nome, como "Disco Removível").', 3, 18),
    (123, 'Se o pen drive tiver luzinha, veja se ela acende. Se não acender em nenhuma porta, ele pode estar com defeito.', 4, 18),
    (124, 'Teste em outro computador. Se funcionar lá, o problema é na porta do seu computador.', 5, 18),
    (125, 'Se o Windows pedir para formatar, não aceite, pois isso apaga tudo que estiver no pen drive.', 6, 18),
    (126, 'Reinicie o computador com o pen drive desconectado e conecte depois. Se continuar sem aparecer, abra um chamado.', 7, 18),
    (127, 'Confira se há internet abrindo um site. Sem internet, o e-mail não funciona.', 1, 19),
    (128, 'Veja se a mensagem de erro diz algo sobre senha, caixa cheia ou servidor. Anote o que está escrito.', 2, 19),
    (129, 'Verifique se a caixa de e-mail está cheia: apague mensagens antigas e esvazie a Lixeira e o Spam.', 3, 19),
    (130, 'Abra a Caixa de Saída. Se houver mensagens paradas, verifique se o anexo é muito grande (acima de 20 MB costuma ser recusado) e tente enviar de novo com arquivo menor.', 4, 19),
    (131, 'Confira o endereço do destinatário: um erro de digitação (como .con em vez de .com) impede a entrega.', 5, 19),
    (132, 'Feche o programa de e-mail (ou o navegador) por completo e abra de novo. Se estiver pelo navegador, tente outro navegador.', 6, 19),
    (133, 'Se a senha do e-mail foi alterada recentemente, atualize no programa. Se continuar com erro, abra um chamado informando a mensagem exata.', 7, 19),
    (134, 'Não desligue nada ainda. Algumas atualizações demoram de 30 minutos a 1 hora, e a porcentagem pode ficar parada por muito tempo.', 1, 20),
    (135, 'Confira se o computador está ligado na tomada. Em notebooks, nunca deixe atualizar só na bateria.', 2, 20),
    (136, 'Se a tela mostra "Trabalhando nas atualizações" e há luz piscando no disco, ele ainda está trabalhando. Espere.', 3, 20),
    (137, 'Se passou mais de 1 hora e meia sem mudar e sem sinal de atividade, segure o botão de energia por 10 segundos para desligar.', 4, 20),
    (138, 'Espere 30 segundos e ligue de novo. O Windows costuma desfazer a atualização sozinho e voltar ao normal.', 5, 20),
    (139, 'Depois que ligar, abra Configurações > Windows Update e clique em Verificar atualizações. Se der erro, anote o código.', 6, 20),
    (140, 'Se travar novamente ou o computador não ligar direito, abra um chamado informando o código do erro.', 7, 20);

-- ---------------------------------------------------------------------
-- sintomas
-- ---------------------------------------------------------------------
INSERT INTO sintomas (id_sintoma, descricao_sintoma, id_causa) VALUES
    (1, 'Aperto o botão de ligar e nada acontece', 1),
    (2, 'Nenhuma luz acende e o ventilador não gira', 1),
    (3, 'O computador liga por um instante e desliga logo em seguida', 1),
    (4, 'O computador desliga sozinho, sem aviso', 2),
    (5, 'Desliga depois de um tempo ligado ou quando esquenta', 2),
    (6, 'A tela apaga e o computador desliga durante o uso', 2),
    (7, 'Aparece uma tela azul com uma carinha triste', 3),
    (8, 'O computador reinicia sozinho, de repente', 3),
    (9, 'Aparece uma mensagem de erro e o computador trava antes de reiniciar', 3),
    (10, 'Tudo demora muito para abrir', 4),
    (11, 'O computador demora para ligar', 4),
    (12, 'O mouse trava e as janelas respondem devagar', 4),
    (13, 'O programa congela e aparece "Não respondendo"', 5),
    (14, 'Preciso fechar o programa à força', 5),
    (15, 'O programa trava sempre no mesmo momento', 5),
    (16, 'Aparece "Sem acesso à internet"', 6),
    (17, 'As páginas não abrem no navegador', 6),
    (18, 'O ícone de rede mostra um aviso ou um X', 6),
    (19, 'O Wi-Fi cai toda hora', 7),
    (20, 'A internet fica lenta, principalmente longe do roteador', 7),
    (21, 'Os vídeos ficam travando', 7),
    (22, 'O monitor mostra uma tela preta', 8),
    (23, 'Aparece "Sem sinal" no monitor', 8),
    (24, 'O computador liga, mas não aparece imagem', 8),
    (25, 'O computador está muito quente', 9),
    (26, 'O ventilador faz muito barulho', 9),
    (27, 'O computador fica lento e esquenta junto', 9),
    (28, 'Mando imprimir e nada sai', 10),
    (29, 'A impressora aparece como offline', 10),
    (30, 'O documento fica parado na fila de impressão', 10),
    (31, 'Não sai som nas caixas ou no fone', 11),
    (32, 'O ícone de som aparece com um X ou no mudo', 11),
    (33, 'O som funciona em um programa e em outro não', 11),
    (34, 'O teclado não digita nada', 12),
    (35, 'O mouse não mexe o cursor', 12),
    (36, 'Algumas teclas não funcionam', 12),
    (37, 'Aparecem anúncios e janelas que eu não pedi', 13),
    (38, 'A página inicial do navegador mudou sozinha', 13),
    (39, 'Apareceram programas desconhecidos no computador', 13),
    (40, 'Não lembro a senha para entrar no Windows', 14),
    (41, 'A senha digitada aparece como incorreta', 14),
    (42, 'Estou bloqueado fora da minha conta', 14),
    (43, 'Aparece aviso de pouco espaço em disco', 15),
    (44, 'A barra do disco C: está vermelha', 15),
    (45, 'Não consigo salvar ou instalar mais nada', 15),
    (46, 'O programa não abre quando clico', 16),
    (47, 'O programa abre e fecha sozinho logo em seguida', 16),
    (48, 'Aparece uma mensagem de erro ao abrir o programa', 16),
    (49, 'Os arquivos demoram muito para abrir', 17),
    (50, 'O HD faz barulho de clique ou de arranhado', 17),
    (51, 'O computador trava ao acessar pastas', 17),
    (52, 'O pen drive não aparece no computador', 18),
    (53, 'O HD externo não é reconhecido', 18),
    (54, 'Aparece uma mensagem pedindo para formatar o disco', 18),
    (55, 'O e-mail não envia as mensagens', 19),
    (56, 'Não chegam e-mails novos', 19),
    (57, 'Aparece erro de senha ou de conexão no programa de e-mail', 19),
    (58, 'A atualização do Windows fica parada em uma porcentagem', 20),
    (59, 'O computador passa horas em "Atualizando"', 20),
    (60, 'A atualização falha e tenta de novo sem parar', 20);

-- ---------------------------------------------------------------------
-- diagnosticos
-- ---------------------------------------------------------------------
INSERT INTO diagnosticos (id_diagnostico, texto_digitado, resolvido, data_hora, id_usuario, id_computador, id_causa) VALUES
    (1, 'Um programa não abre ou fecha sozinho', 0, DATE_SUB(NOW(), INTERVAL 115837 MINUTE), 4, 4, 16),
    (2, 'Tela azul ou reinício repentino', 0, DATE_SUB(NOW(), INTERVAL 113971 MINUTE), 1, 1, 3),
    (3, 'Sem conexão com a internet', 0, DATE_SUB(NOW(), INTERVAL 110947 MINUTE), 2, 2, 6),
    (4, 'Sem som no computador', 0, DATE_SUB(NOW(), INTERVAL 106984 MINUTE), 3, 3, 11),
    (5, 'Wi-Fi lento ou caindo toda hora', 0, DATE_SUB(NOW(), INTERVAL 105732 MINUTE), 1, 1, 7),
    (6, 'Sem imagem no monitor (tela preta)', 0, DATE_SUB(NOW(), INTERVAL 105395 MINUTE), 5, 5, 8),
    (7, 'Arquivos demoram para abrir ou o HD faz barulho', 0, DATE_SUB(NOW(), INTERVAL 103754 MINUTE), 4, 4, 17),
    (8, 'O computador não liga', 0, DATE_SUB(NOW(), INTERVAL 98329 MINUTE), 4, 4, 1),
    (9, 'O computador não liga', 0, DATE_SUB(NOW(), INTERVAL 93970 MINUTE), 5, 5, 1),
    (10, 'Wi-Fi lento ou caindo toda hora', 0, DATE_SUB(NOW(), INTERVAL 89642 MINUTE), 2, 2, 7),
    (11, 'A impressora não imprime', 0, DATE_SUB(NOW(), INTERVAL 83839 MINUTE), 2, 2, 10),
    (12, 'Wi-Fi lento ou caindo toda hora', 0, DATE_SUB(NOW(), INTERVAL 82365 MINUTE), 4, 4, 7),
    (13, 'O computador não liga', 0, DATE_SUB(NOW(), INTERVAL 79564 MINUTE), 5, 5, 1),
    (14, 'O computador está muito lento', 0, DATE_SUB(NOW(), INTERVAL 77812 MINUTE), 5, 5, 4),
    (15, 'Sem imagem no monitor (tela preta)', 0, DATE_SUB(NOW(), INTERVAL 72014 MINUTE), 5, 5, 8),
    (16, 'Vírus, anúncios ou janelas estranhas aparecendo', 0, DATE_SUB(NOW(), INTERVAL 67775 MINUTE), 4, 4, 13),
    (17, 'Sem conexão com a internet', 0, DATE_SUB(NOW(), INTERVAL 63931 MINUTE), 3, 3, 6),
    (18, 'Tela azul ou reinício repentino', 0, DATE_SUB(NOW(), INTERVAL 62358 MINUTE), 1, 1, 3),
    (19, 'O computador está muito lento', 0, DATE_SUB(NOW(), INTERVAL 62099 MINUTE), 6, 6, 4),
    (20, 'Um programa não abre ou fecha sozinho', 0, DATE_SUB(NOW(), INTERVAL 58057 MINUTE), 4, 4, 16),
    (21, 'Vírus, anúncios ou janelas estranhas aparecendo', 0, DATE_SUB(NOW(), INTERVAL 57944 MINUTE), 4, 4, 13),
    (22, 'Computador esquentando ou com barulho no ventilador', 0, DATE_SUB(NOW(), INTERVAL 56796 MINUTE), 2, 2, 9),
    (23, 'Pen drive ou HD externo não é reconhecido', 0, DATE_SUB(NOW(), INTERVAL 55231 MINUTE), 6, 6, 18),
    (24, 'Atualização do Windows travada', 0, DATE_SUB(NOW(), INTERVAL 44804 MINUTE), 4, 4, 20),
    (25, 'O computador está muito lento', 0, DATE_SUB(NOW(), INTERVAL 44736 MINUTE), 5, 5, 4),
    (26, 'Sem imagem no monitor (tela preta)', 0, DATE_SUB(NOW(), INTERVAL 43295 MINUTE), 6, 6, 8),
    (27, 'Wi-Fi lento ou caindo toda hora', 0, DATE_SUB(NOW(), INTERVAL 38885 MINUTE), 5, 5, 7),
    (28, 'O computador desliga sozinho', 0, DATE_SUB(NOW(), INTERVAL 33217 MINUTE), 2, 2, 2),
    (29, 'Um programa não abre ou fecha sozinho', 0, DATE_SUB(NOW(), INTERVAL 26407 MINUTE), 1, 1, 16),
    (30, 'O computador está muito lento', 0, DATE_SUB(NOW(), INTERVAL 24746 MINUTE), 2, 2, 4),
    (31, 'O computador está muito lento', 0, DATE_SUB(NOW(), INTERVAL 16110 MINUTE), 4, 4, 4),
    (32, 'Pen drive ou HD externo não é reconhecido', 0, DATE_SUB(NOW(), INTERVAL 13476 MINUTE), 5, 5, 18),
    (33, 'Arquivos demoram para abrir ou o HD faz barulho', 0, DATE_SUB(NOW(), INTERVAL 12063 MINUTE), 5, 5, 17),
    (34, 'O computador desliga sozinho', 0, DATE_SUB(NOW(), INTERVAL 11566 MINUTE), 4, 4, 2),
    (35, 'O computador está muito lento', 0, DATE_SUB(NOW(), INTERVAL 10657 MINUTE), 4, 4, 4),
    (36, 'O computador está muito lento', 0, DATE_SUB(NOW(), INTERVAL 7734 MINUTE), 6, 6, 4),
    (37, 'Pen drive ou HD externo não é reconhecido', 1, DATE_SUB(NOW(), INTERVAL 66360 MINUTE), 2, 2, 18),
    (38, 'Um programa não abre ou fecha sozinho', 1, DATE_SUB(NOW(), INTERVAL 85140 MINUTE), 3, 3, 16),
    (39, 'Pen drive ou HD externo não é reconhecido', 1, DATE_SUB(NOW(), INTERVAL 72420 MINUTE), 6, 6, 18),
    (40, 'Atualização do Windows travada', 1, DATE_SUB(NOW(), INTERVAL 40440 MINUTE), 2, 2, 20),
    (41, 'Sem conexão com a internet', 1, DATE_SUB(NOW(), INTERVAL 93960 MINUTE), 6, 6, 6),
    (42, 'Sem conexão com a internet', 1, DATE_SUB(NOW(), INTERVAL 65100 MINUTE), 3, 3, 6),
    (43, 'Vírus, anúncios ou janelas estranhas aparecendo', 1, DATE_SUB(NOW(), INTERVAL 3180 MINUTE), 1, 1, 13),
    (44, 'Sem conexão com a internet', 1, DATE_SUB(NOW(), INTERVAL 3240 MINUTE), 5, 5, 6),
    (45, 'Wi-Fi lento ou caindo toda hora', 1, DATE_SUB(NOW(), INTERVAL 53760 MINUTE), 3, 3, 7),
    (46, 'O computador não liga', 1, DATE_SUB(NOW(), INTERVAL 41820 MINUTE), 1, 1, 1),
    (47, 'O computador está muito lento', 1, DATE_SUB(NOW(), INTERVAL 7320 MINUTE), 1, 1, 4),
    (48, 'Vírus, anúncios ou janelas estranhas aparecendo', 1, DATE_SUB(NOW(), INTERVAL 78360 MINUTE), 3, 3, 13),
    (49, 'Sem conexão com a internet', 1, DATE_SUB(NOW(), INTERVAL 98400 MINUTE), 3, 3, 6),
    (50, 'Wi-Fi lento ou caindo toda hora', 1, DATE_SUB(NOW(), INTERVAL 59100 MINUTE), 5, 5, 7),
    (51, 'O computador não liga', 1, DATE_SUB(NOW(), INTERVAL 33480 MINUTE), 3, 3, 1),
    (52, 'O computador está muito lento', 1, DATE_SUB(NOW(), INTERVAL 3480 MINUTE), 1, 1, 4),
    (53, 'Disco cheio ou pouco espaço', 1, DATE_SUB(NOW(), INTERVAL 14940 MINUTE), 1, 1, 15),
    (54, 'O computador não liga', 1, DATE_SUB(NOW(), INTERVAL 22020 MINUTE), 2, 2, 1),
    (55, 'O computador está muito lento', 1, DATE_SUB(NOW(), INTERVAL 101160 MINUTE), 1, 1, 4),
    (56, 'A impressora não imprime', 1, DATE_SUB(NOW(), INTERVAL 7680 MINUTE), 3, 3, 10),
    (57, 'Tela azul ou reinício repentino', 1, DATE_SUB(NOW(), INTERVAL 20280 MINUTE), 6, 6, 3),
    (58, 'O computador não liga', 1, DATE_SUB(NOW(), INTERVAL 36240 MINUTE), 3, 3, 1),
    (59, 'O computador está muito lento', 1, DATE_SUB(NOW(), INTERVAL 37680 MINUTE), 6, 6, 4),
    (60, 'Wi-Fi lento ou caindo toda hora', 1, DATE_SUB(NOW(), INTERVAL 31920 MINUTE), 4, 4, 7),
    (61, 'Disco cheio ou pouco espaço', 1, DATE_SUB(NOW(), INTERVAL 46080 MINUTE), 3, 3, 15),
    (62, 'O computador não liga', 1, DATE_SUB(NOW(), INTERVAL 92640 MINUTE), 1, 1, 1),
    (63, 'Wi-Fi lento ou caindo toda hora', 1, DATE_SUB(NOW(), INTERVAL 45060 MINUTE), 2, 2, 7),
    (64, 'A impressora não imprime', 1, DATE_SUB(NOW(), INTERVAL 79800 MINUTE), 1, 1, 10),
    (65, 'Sem imagem no monitor (tela preta)', 1, DATE_SUB(NOW(), INTERVAL 72480 MINUTE), 4, 4, 8),
    (66, 'Sem som no computador', 1, DATE_SUB(NOW(), INTERVAL 42060 MINUTE), 3, 3, 11);

-- ---------------------------------------------------------------------
-- chamados
-- ---------------------------------------------------------------------
INSERT INTO chamados (id_chamado, descricao, urgencia_ia, urgencia_final, situacao_chamado, data_abertura, data_fechamento, id_diagnostico, id_computador, id_tecnico, id_causa, id_causa_real) VALUES
    (1, 'Um programa não abre ou fecha sozinho', 'Baixa', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 115837 MINUTE), DATE_SUB(NOW(), INTERVAL 114447 MINUTE), 1, 4, 2, 16, 16),
    (2, 'Tela azul ou reinício repentino', 'Média', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 113971 MINUTE), DATE_SUB(NOW(), INTERVAL 112386 MINUTE), 2, 1, 1, 3, 17),
    (3, 'Sem conexão com a internet', 'Baixa', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 110947 MINUTE), DATE_SUB(NOW(), INTERVAL 107740 MINUTE), 3, 2, 2, 6, 10),
    (4, 'Sem som no computador', 'Baixa', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 106984 MINUTE), DATE_SUB(NOW(), INTERVAL 106613 MINUTE), 4, 3, 1, 11, 11),
    (5, 'Wi-Fi lento ou caindo toda hora', 'Baixa', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 105732 MINUTE), DATE_SUB(NOW(), INTERVAL 105663 MINUTE), 5, 1, 2, 7, 7),
    (6, 'Sem imagem no monitor (tela preta)', 'Média', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 105395 MINUTE), DATE_SUB(NOW(), INTERVAL 103376 MINUTE), 6, 5, 1, 8, 8),
    (7, 'Arquivos demoram para abrir ou o HD faz barulho', 'Alta', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 103754 MINUTE), DATE_SUB(NOW(), INTERVAL 100599 MINUTE), 7, 4, 2, 17, 17),
    (8, 'O computador não liga', 'Alta', 'Baixa', 'Resolvido', DATE_SUB(NOW(), INTERVAL 98329 MINUTE), DATE_SUB(NOW(), INTERVAL 97461 MINUTE), 8, 4, 2, 1, 1),
    (9, 'O computador não liga', 'Alta', NULL, 'Aberto', DATE_SUB(NOW(), INTERVAL 93970 MINUTE), NULL, 9, 5, NULL, 1, NULL),
    (10, 'Wi-Fi lento ou caindo toda hora', 'Baixa', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 89642 MINUTE), DATE_SUB(NOW(), INTERVAL 89287 MINUTE), 10, 2, 2, 7, 7),
    (11, 'A impressora não imprime', 'Baixa', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 83839 MINUTE), DATE_SUB(NOW(), INTERVAL 81972 MINUTE), 11, 2, 2, 10, 10),
    (12, 'Wi-Fi lento ou caindo toda hora', 'Baixa', 'Alta', 'Resolvido', DATE_SUB(NOW(), INTERVAL 82365 MINUTE), DATE_SUB(NOW(), INTERVAL 79469 MINUTE), 12, 4, 1, 7, 7),
    (13, 'O computador não liga', 'Alta', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 79564 MINUTE), DATE_SUB(NOW(), INTERVAL 78920 MINUTE), 13, 5, 1, 1, 1),
    (14, 'O computador está muito lento', 'Média', 'Alta', 'Resolvido', DATE_SUB(NOW(), INTERVAL 77812 MINUTE), DATE_SUB(NOW(), INTERVAL 75749 MINUTE), 14, 5, 1, 4, 13),
    (15, 'Sem imagem no monitor (tela preta)', 'Média', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 72014 MINUTE), DATE_SUB(NOW(), INTERVAL 69563 MINUTE), 15, 5, 1, 8, 7),
    (16, 'Vírus, anúncios ou janelas estranhas aparecendo', 'Média', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 67775 MINUTE), DATE_SUB(NOW(), INTERVAL 66349 MINUTE), 16, 4, 1, 13, 13),
    (17, 'Sem conexão com a internet', 'Baixa', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 63931 MINUTE), DATE_SUB(NOW(), INTERVAL 62523 MINUTE), 17, 3, 2, 6, 13),
    (18, 'Tela azul ou reinício repentino', 'Média', 'Baixa', 'Resolvido', DATE_SUB(NOW(), INTERVAL 62358 MINUTE), DATE_SUB(NOW(), INTERVAL 60459 MINUTE), 18, 1, 2, 3, 1),
    (19, 'O computador está muito lento', 'Média', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 62099 MINUTE), DATE_SUB(NOW(), INTERVAL 61561 MINUTE), 19, 6, 1, 4, 4),
    (20, 'Um programa não abre ou fecha sozinho', 'Baixa', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 58057 MINUTE), DATE_SUB(NOW(), INTERVAL 57646 MINUTE), 20, 4, 2, 16, 13),
    (21, 'Vírus, anúncios ou janelas estranhas aparecendo', 'Média', 'Baixa', 'Em atendimento', DATE_SUB(NOW(), INTERVAL 57944 MINUTE), NULL, 21, 4, 1, 13, NULL),
    (22, 'Computador esquentando ou com barulho no ventilador', 'Média', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 56796 MINUTE), DATE_SUB(NOW(), INTERVAL 54344 MINUTE), 22, 2, 2, 9, 9),
    (23, 'Pen drive ou HD externo não é reconhecido', 'Baixa', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 55231 MINUTE), DATE_SUB(NOW(), INTERVAL 55111 MINUTE), 23, 6, 1, 18, 4),
    (24, 'Atualização do Windows travada', 'Média', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 44804 MINUTE), DATE_SUB(NOW(), INTERVAL 44668 MINUTE), 24, 4, 1, 20, 20),
    (25, 'O computador está muito lento', 'Média', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 44736 MINUTE), DATE_SUB(NOW(), INTERVAL 44438 MINUTE), 25, 5, 2, 4, 4),
    (26, 'Sem imagem no monitor (tela preta)', 'Média', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 43295 MINUTE), DATE_SUB(NOW(), INTERVAL 39699 MINUTE), 26, 6, 1, 8, 8),
    (27, 'Wi-Fi lento ou caindo toda hora', 'Baixa', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 38885 MINUTE), DATE_SUB(NOW(), INTERVAL 36545 MINUTE), 27, 5, 1, 7, 7),
    (28, 'O computador desliga sozinho', 'Alta', 'Baixa', 'Resolvido', DATE_SUB(NOW(), INTERVAL 33217 MINUTE), DATE_SUB(NOW(), INTERVAL 31914 MINUTE), 28, 2, 2, 2, 2),
    (29, 'Um programa não abre ou fecha sozinho', 'Baixa', NULL, 'Aberto', DATE_SUB(NOW(), INTERVAL 26407 MINUTE), NULL, 29, 1, NULL, 16, NULL),
    (30, 'O computador está muito lento', 'Média', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 24746 MINUTE), DATE_SUB(NOW(), INTERVAL 22585 MINUTE), 30, 2, 1, 4, 4),
    (31, 'O computador está muito lento', 'Média', NULL, 'Resolvido', DATE_SUB(NOW(), INTERVAL 16110 MINUTE), DATE_SUB(NOW(), INTERVAL 15286 MINUTE), 31, 4, 2, 4, 4),
    (32, 'Pen drive ou HD externo não é reconhecido', 'Baixa', NULL, 'Em atendimento', DATE_SUB(NOW(), INTERVAL 13476 MINUTE), NULL, 32, 5, 2, 18, NULL),
    (33, 'Arquivos demoram para abrir ou o HD faz barulho', 'Alta', NULL, 'Aberto', DATE_SUB(NOW(), INTERVAL 12063 MINUTE), NULL, 33, 5, NULL, 17, NULL),
    (34, 'O computador desliga sozinho', 'Alta', NULL, 'Aberto', DATE_SUB(NOW(), INTERVAL 11566 MINUTE), NULL, 34, 4, NULL, 2, NULL),
    (35, 'O computador está muito lento', 'Média', NULL, 'Em atendimento', DATE_SUB(NOW(), INTERVAL 10657 MINUTE), NULL, 35, 4, 1, 4, NULL),
    (36, 'O computador está muito lento', 'Média', NULL, 'Aberto', DATE_SUB(NOW(), INTERVAL 7734 MINUTE), NULL, 36, 6, NULL, 4, NULL);

-- ---------------------------------------------------------------------
-- notificacoes
-- ---------------------------------------------------------------------
INSERT INTO notificacoes (id_notificacao, mensagem, lida, data_hora, id_chamado) VALUES
    (1, 'Novo chamado #0022 - João Pereira (Média)', 1, DATE_SUB(NOW(), INTERVAL 56796 MINUTE), 22),
    (2, 'Novo chamado #0023 - Bruno Costa (Baixa)', 1, DATE_SUB(NOW(), INTERVAL 55231 MINUTE), 23),
    (3, 'Novo chamado #0024 - Pedro Alves (Média)', 1, DATE_SUB(NOW(), INTERVAL 44804 MINUTE), 24),
    (4, 'Novo chamado #0025 - Carla Mendes (Média)', 1, DATE_SUB(NOW(), INTERVAL 44736 MINUTE), 25),
    (5, 'Novo chamado #0026 - Bruno Costa (Média)', 1, DATE_SUB(NOW(), INTERVAL 43295 MINUTE), 26),
    (6, 'Novo chamado #0027 - Carla Mendes (Baixa)', 1, DATE_SUB(NOW(), INTERVAL 38885 MINUTE), 27),
    (7, 'Novo chamado #0028 - João Pereira (Baixa)', 1, DATE_SUB(NOW(), INTERVAL 33217 MINUTE), 28),
    (8, 'Novo chamado #0029 - Maria Souza (Baixa)', 0, DATE_SUB(NOW(), INTERVAL 26407 MINUTE), 29),
    (9, 'Novo chamado #0030 - João Pereira (Média)', 1, DATE_SUB(NOW(), INTERVAL 24746 MINUTE), 30),
    (10, 'Novo chamado #0031 - Pedro Alves (Média)', 1, DATE_SUB(NOW(), INTERVAL 16110 MINUTE), 31),
    (11, 'Novo chamado #0032 - Carla Mendes (Baixa)', 1, DATE_SUB(NOW(), INTERVAL 13476 MINUTE), 32),
    (12, 'Chamado URGENTE #0033 - Carla Mendes (Alta)', 0, DATE_SUB(NOW(), INTERVAL 12063 MINUTE), 33),
    (13, 'Chamado URGENTE #0034 - Pedro Alves (Alta)', 0, DATE_SUB(NOW(), INTERVAL 11566 MINUTE), 34),
    (14, 'Novo chamado #0035 - Pedro Alves (Média)', 1, DATE_SUB(NOW(), INTERVAL 10657 MINUTE), 35),
    (15, 'Novo chamado #0036 - Bruno Costa (Média)', 0, DATE_SUB(NOW(), INTERVAL 7734 MINUTE), 36);