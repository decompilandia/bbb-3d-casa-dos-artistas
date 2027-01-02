## Relatório de Análise: `FUN_1003ade0`

### 1. Nome Provável
**`ProcessarEventosRede`** ou **`AtualizarGerenciadorConexao`** (inferência)
*   A função itera sobre uma tabela de funções virtuais (vtable) em `param_2`, tratando diferentes tipos de pacotes/eventos de rede (conexão, dados, desconexão, timeout) e atualizando listas ligadas internas.

### 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (`param_1`) | `GerenciadorRede*` | `this` | Ponteiro para a instância principal do gerenciador de rede/conexão. |
| `param_2` | `IEventoRede**` | `ppEvento` | Ponteiro para ponteiro de uma interface de evento/pacote (vtable com métodos para ler tipo, dados, etc.). |

### 3. Passo a Passo (Lógica Principal)

1.  **Inicialização & Validação Inicial**
    *   Chama `FUN_1003e2e0` para inicializar uma variável local (`local_10`) a partir do evento.
    *   Chama `FUN_1003f850` (verificação de estado/handshake?). Se `local_14` (código de erro) != 0, retorna falha (`0`).

2.  **Processamento do Tipo de Evento Principal (Offset VTable +8)**
    *   Chama `param_2->vtable[2]()` (offset `+8`, 3º método virtual). Provavelmente **`ObterTipoEvento()`** ou **`LerCabecalho()`**.
    *   Se houver evento (`local_14 != 0`):
        *   Chama `FUN_1003de60` com `this+4` (Lista de "Conexões Pendentes" ou "Clientes Conectados"?).
        *   Se o evento tiver flag `+0x110` setada (ex: `ehNovoCliente` ou `requereAutenticacao`), chama `FUN_1003de60` com `this+0x4C` (Lista de "Autenticação Pendente"?).
        *   Chama `FUN_100475c0` (provavelmente `AlocarBuffer` ou `CriarContextoConexao`).
        *   Se alocou com sucesso: `FUN_1003d7b0` (Inicializar Contexto) e `FUN_1003df00` (Copiar Dados/Serializar).

3.  **Verificação de Flag de Encerramento/Erro (Offset VTable +0x10)**
    *   Chama `param_2->vtable[4]()` (offset `+0x10`, 5º método). Provavelmente **`EhEventoDesconexao()`** ou **`TemErroFatal()`**.
    *   Se verdadeiro: Chama `FUN_10050ad0(1)` (Notificar Desconexão / Limpar Recursos Globais).

4.  **Processamento de Dados de Entrada / Pacote Completo (Offset VTable +0xC)**
    *   Chama `param_2->vtable[3]()` (offset `+0xC`, 4º método). Provavelmente **`ObterPacoteDados()`**.
    *   Se há dados (`local_10 != 0`):
        *   Acessa `this+0x10` (Cabeça da Lista de **Pacotes Recebidos / Fila de Entrada**).
        *   Chama `FUN_1000cd6b` (Alocar Nó da Lista).
        *   Insere nó no final da lista (manipulação de ponteiros `next`/`prev`).
        *   Chama `FUN_1003ac60` (Copiar Dados do Pacote para o Nó).
        *   Incrementa contador `this+0x14` (Total de pacotes na fila).

5.  **Processamento de Evento de "Ping/KeepAlive" ou Estado Específico (Offset VTable +0x14)**
    *   Chama `param_2->vtable[5]()` (offset `+0x14`, 6º método).
    *   Se verdadeiro: Chama `FUN_1003de60` com `this+0x1C` (Lista de **Clientes Ativos / Heartbeat**).

6.  **Processamento de Requisição de Saída / Desconexão Graciosa (Offset VTable +0x18)**
    *   Chama `param_2->vtable[6]()` (offset `+0x18`, 7º método). Provavelmente **`EhRequisicaoDesconexao()`**.
    *   Se verdadeiro:
        *   Acessa `this+0x34` (Cabeça da Lista de **Desconexões Pendentes**).
        *   Aloca nó (`FUN_1000cd6b`), insere na lista, copia dados (`FUN_1003ac60`).
        *   Incrementa contador `this+0x38`.

7.  **Processamento de Dados de Saída / Fila de Envio (Offset VTable +0x1C)**
    *   Chama `param_2->vtable[7]()` (offset `+0x1C`, 8º método). Provavelmente **`ObterDadosEnvio()`**.
    *   Se verdadeiro:
        *   Acessa `this+0x40` (Cabeça da Lista de **Pacotes para Enviar / Fila de Saída**).
        *   Aloca nó, insere, copia dados.
        *   Incrementa contador `this+0x44`.

8.  **Limpeza e Retorno**
    *   Chama `FUN_1000cded` (Liberar/Decrementar Ref do evento `auStack_8`).
    *   Retorna `1` (Sucesso).

---

### 4. Globais / Estruturas (Offsets Inferidos)

#### Estrutura Principal: `GerenciadorRede` (`param_1` / `this`)
| Offset | Tipo | Nome Sugerido | Uso Contexto |
| :--- | :--- | :--- | :--- |
| `+0x00` | `vtable*` | `vftable` | Ponteiro para tabela virtual (padrão C++). |
| `+0x04` | `ListaNo*` | `listaConexoesPendentes` | Usado no bloco Offset+8 (novo evento). |
| `+0x0C` | `?` | `campoDesconhecido_0C` | Não acessado diretamente no snippet. |
| `+0x10` | `ListaCabeca*` | `filaPacotesEntrada` | Cabeça da lista duplamente ligada de pacotes recebidos. |
| `+0x14` | `int` | `contPacotesEntrada` | Contador de itens em `filaPacotesEntrada`. |
| `+0x1C` | `ListaNo*` | `listaHeartbeatAtivos` | Usado no bloco Offset+0x14 (Ping/KeepAlive). |
| `+0x34` | `ListaCabeca*` | `filaDesconexoesPendentes` | Cabeça da lista de requisições de saída. |
| `+0x38` | `int` | `contDesconexoesPendentes` | Contador de `filaDesconexoesPendentes`. |
| `+0x40` | `ListaCabeca*` | `filaPacotesSaida` | Cabeça da lista de pacotes para envio. |
| `+0x44` | `int` | `contPacotesSaida` | Contador de `filaPacotesSaida`. |
| `+0x4C` | `ListaNo*` | `listaAutenticacaoPendente` | Usado se flag `+0x110` do evento estiver setada. |

#### Estrutura: `EventoRede` / `Pacote` (`*param_2`)
*   Acessado via VTable (ponteiro para funções virtuais).
*   **Offset `+0x110`** (dentro do objeto retornado pelo evento no offset `+8`): `bool` / `flag` indicando "Novo Cliente / Requer Processamento Especial".

#### Estrutura: `ListaCabeca` / `ListaNo` (Padrão Lista Duplamente Ligada Circular c/ Sentinela)
*   Manipulada por `FUN_1000cd6b` (Alocar/Inserir) e `FUN_1003ac60` (Copiar Dados).
*   **Nó (`ListaNo`)**:
    *   `+0x00`: `void*` / `Dados*` (Ponteiro para dados do pacote).
    *   `+0x04`: `ListaNo*` `prox` (Next).
    *   `+0x08`: `ListaNo*` `ant` (Prev) -- *Inferido pelo padrão `**(int**)(iVar2+4) = iVar2`*.
*   **Cabeça (`ListaCabeca` em `this+0x10`, etc)**:
    *   `+0x00`: `?` (Não usado).
    *   `+0x04`: `ListaNo*` `ultimoNo` (Tail / Sentinela Prev).

---

### 5. Chamadas Importantes (Assinaturas Inferidas)

| Endereço | Nome Sugerido | Assinatura Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_1003e2e0` | `InicializarContextoEvento` | `void (int* outCtx, IEventoRede** ppEvento)` | Prepara variável local `local_10` com estado do evento. |
| `FUN_1003f850` | `ValidarHandshakeOuEstado` | `void (int ctx, undefined4 arg2, uint* pErro, IEventoRede** ppEvento)` | Verifica estado inicial. Seta `pErro` se falhar. |
| `FUN_1003de60` | `RegistrarEmLista` / `AdicionarNaFila` | `void (int* pCtx, ListaNo* listaAlvo, uint* pEventoData)` | Adiciona o evento atual em uma lista específica do gerenciador. |
| `FUN_100475c0` | `AlocarRecursoConexao` | `int ()` | Retorna handle/ponteiro para novo recurso (buffer/contexto). |
| `FUN_1003d7b0` | `InicializarRecurso` | `void (int* pRecurso)` | Inicializa o recurso alocado acima. |
| `FUN_1003df00` | `SerializarDadosEvento` | `void (byte* bufferDest, uint* pEventoData)` | Copia dados do evento para buffer local (`auStack_8`). |
| `FUN_10050ad0` | `NotificarDesconexaoGlobal` | `void (int flag)` | Callback global de limpeza/desconexão. |
| `FUN_1000cd6b` | `Lista_AlocarNoInserirFim` | `ListaNo* (ListaCabeca* cabeca, ListaNo* tailAtual)` | Aloca nó, ajusta `next`/`prev`, retorna novo nó (novo tail). |
| `FUN_1003ac60` | `Lista_CopiarDadosParaNo` | `void (void* dstNoDados, int* srcEvento)` | Copia payload do evento para o nó da lista. |
| `FUN_1000cded` | `LiberarReferenciaEvento` | `void (byte* bufferLocal, IEventoRede** ppEvento)` | Cleanup / Decremento de ref count do evento. |

---

### 6. Pseudocódigo Limpo (C Style)

```c
// Tipos Inferidos
typedef struct ListaNo ListaNo;
typedef struct ListaCabeca ListaCabeca;
typedef struct GerenciadorRede GerenciadorRede;
typedef struct IEventoRede IEventoRede;

// VTable de IEventoRede (Offsets baseados no uso)
typedef struct IEventoRedeVtbl {
    void*   QueryInterface;       // +0x00
    void*   AddRef;               // +0x04
    uint    (*ObterTipoEvento)(IEventoRede* this);          // +0x08
    int     (*ObterPacoteDados)(IEventoRede* this);         // +0x0C
    bool    (*EhEventoDesconexao)(IEventoRede* this);       // +0x10
    bool    (*EhEventoHeartbeat)(IEventoRede* this);        // +0x14
    bool    (*EhRequisicaoDesconexao)(IEventoRede* this);   // +0x18
    int     (*ObterDadosEnvio)(IEventoRede* this);          // +0x1C
    // ...
} IEventoRedeVtbl;

struct IEventoRede { IEventoRedeVtbl* vtbl; };

// Estrutura do Nó da Lista (Inferência padrão Blitz3D/BBB)
struct ListaNo {
    void*       dados;      // +0x00
    ListaNo*    prox;       // +0x04
    ListaNo*    ant;        // +0x08
};

// Cabeça da Lista (Sentinela)
struct ListaCabeca {
    int         campo_00;   // +0x00 (Não usado visivelmente)
    ListaNo*    tail;       // +0x04 Aponta para o último nó (sentinela prev)
};

// Estrutura Principal (this)
struct GerenciadorRede {
    void*           vftable;                // +0x00
    ListaNo*        listaConexoesPendentes; // +0x04
    char            padding_08[8];          // +0x08 - +0x0F
    ListaCabeca*    filaPacotesEntrada;     // +0x10
    int             contPacotesEntrada;     // +0x14
    char            padding_18[4];          // +0x18 - +0x1B
    ListaNo*        listaHeartbeatAtivos;   // +0x1C
    char            padding_20[20];         // +0x20 - +0x33
    ListaCabeca*    filaDesconexoesPendentes;// +0x34
    int             contDesconexoesPendentes;// +0x38
    char            padding_3C[4];          // +0x3C - +0x3F
    ListaCabeca*    filaPacotesSaida;       // +0x40
    int             contPacotesSaida;       // +0x44
    char            padding_48[4];          // +0x48 - +0x4B
    ListaNo*        listaAutenticacaoPend;  // +0x4C
};

// Flags do Evento (offset 0x110 no objeto retornado por ObterTipoEvento?)
// Inferência: O retorno de ObterTipoEvento parece ser um ponteiro para struct de evento complexo.
struct EventoDados {
    char padding[0x110];
    int  flagEspecial; // +0x110 (ex: ehNovoCliente)
};

// ---------------------------------------------------------

int __thiscall ProcessarEventosRede(GerenciadorRede* this, IEventoRede** ppEvento)
{
    int ctxLocal = 0;           // local_10
    uint codigoErro = 0;        // local_14
    byte bufferTemp[8];         // auStack_8
    EventoDados* pDadosEvento = NULL; // Usado implicitamente via local_14

    // 1. Setup Inicial
    InicializarContextoEvento(&ctxLocal, ppEvento);
    codigoErro = 0;
    ValidarHandshakeOuEstado(ctxLocal, 0, &codigoErro, ppEvento); // arg2 = local_c (lixo/zero)
    if (codigoErro != 0) return 0; // Falha na validação

    // 2. Evento Principal: Novo Pacote / Conexão / Dados (VTable +8)
    // Retorna ponteiro para EventoDados (ou 0)
    pDadosEvento = (EventoDados*)(*ppEvento)->vtbl->ObterTipoEvento(*ppEvento);
    if (pDadosEvento != NULL)
    {
        // Adiciona na lista geral de conexões/atividade (this+4)
        RegistrarEmLista(&ctxLocal, this->listaConexoesPendentes, (uint*)&pDadosEvento);
        
        // Se flag especial (ex: Nova Conexão requer Auth) -> this+0x4C
        if (pDadosEvento->flagEspecial != 0) 
        {
            RegistrarEmLista(&ctxLocal, this->listaAutenticacaoPend, (uint*)&pDadosEvento);
        }

        // Aloca buffer/contexto para processar
        int hRecurso = AlocarRecursoConexao(); // FUN_100475c0
        if (hRecurso != 0)
        {
            InicializarRecurso(&hRecurso);           // FUN_1003d7b0
            SerializarDadosEvento(bufferTemp, (uint*)&pDadosEvento); // FUN_1003df00
        }
    }

    // 3. Evento: Desconexão / Erro Fatal (VTable +0x10)
    if ((*ppEvento)->vtbl->EhEventoDesconexao(*ppEvento))
    {
        NotificarDesconexaoGlobal(1); // FUN_10050ad0
    }

    // 4. Evento: Dados de Entrada / Pacote Completo (VTable +0xC)
    int pPacoteEntrada = (*ppEvento)->vtbl->ObterPacoteDados(*ppEvento);
    if (pPacoteEntrada != 0)
    {
        // Inserir no fim da fila de entrada (this+0x10)
        ListaCabeca* cabeca = this->filaPacotesEntrada;
        // FUN_1000cd6b aloca nó, liga na lista circular (tail->prox = novo, novo->ant = tail, cabeca->tail = novo)
        ListaNo* novoNo = Lista_AlocarNoInserirFim(cabeca, cabeca->tail); 
        
        // Copia dados do evento para o nó (offset +8 do nó = campo dados?)
        // FUN_1003ac60(iVar2 + 8, &local_10) -> Nó+8 é ponteiro para dados
        Lista_CopiarDadosParaNo((char*)novoNo + 8, &pPacoteEntrada);
        
        this->contPacotesEntrada++;
    }

    // 5. Evento: Heartbeat / KeepAlive / Estado Específico (VTable +0x14)
    if ((*ppEvento)->vtbl->EhEventoHeartbeat(*ppEvento))
    {
        // Registra na lista de heartbeats ativos (this+0x1C)
        RegistrarEmLista((int*)&pDadosEvento, this->listaHeartbeatAtivos, (uint*)&pDadosEvento); 
        // Nota: O decompilado passa &local_14 (que era pDadosEvento) como 1º arg. 
        // Assinatura FUN_1003de60(int* pCtx, ListaNo* lista, uint* pData).
    }

    // 6. Evento: Requisição Desconexão Graciosa (VTable +0x18)
    int pReqDesconexao = (*ppEvento)->vtbl->EhRequisicaoDesconexao(*ppEvento);
    if (pReqDesconexao != 0)
    {
        ListaCabeca* cabeca = this->filaDesconexoesPendentes;
        ListaNo* novoNo = Lista_AlocarNoInserirFim(cabeca, cabeca->tail);
        Lista_CopiarDadosParaNo((char*)novoNo + 8, &pReqDesconexao);
        this->contDesconexoesPendentes++;
    }

    // 7. Evento: Dados para Envio / Fila Saída (VTable +0x1C)
    int pDadosEnvio = (*ppEvento)->vtbl->ObterDadosEnvio(*ppEvento);
    if (pDadosEnvio != 0)
    {
        ListaCabeca* cabeca = this->filaPacotesSaida;
        ListaNo* novoNo = Lista_AlocarNoInserirFim(cabeca, cabeca->tail);
        Lista_CopiarDadosParaNo((char*)novoNo + 8, &pDadosEnvio);
        this->contPacotesSaida++;
    }

    // 8. Cleanup
    LiberarReferenciaEvento(bufferTemp, ppEvento); // FUN_1000cded
    return 1; // Sucesso
}
```