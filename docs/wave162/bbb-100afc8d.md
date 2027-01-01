## Relatório de Análise: `FUN_100afc8d`

### 1. Nome Provável
`InicializarEstruturaAudio` ou `SetupVoiceBuffers` (inferência)

### 2. Parâmetros
| Reg/Stack | Nome (Ghidra) | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX`/`param_1` | `param_1` | `int *` | Ponteiro para uma estrutura de controle (provavelmente voz/canal de áudio), tamanho mínimo 3 * `int` (12 bytes). |
| `EDX`/`param_2` | `param_2` | `int` | Valor de configuração inicial (provavelmente contagem de blocos, samples ou identificador de formato). |

### 3. Passo a Passo
1.  **Armazena Configuração Base**: Salva `param_2` no primeiro campo da estrutura (`param_1[0]`).
2.  **Aloca Buffer Principal**: Chama o alocador `FUN_10091c33` solicitando `param_2 * 12` (0xC) bytes. O ponteiro retornado é salvo em `param_1[1]`.
    *   *Contexto*: String de debug aponta para `C:\dev\fmod360\src\ogg\vorbis\vorbisfile.c` (linha 1243 / 0x4DB), sugerindo alocação relacionada a decodificação Ogg Vorbis (FMOD 3.60).
3.  **Aloca Buffer Secundário**: Chama o mesmo alocador solicitando 128 (0x80) bytes fixos. Ponteiro salvo em `param_1[2]`.
    *   *Contexto*: Linha 1244 / 0x4DC do mesmo arquivo.
4.  **Inicialização Adicional**: Chama `FUN_100afcdc` passando a configuração original (`param_2`) e os dois buffers alocados (`param_1[1]`, `param_1[2]`).
5.  **Retorno**: Função não retorna valor explícito (`void`).

### 4. Globais / Estruturas (Offsets)
**Estrutura apontada por `param_1` (Tamanho mínimo: 0xC bytes):**
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x0` | `int` | `config_value` (Cópia de `param_2`). |
| `+0x4` | `int *` | `buffer_principal` (Tamanho: `config_value * 12`). |
| `+0x8` | `int *` | `buffer_secundario` (Tamanho fixo: 128 bytes). |

**Strings Globais Referenciadas (Debug/Arquivo Fonte):**
*   Endereço Base: `s__C__dev_fmod360src_ogg_vorbis_vo_100f5ccb + 1` → `"C:\dev\fmod360\src\ogg\vorbis\vorbisfile.c"`
*   Linhas reportadas ao alocador: `0x4DB` (1243) e `0x4DC` (1244).

### 5. Chamadas Importantes
| Endereço | Nome (Ghidra) | Assinatura Inferida | Propósito |
| :--- | :--- | :--- | :--- |
| `0x10091c33` | `FUN_10091c33` | `void * __cdecl(int unk, size_t size, char *file, int line)` | Alocador de memória com rastreamento de debug (provavelmente `FMOD_Memory_Alloc` ou wrapper interno). |
| `0x100afcdc` | `FUN_100afcdc` | `void __cdecl(int config, void *buf1, void *buf2)` | Rotina de inicialização específica dos buffers alocados (setup de estado, ponteiros internos, etc.). |

### 6. Pseudocódigo Limpo

```c
// Estrutura inferida para o contexto de voz/stream (inferência)
typedef struct {
    int config_value;      // +0x0
    void *main_buffer;     // +0x4  (Tamanho: config_value * 12)
    void *aux_buffer;      // +0x8  (Tamanho fixo: 128)
} AudioVoiceContext;       // Tamanho total: 0xC

void InicializarContextoVoz(AudioVoiceContext *ctx, int config_value)
{
    // 1. Guarda parâmetro de configuração
    ctx->config_value = config_value;

    // 2. Aloca buffer principal (config_value * 12 bytes)
    // Origem: vorbisfile.c:1243 (FMOD 3.60 Ogg Vorbis)
    ctx->main_buffer = FMOD_Debug_Alloc(0, config_value * 12, "C:\\dev\\fmod360\\src\\ogg\\vorbis\\vorbisfile.c", 1243);

    // 3. Aloca buffer auxiliar fixo (128 bytes)
    // Origem: vorbisfile.c:1244
    ctx->aux_buffer = FMOD_Debug_Alloc(0, 128, "C:\\dev\\fmod360\\src\\ogg\\vorbis\\vorbisfile.c", 1244);

    // 4. Inicializa estado interno dos buffers
    InicializarBuffersInternos(config_value, ctx->main_buffer, ctx->aux_buffer);
}
```