# Relatório de Análise de Função Descompilada

## 1. Identificação
- **Nome Provável:** `png_initialize` ou `libpng_init`
- **Origem:** Biblioteca de manipulação de imagens (wrapper de libpng/zlib), provavelmente parte do motor Blitz3D ou biblioteca auxiliar "Casa dos Artistas".
- **Endereço:** `0x100b7b8d`

## 2. Parâmetros
- `char *param_1`: Ponteiro para string contendo a versão da libpng em tempo de compilação (ex: "1.0.6").
- `undefined4 param_2`: *Inferido* como ponteiro de callbacks ou estruturas de erro.
- `undefined4 param_3`: *Inferido* como ponteiro de callbacks ou estruturas de erro.
- `undefined4 param_4`: *Inferido* como ponteiro de callbacks ou estruturas de erro.

## 3. Passo a Passo da Execução
1.  **Alocação de Contexto:** Chama `FUN_100b8cff(1)` para alocar uma estrutura de contexto principal. Retorna 0 (falha) se a alocação falhar.
2.  **Tratamento de Exceção:** Configura um bloco `try/catch` (setjmp/longjmp) para tratamento de erros internos da biblioteca.
3.  **Inicialização de Callbacks:** Configura callbacks de erro passados via `param_2`, `param_3`, `param_4`.
4.  **Verificação de Versão (Compatibilidade):**
    - Realiza um loop comparando a versão esperada (`DAT_100d3bb8`) com a versão fornecida (`param_1`).
    - Define um flag de erro (`0x20000`) no offset `0x6c` da estrutura principal se as versões diferirem.
    - **Lógica de Validação Complexa:** Verifica inconsistências severas (ex: string nula) ou incompatibilidades de versão específicas (ex: versão 1.0.x vs 1.2.x). Emite mensagens de erro fatais ("Application is running with png...", "Incompatible libpng version...").
    - Verifica uma condição específica para versão "1.0.6" ou similar, exigindo recompilação.
5.  **Configuração de Buffers:**
    - Define tamanho de buffer em `offset 0xb0` para `0x2000` (8 KB).
    - Aloca memória para IO interno (`FUN_100b8d4f`).
    - Armazena ponteiros de escrita/leitura nos offsets `0x94` e `0x98` (funções `FUN_100bce9f` e `FUN_100bcef5`).
6.  **Inicialização Zlib:** Chama `FUN_100bf3d6` (inflação/descompressão) com a versão "1.1.3" (`s_1_1_3_...`).
    - Se retornar erro (-6, -4, -2), exibe mensagens como "zlib version error" ou "zlib memory error".
7.  **Finalização:** Ajusta ponteiros finais de buffer (`offset 0x80`, `0x84`), inicializa estruturas internas (`FUN_100bd406`) e retorna o ponteiro do contexto alocado.

## 4. Globais e Estruturas (Inferidas)

### Estrutura Principal (Contexto `iVar3`)
Tamanho estimado > 0xB4 bytes.
| Offset | Tipo | Descrição |
|---|---|---|
| `0x6c` | `uint` | Flags de Estado/Erro (Bit 0x20000 = Erro de Versão PNG). |
| `0x74` | `ptr` | Estrutura de descompressão Zlib. |
| `0x80` | `ptr` | Ponteiro de Buffer de Entrada Atual. |
| `0x84` | `uint` | Tamanho do Buffer de Entrada. |
| `0x94` | `func*` | Ponteiro de função `png_write_fn` (Escrita). |
| `0x98` | `func*` | Ponteiro de função `png_read_fn` (Leitura). |
| `0x9c` | `ptr` | Ponteiro "self" (auto-referência do contexto). |
| `0xac` | `ptr` | Buffer de Memória Alocado (Endereço base). |
| `0xb0` | `uint` | Tamanho do Buffer Alocado. |

### Strings e Dados Globais
- `DAT_100d3bb8`: String de versão da libpng compilada (ex: "1.2.0").
- `DAT_100d3bba`: Parte da string de versão.
- `s_1_1_3_...`: String "1.1.3" (Versão do Zlib esperada).

## 5. Funções Importantes (Chamadas)
- `FUN_100b8cff`: **AllocStruct** (Alocação de memória).
- `FUN_100b8d4f`: **AllocBuffer** (Alocação de buffer de I/O).
- `FUN_100bf8c1`: **SetErrorCallbacks**.
- `FUN_100bf750`: **RaiseError** (Exibe mensagem e encerra/limpa).
- `FUN_100bf3d6`: **zlib_inflate_init** (Inicialização da descompressão).
- `FUN_100bce9f` / `FUN_100bcef5`: Funções de I/O baixo nível (read/write callbacks).

## 6. Pseudocódigo Limpo

```c
int png_initialize(char *runtime_version, void *cb_err1, void *cb_err2, void *cb_err3) {
    Context *ctx;
    int jmp_result;
    char *expected_version = PNG_LIBPNG_VER_STRING; // DAT_100d3bb8
    
    // 1. Alocação
    ctx = (Context *)AllocStruct(1);
    if (!ctx) return NULL;

    // 2. Tratamento de Erro (Try/Catch)
    jmp_result = setjmp(ctx->error_jmp);
    if (jmp_result != 0) {
        // Bloco Catch: Limpeza e retorno
        FreeBuffer(ctx->buffer_ptr);
        ctx->buffer_ptr = NULL;
        FreeStruct(ctx);
        return NULL;
    }

    // 3. Configuração Inicial
    SetErrorCallbacks(ctx, cb_err1, cb_err2, cb_err3);
    
    // 4. Verificação de Versão Rigorosa
    if (strcmp(runtime_version, expected_version) != 0) {
        ctx->flags |= PNG_FLAG_VERSION_MISMATCH; // 0x20000
        
        if (runtime_version == NULL) {
            LogError(ctx, "Application is running with png %s", expected_version);
            FatalError(ctx, "Incompatible libpng version...");
        }
        
        // Lógica específica de compatibilidade binária
        if (runtime_version[0] == '1' && runtime_version[2] == '0' ...) {
             // Checagens detalhadas de minor version
             if (incompatible_versions(runtime_version)) {
                 LogError(ctx, "Application was compiled with png %s", runtime_version);
                 FatalError(ctx, "Must be recompiled...");
             }
        }
    }

    // 5. Configuração de Buffers e Ponteiros
    ctx->buffer_size = 0x2000; // 8KB
    ctx->buffer_ptr = AllocBuffer(ctx->buffer_size);
    
    ctx->write_fn = png_default_write;
    ctx->read_fn = png_default_read;
    ctx->self_ptr = ctx;

    // 6. Inicialização Zlib
    int zlib_err = zlib_inflate_init(&ctx->zlib_stream, "1.1.3");
    if (zlib_err != 0) {
        if (zlib_err == -6) FatalError(ctx, "zlib version error");
        if (zlib_err == -4 || zlib_err == -2) FatalError(ctx, "zlib memory error");
        FatalError(ctx, "Unknown zlib error");
    }

    // 7. Finalização
    ctx->input_buffer = ctx->buffer_ptr;
    ctx->input_size = ctx->buffer_size;
    
    InitializeInternalState(ctx, 0, 0);
    
    return ctx;
}
```