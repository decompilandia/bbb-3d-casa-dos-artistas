# Relatório de Análise: `FUN_1009fef7`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x1009FEF7`
*   **Convenção:** `__fastcall` (parâmetro `param_1` em `ECX`)
*   **Nome Sugerido:** `ProcessarListaRecursos` ou `CarregarBlocosDados` (inferência)
*   **Retorno:** `int` (0 = Sucesso/Fim da lista, -1 = Falha de alocação/leitura)

## 2. Parâmetros
| Registrador/Stack | Nome | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `void*` / `Contexto*` | Ponteiro para contexto do motor, gerenciador de arquivos ou estado do jogo (passado para `FUN_100a7cc9`). |

## 3. Globais e Estruturas (Offsets)

| Endereço | Símbolo Ghidra | Tipo Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `0x10100140` | `DAT_10100140` | `funcao_leitura*` | Ponteiro para função de I/O de baixo nível (estilo `FileRead`/`ArchiveRead`). Assinatura: `size_t func(int mode, int handle, int offset, int size, void* buffer, size_t buf_size, ...)`. |
| `0x101333F0` | `DAT_101333F0` | `int*` | Ponteiro para **cabeça de lista ligada/array de entradas**. Cada entrada parece ter pelo menos 2 `ints` (8 bytes): `[Offset/Dados, Proximo_Offset_ou_Handle]`. |

**Estrutura da Entrada da Lista (Inferência - 8 bytes):**
```c
struct EntradaLista {
    int campo_0; // Usado como offset/handle na leitura (*pcVar1)
    int campo_4; // Próximo item da lista (iVar3 seguinte)
};
```

## 4. Chamadas Importantes

| Endereço | Função | Assinatura Inferida | Papel |
| :--- | :--- | :--- | :--- |
| `DAT_10100140` | `FUN_IO_Read` | `size_t (int mode, int h, int offset, int size, void* buf, size_t bufsz, ...)` | **Chamada 1:** Consultar tamanho necessário (`buf=NULL`, `bufsz=0`). **Chamada 2:** Ler dados reais para buffer alocado. |
| `_malloc` | `malloc` | `void* (size_t)` | Aloca buffer temporário para o bloco de dados. |
| `FUN_100a7cc9` | `ProcessarBlocoCarregado` | `void (void* contexto, void* buffer, int tamanho?)` | Processa/Deserializa o bloco lido. **Nota:** O código passa `(param_1, 0)`, sugerindo que o buffer pode ser estado global ou a assinatura real difere da observada (inferência). |
| `_free` | `free` | **Ausente no snippet** | **Vazamento de Memória Potencial:** `pvVar2` não é liberado em caso de sucesso nem falha (inferência crítica). |

## 5. Passo a Passo (Lógica do Algoritmo)

1.  **Inicialização:** Obtém ponteiro para função de I/O (`pcVar1`) e cabeça da lista (`piVar4` = `DAT_101333F0`). Lê o primeiro item (`iVar3` = `*piVar4`).
2.  **Loop Principal:** Enquanto `iVar3 != 0` (fim da lista):
    1.  **Query Tamanho:** Chama `FUN_IO_Read(1, 0, iVar3, -1, NULL, 0, ...)` para obter `_Size` (tamanho do bloco). Modo `1` e `size=-1` (0xFFFFFFFF) sugerem "obter tamanho total".
    2.  **Validação Tamanho:** Se `_Size == 0`, falha -> retorna `-1`.
    3.  **Alocação:** `pvVar2 = malloc(_Size)`. Se falhar (NULL), retorna `-1`.
    4.  **Leitura Real:** Chama `FUN_IO_Read(1, 0, *piVar4, -1, pvVar2, _Size, ...)` para preencher buffer.
    5.  **Validação Leitura:** Se retorno `iVar3 == 0` (bytes lidos?), falha -> retorna `-1` (sem liberar `pvVar2`).
    6.  **Processamento:** Chama `FUN_100a7cc9(param_1, 0)`. **Observação:** O buffer `pvVar2` **não** é passado como argumento visível.
    7.  **Avanço:** Atualiza `iVar3 = piVar4[1]` (próximo offset/handle) e `piVar4++` (avança ponteiro da lista/array).
3.  **Término:** Se lista acaba (`iVar3 == 0`), retorna `0` (Sucesso).

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Typedefs para clareza (inferência)
typedef size_t (__fastcall *FnIORead)(int mode, int handle, int offset, int size, void* buffer, size_t buf_size, int unk1, int unk2);
typedef void (__fastcall *FnProcessBlock)(void* context, int flag); // Assinatura real incerta

// Globais (offsets reais do binário)
extern FnIORead       g_pFnIORead;        // 0x10100140
extern int*           g_pListaEntradas;   // 0x101333F0

int __fastcall ProcessarListaRecursos(void* pContexto)
{
    FnIORead pFnRead = g_pFnIORead;
    int* pEntradaAtual = g_pListaEntradas;
    int  handleOuOffset = *pEntradaAtual; // Primeiro item

    // Itera lista terminada em 0
    while (handleOuOffset != 0)
    {
        // 1. Consultar tamanho do bloco (buffer=NULL, size=0)
        // Modo 1, Offset=handleOuOffset, Size=-1 (todo o restante?)
        size_t tamanhoBloco = pFnRead(1, 0, handleOuOffset, -1, NULL, 0, 0, 0);
        
        if (tamanhoBloco == 0)
            return -1; // Erro: tamanho zero ou falha na query

        // 2. Alocar buffer temporário
        void* pBuffer = malloc(tamanhoBloco);
        if (pBuffer == NULL)
            return -1; // Erro: fora de memória

        // 3. Ler dados reais para o buffer
        // Usa o offset salvo na entrada atual (*pEntradaAtual)
        int bytesLidos = pFnRead(1, 0, *pEntradaAtual, -1, pBuffer, tamanhoBloco, 0, 0);
        
        if (bytesLidos == 0)
        {
            // FALHA CRÍTICA: Buffer não liberado (Memory Leak)
            return -1; 
        }

        // 4. Processar bloco carregado
        // AVISO: pBuffer NÃO é passado explicitamente. 
        // Pode usar variável global/tls ou a assinatura real é (ctx, buf, size).
        FUN_100a7cc9(pContexto, 0); 

        // 5. Avançar para próxima entrada (estrutura de 8 bytes: [offset, next_offset])
        handleOuOffset = pEntradaAtual[1]; // Campo +4
        pEntradaAtual = pEntradaAtual + 1; // Avança 8 bytes (2 ints)
    }

    return 0; // Sucesso: lista processada completamente
}
```

## 7. Observações Críticas e Inferências

1.  **Vazamento de Memória (Memory Leak):** Em **todos** os caminhos de sucesso e falha dentro do loop, `pvVar2` (buffer alocado) **nunca é passado para `free`**. Se esta função roda múltiplas vezes ou processa arquivos grandes, esgota a memória.
2.  **Passagem de Buffer Oculta:** `FUN_100a7cc9` recebe `param_1` e `0`. O buffer `pvVar2` não aparece nos registradores/stack visíveis no snippet. Possibilidades: (a) `FUN_100a7cc9` lê de uma variável global/TLS onde o loader coloca o ponteiro; (b) A assinatura real é `__fastcall FUN_100a7cc9(ctx, buffer)` mas o decompilador falhou; (c) O buffer é processado *dentro* da função de I/O (callback).
3.  **Estrutura da Lista:** `piVar4` aponta para um array contíguo de pares de `int` (8 bytes/entrada). `piVar4[0]` = Offset/Handle atual. `piVar4[1]` = Offset/Handle próximo. Fim da lista = `0`.
4.  **Modo de Leitura `1` e Tamanho `-1`:** Padrão comum em engines Blitz3D/BlitzMax para "Ler arquivo inteiro a partir do offset" ou "Obter tamanho do recurso no pacote".
5.  **Tratamento de Erro:** Retorna `0xFFFFFFFF` (-1) na primeira falha (tamanho 0, malloc falhou, leitura falhou). Não há limpeza de buffers já alocados em iterações anteriores (outro leak).