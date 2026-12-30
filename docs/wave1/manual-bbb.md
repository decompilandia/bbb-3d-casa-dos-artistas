# Manual BBB3D — regras de gameplay extraídas

Fonte primária: `~/workspace/bbb-3d/installed/app/manual/` (HTML), páginas `intro.html`, `rules.html`, `character.html`, `play.html`, `menus.html`, `install.html`. Jogo: *Big Brother Brasil 3D On-line* (Brasoft/Green Land Studios, 2003).

## 1. Objetivo

Conquistar o prêmio de **R$ 500.000,00 (quinhentos mil reais)**. Os desafios envolvem convivência com os demais participantes, aceitação do público e tarefas cotidianas (limpeza, higiene, alimentação, entre outras). Com base nas ações do jogador, público e demais participantes avaliam e elaboram um conceito sobre ele. Quanto melhor relacionado com os participantes e mais bem visto pelo público, maiores as chances de conquistar o prêmio final. (Fonte: `intro.html`.)

## 2. Regras do jogo / ciclo semanal

12 participantes confinados 24 horas por dia em casa especialmente construída, sem comunicação com o mundo externo. (Fonte: `rules.html`.)

- **Toda quinta-feira**: prova para escolha do líder.
- **Todo domingo**: o líder e o resto do grupo escolhem os 2 indicados para o paredão; o público escolhe quem deixa a casa.
- **Toda terça-feira**: o público escolhe um dos dois indicados para deixar a casa.
- Assim, a cada semana um participante é nomeado líder e outro é excluído da convivência, até restarem apenas 3 integrantes, que participam da votação final do público.

## 3. Personagens (12 pré-definidos)

| Nome | Profissão | Idade |
|---|---|---|
| Caio | Professor Universitário | 38 |
| Cynthia | Veterinária | 28 |
| Karina | Auxiliar Administrativo | 22 |
| Ferreira | Militar Aposentado (Coronel) | 67 |
| Fábio | WebMaster | 22 |
| Bárbara | Comerciante | 27 |
| Patrícia | Enfermeira | 25 |
| Walkiria | Dona de Casa | 45 |
| Ricardo | Surfista Profissional | 34 |
| Juliana | Promotora de Vendas | 24 |
| Francisco | Arquiteto | 38 |
| Viktor | PM - Corpo de Bombeiros | 36 |

(Fonte: `character.html`.)

## 4. Traços de personagem (características)

Editáveis na tela de escolha de personagem (barras ajustáveis por setas ou arraste; existe limitação total — alterar uma barra afeta as outras). Também é possível alterar nome, idade e profissão (não afeta o boneco). (Fonte: `menus.html`, "Menu de Escolha de Personagem".)

- **Carisma** — quanto mais alto, melhor a aceitação geral.
- **Caráter** — quanto mais alto, melhor a aceitação do público. Nível baixo permite que algumas opções sejam acessadas mais facilmente.
- **Resistência** — quão rapidamente a personagem precisará descansar.
- **Libido** — facilidade de relacionar-se com o sexo oposto.
- **Higiene** — afeta o tempo que a personagem deve dedicar à limpeza pessoal; nível mais alto significa que consegue ficar mais tempo sem precisar se higienizar.
- **Ânimo** — motivação para efetuar várias tarefas.

## 5. Estados (barras de status)

Acessíveis pelo "Botão de Estados" na interface. (Fonte: `play.html`, "Dicas / Descrição das barras".)

- **Popularidade** — quanto os espectadores gostam da personagem.
- **Aceitação** — média social diante das outras personagens.
- **Motivação** — níveis variados determinam as ações possíveis.
- **Energia** — fadiga.
- **Fome** — se baixar a zero, perde energia.
- **Higiene** — influência no relacionamento.

## 6. Interação social

Controlada pelo mouse (clique esquerdo sobre personagem/objeto abre menu de opções conforme o alvo). (Fonte: `play.html`, "Ações".)

### Com personagens
- Conversar
- Xingar
- Contar Piada
- Elogiar
- Fazer Complô
- Dançar
- Paquerar
- Beijar
- Ir para o Edredon
- Terminar o Namoro

### Com objetos / casa
- Ir ao Banheiro
- Tomar Banho
- Cozinhar (individual ou para o grupo)
- Fazer Churrasco (individual ou para o grupo)
- Lavar Pratos (individual ou para o grupo)
- Lavar Roupas (individual ou para o grupo)
- Comer
- Varrer (aparecerão sujeiras na casa)
- Sentar
- Descansar
- Dormir
- Fazer Ginástica
- Nadar
- Relaxar no Ofurô

### Relacionamentos
Botão de Relacionamentos mostra barras do relacionamento pessoal com cada personagem presente, abaixo das fotos; passando o cursor sobre as fotos aparece o apelido. Ter bom relacionamento é importante porque as personagens podem escolher o jogador para o paredão. (Fonte: `play.html`.)

## 7. Provas (minigames)

Usadas para escolha do líder e outras disputas. (Fonte: `play.html`, "Provas".)

- **Tiro ao pato** — acertar quantos patos puder o quanto antes.
- **Adivinhar Número** — 4 chances de adivinhar um número com base em dicas, o quanto antes.
- **Matemática** — responder o máximo de contas simples antes do tempo se esgotar.
- **Quebra-Cabeças** — figura embaralhada em 12 pedaços; vence quem montar primeiro.
- **Forca** — palavra com até 20 letras.
- **Memória** — encontrar os pares corretos em tempo determinado.

## 8. Controles

- Mouse controla movimento das personagens, ações e interações com objetos/personagens; clique esquerdo abre menu contextual conforme o objeto sob o cursor. (Fonte: `play.html`.)
- **Tecla F2** — altera o modo de movimentação de câmera. Existem 3 modos diferentes de movimentação de câmera (configurável também em Opções). (Fonte: `play.html` e `menus.html`.)
- Câmera controlada pelo mouse: os quatro lados da tela (esquerdo, direito, superior, inferior) são sensíveis; mover o mouse nessas áreas move/gira a câmera. (Fonte: `play.html`.)
- Chat: digitar na caixa de texto e pressionar **Enter** para enviar. (Fonte: `play.html`.)

## 9. Interface

Dividida em duas partes. (Fonte: `play.html`, "Interface".)

- **Janela de Chat** (canto superior direito): caixa azul para trocar mensagens; clicar na caixa menor, digitar e Enter.
- **Janela de interface com o usuário** (canto inferior esquerdo): informações do jogo. À esquerda: relógio com hora, dia da semana e dias na casa; abaixo, barra do momento do dia entre sol e lua. Fechar janela aberta: botão em forma de X.
- Três botões à direita:
  - **Botão de Estados** — janela de estados da personagem.
  - **Botão de Relacionamentos** — janela de relacionamentos.
  - **Botão de Configurações** — janela de configurações (velocidade do jogo; em single player o jogador altera; em multiplayer apenas o hospedeiro; administrador pode banir/expulsar via botão "Administrar"). Também contém: botão de acesso ao menu de opções, "Sair da Casa" e "Sair do Jogo".

## 10. Multiplayer / LAN / online

(Fonte: `menus.html`.)

### Menu principal
5 botões: **Jogar**, **Jogar On-line**, **Opções**, **Créditos**, **Sair**.

### Jogar (single player)
Lista de partidas anteriores (tempo de jogo e nome do jogo salvo); escolher e continuar contra o computador ou item vazio para nova partida; "Jogar", "Apagar" (excluir partida selecionada), "Voltar".

### Jogar On-line
Tela com opções **Rede Local** e **Internet** (além de Voltar).

### Rede Local
- **Hospedar**: criar jogo na rede local. Campos: Nome do Servidor (obrigatório), Senha (opcional), quantidade de jogadores (incluindo o host), local/país. Botões OK/Cancelar.
- **Participar**: menu de seleção de servidores. Busca automática; informações: nome, ping, número de jogadores, máximo, local, senha (ícone de cadeado se houver senha). Botões: Parar, Renovar Lista, Renovar Servidores, Entrar no Jogo, Voltar. Barra de progresso; durante recebimento de dados os botões Renovar Lista, Renovar Servidores, Entrar no Jogo e Voltar ficam desabilitados.

### Menu de escolha de personagem
Escolha entre as 12 personagens, alteração de características, apelido e chat. Seleção por setas + "Selecionar"; personagem já escolhida por outro mostra nome na frente e não pode ser reescolhida. Após selecionar, apelido aparece e características podem ser alteradas. Lista de características conforme seção 4. Área de chat inferior. "Voltar". O administrador tem "Administrar" (selecionar jogador e retirar da sala: Banir desconecta e impede retorno; Expulsar permite retorno) e "Iniciar" (iniciar o jogo quando todos concluírem escolha).

### Internet
Campos "Nome da Conta" e "Senha"; opção "Lembrar Senha". Atenção: para acessar Hospedar, Participar e Remover e-mail, os campos Nome da Conta e Senha devem estar preenchidos. Botões: Hospedar, Participar, Criar Nova Conta, Remover Conta, Enviar por E-mail, Voltar. (Hospedar/Participar conforme Rede Local.)

### Registro de nova conta
Requer chave do CD (21 dígitos) e e-mail válido. Campos:
- Nome para conectar (mín. 4 letras, único).
- Apelido do Jogador (mín. 4 letras; pode ser alterado na seleção de personagem; válido apenas online; em LAN escolhe-se na seleção; pode ser alterado).
- Senha (6–20 caracteres; letras maiúsculas/minúsculas e números; outros caracteres ignorados).
- Confirmar Senha.
- Chave do CD.
- E-Mail (mín. 6 letras).
Opção de receber e-mail de confirmação. Botão "Enviar".

### Opções
Placa de Vídeo (driver), Bits de Cor (16/32), Correção de Brilho, Mapas de Luz, Modos de Câmera (3), Som (on/off), Música (volume), Efeitos (volume). Botão "Salvar". (Fonte: `menus.html`.)

## 11. Comandos de console

**Nota:** o manual HTML não lista comandos de console. Os comandos abaixo foram verificados em `~/workspace/bbb-3d/installed/app/pt-br.lng` (strings do próprio jogo) e são parte do console embutido (host-cliente). (Fonte complementar; não constam no manual HTML.)

Console: digite `help` para lista; `help <comando>` para ajuda. Mensagem inicial de espera: "Aguardando comando... (digite 'help' para lista)".

- `help` — lista de comandos.
- `help %1` — ajuda sobre comando `%1`.
- `creategame %1 [%2]` — cria nova sala; `%1` nome da sala, `%2` senha (opcional).
- `joingame %1 [%2]` — entra em sala existente; `%1` IP do servidor, `%2` senha (opcional).
- `quit` — abandona o jogo.
- `disconnect` — desconecta do servidor atual.
- `name %1` — muda nickname; `%1` novo nickname.
- `exec %1` — executa arquivo de comandos; `%1` nome do arquivo.
- `players` — lista IDs dos jogadores atuais.
- `kick %1` — expulsa jogador; `%1` ID do jogador.
- `ban %1` — expulsa e bane jogador; `%1` ID do jogador.

Mensagens associadas: conexão ("Conectando..."), "Conectado !", "Desconectado do servidor", "Senha inválida!", "Este jogo está cheio!", "O servidor foi fechado ou a conexão foi perdida!", "Não há jogadores com esse ID!", "Executando arquivo %1", "Arquivo %1 não encontrado", "Seu nick agora é %1", "Expulsando jogador %1 (%2)...".

## 12. Instalação / requisitos (manual)

(Fonte: `install.html`.) Compatível apenas com Windows 95/98, 2000 ou XP; não compatível com outros SOs ou versões anteriores. Requer DirectX 7.1 ou superior (instalador oferece DirectX 8.1). Disco do jogo deve estar na unidade de CD-ROM para jogar.

Mínimo: PC Pentium 266 MHz, 32 MB RAM, placa de vídeo 3D 4 MB (compatível com Direct3D), DirectX 7.1+, modem 33.6k (on-line). Recomendado: Pentium II 400 MHz, 32 MB RAM, placa 3D 8 MB, DirectX 7.1+, modem 56k. TCP/IP deve estar instalado (string de inicialização). (Fonte: `install.html` e `pt-br.lng`.)

## 13. Créditos

Manual inclui página de créditos (`credit.html`); não reproduzidos integralmente aqui (Green Land Studios). (Fonte: `credit.html`.)
