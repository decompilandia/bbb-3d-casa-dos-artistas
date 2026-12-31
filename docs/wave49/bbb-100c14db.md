# Relatório de função `FUN_100c14db`

## Nome provável

`ProcessarChunkPNG` / `LerChunkAtual` — **inferência**, com base em termos como *chunk crítico*, bit de criticidade (`*pbVar1 & 0x20`) e string `unknown critical chunk`.

## Assinatura observada

```c
void FUN_100c14db(int param_1, undefined4 param_2, undefined4 param_3)
```

### Parâmetros (inferência)

| Parâmetro | Tipo observado | Papel provável |
|---|---:|---|
| `param_1` | `int` / ponteiro | Contexto do carregador/decoder (estado do arquivo PNG/stream). |
| `param_2` | `undefined4` | Objeto de destino/saída associado ao chunk (inferência). |
| `param_3` | `undefined4` | Tamanho dos dados do chunk atual (inferência). |

## Passo a passo

1. Inicializa `local_8 = 0`.
2. Se o bit `4` de `*(uint *)(param_1 + 0x68)` estiver ativo e o tipo do chunk em `param_1 + 0x11c` for diferente do magic esperado em `DAT_100d3bdc`, ativa o bit `8` em `*(uint *)(param_1 + 0x68)`.
   - **Inferência:** validação de que o primeiro chunk esperado (provavelmente `IHDR`) já foi visto/processado.
3. Obtém ponteiro `pbVar1 = (byte *)(param_1 + 0x11c)`, apontando para o tipo do chunk atual.
4. Chama `FUN_100c15e0(param_1, pbVar1)`, provavelmente para atualizar/ler o cabeçalho ou tipo do chunk atual.
5. Se o chunk for crítico (`(*pbVar1 & 0x20) == 0`), `FUN_100bd38d(param_1, pbVar1)` não retornar `3` e não houver callback em `param_1 + 0x21c`, reporta erro via `FUN_100bf7ae(param_1, s_unknown_critical_chunk_...)`.
6. Se o bit `0x80` de `*(byte *)(param_1 + 0x6d)` estiver desativado, pula o processamento de dados e vai para finalização.
7. Se o bit `0x80` estiver ativo:
   1. Chama `FUN_10076d50(local_1c, pbVar1)` para preencher um descritor de 8 bytes (`local_1c`) a partir do tipo do chunk.
   2. Aloca buffer com `local_14 = FUN_100b8d4f(param_1, param_3)`.
   3. Define `local_10 = param_3`.
   4. Lê os dados do chunk para o buffer com `FUN_100bf911(param_1, local_14, param_3)`.
   5. Se existir callback em `param_1 + 0x21c`, chama-o com `(param_1, local_1c)`:
      - Se retornar `>= 1`, considera o chunk tratado.
      - Se retornar `< 1`, e o chunk for crítico desconhecido, reporta erro e executa o processador padrão `FUN_100c4e80(param_1, param_2, local_1c, 1)`.
   6. Se não existir callback, executa diretamente `FUN_100c4e80(param_1, param_2, local_1c, 1)`.
   7. Libera o buffer com `FUN_100b8d85(param_1, local_14)`.
   8. Define `param_3 = local_8`, ou seja, `0`.
8. Finaliza com `FUN_100bf935(param_1, param_3)`.

## Globais e estruturas (offsets)

| Offset / Símbolo | Uso observado | Interpretação (inferência) |
|---|---|---|
| `param_1 + 0x68` | `uint` de flags | Bit `4`: estado “cabeçalho/IHDR já visto”; bit `8`: erro/estado anômalo. |
| `param_1 + 0x6d` | `byte` de flags | Bit `0x80`: habilita leitura/processamento dos dados do chunk. |
| `param_1 + 0x11c` | `byte[4]` | Tipo do chunk atual (ex.: `IHDR`, `IDAT`, etc.). |
| `param_1 + 0x21c` | ponteiro de função | Callback opcional de tratamento de chunk: `int (*)(contexto, descritor)`. |
| `DAT_100d3bdc` | 4 bytes comparados | Magic esperado para o primeiro chunk; provavelmente `"IHDR"` (inferência). |
| `s_unknown_critical_chunk_100f90b0` | string | Mensagem de erro para chunk crítico desconhecido. |
| `local_1c[8]` | buffer local | Descritor do chunk preenchido por `FUN_10076d50`. |
| `local_14` | ponteiro | Buffer alocado para os dados do chunk. |
| `local_10` | `undefined4` | Cópia do tamanho dos dados (`param_3`). |
| `local_8` | `undefined4` | Valor final usado para finalização; inicializado em `0`. |

## Chamadas importantes

| Chamada | Papel provável |
|---|---|
| `_memcmp` | Compara o tipo do chunk com o magic esperado. |
| `FUN_100c15e0` | Atualiza/lê cabeçalho ou tipo do chunk atual (inferência). |
| `FUN_100bd38d` | Classifica o chunk; retorno `3` parece indicar chunk conhecido/tratado (inferência). |
| `FUN_100bf7ae` | Reporta erro “unknown critical chunk”. |
| `FUN_10076d50` | Preenche descritor local a partir do tipo do chunk (inferência). |
| `FUN_100b8d4f` | Aloca buffer de tamanho `param_3` (inferência). |
| `FUN_100bf911` | Lê os dados do chunk para o buffer alocado (inferência). |
| Callback em `param_1 + 0x21c` | Tratador customizado de chunk; retorno `>= 1` indica sucesso/tratamento. |
| `FUN_100c4e80` | Processador padrão do chunk. |
| `FUN_100b8d85` | Libera o buffer alocado (inferência). |
| `FUN_100bf935` | Finaliza o chunk, informando bytes restantes/CRC a pular (inferência). |

## Pseudocódigo limpo

```c
void ProcessarChunk(void *ctx, void *destino, uint tamanhoChunk)
{
    byte *tipoChunk;
    int resultado;
    unsigned char descritor[8];
    void *bufferDados;
    uint tamanhoLocal;
    uint valorFinal = 0;

    /* Validação inicial: se já viu cabeçalho esperado e tipo atual difere, marca erro/estado. */
    if ((*(uint *)(ctx + 0x68) & 4) != 0) {
        if (memcmp((void *)(ctx + 0x11c), MAGIC_ESPERADO, 4) != 0) {
            *(uint *)(ctx + 0x68) |= 8;
        }
    }

    tipoChunk = (byte *)(ctx + 0x11c);

    /* Atualiza/lê cabeçalho ou tipo do chunk atual. */
    FUN_100c15e0(ctx, tipoChunk);

    /* Chunk crítico desconhecido e sem callback: reporta erro. */
    if (((*tipoChunk & 0x20) == 0) &&
        (FUN_100bd38d(ctx, tipoChunk) != 3) &&
        (*(void **)(ctx + 0x21c) == NULL)) {
        FUN_100bf7ae(ctx, "unknown critical chunk");
    }

    /* Se bit 0x80 desativado, não processa dados do chunk. */
    if ((*(byte *)(ctx + 0x6d) & 0x80) == 0) {
        goto finalizar;
    }

    /* Monta descritor do chunk. */
    FUN_10076d50(descritor, tipoChunk);

    /* Aloca e lê dados do chunk. */
    bufferDados = FUN_100b8d4f(ctx, tamanhoChunk);
    tamanhoLocal = tamanhoChunk;
    FUN_100bf911(ctx, bufferDados, tamanhoChunk);

    /* Callback opcional. */
    if (*(void **)(ctx + 0x21c) != NULL) {
        resultado = ((int (*)(void *, void *))(*(void **)(ctx + 0x21c)))(ctx, descritor);

        if (resultado < 1) {
            if (((*tipoChunk & 0x20) == 0) &&
                (FUN_100bd38d(ctx, tipoChunk) != 3)) {
                FUN_100bf7ae(ctx, "unknown critical chunk");
            }
            FUN_100c4e80(ctx, destino, descritor, 1);
        }
    } else {
        FUN_100c4e80(ctx, destino, descritor, 1);
    }

    /* Libera buffer e zera tamanho para finalização. */
    FUN_100b8d85(ctx, bufferDados);
    tamanhoChunk = valorFinal; /* 0 */

finalizar:
    FUN_100bf935(ctx, tamanhoChunk);
}
```