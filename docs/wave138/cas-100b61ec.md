# Relatório de Análise: `FUN_100b61ec`

## 1. Nome Provável
`SetStreamWriteCallback` (inferência) — Configura o callback de escrita e estado associado em uma estrutura de stream/arquivo.

## 2. Parâmetros
| Registrador/Stack | Tipo | Nome Sugerido | Descrição |
|-------------------|------|---------------|-----------|
| `param_1` | `int` (ponteiro) | `stream` | Ponteiro para a estrutura de controle do stream (provavelmente `BBSTREAM*` ou similar). |
| `param_2` | `undefined4` | `userData` | Dado de contexto/usuário passado para o callback de escrita. |
| `param_3` | `int` | `writeCallback` | Ponteiro para função de callback de escrita personalizada; se `0`, usa callback padrão interno. |

## 3. Passo a Passo
1. **Armazena dado do usuário**: Escreve `param_2` no offset `0x54` da estrutura.
2. **Define callback de escrita**:
   - Se `param_3 == 0`: atribui o endereço de `FUN_100b6238` (callback padrão) ao offset `0x50`.
   - Caso contrário: atribui `param_3` (callback customizado) ao offset `0x50`.
3. **Verifica conflito de callbacks (leitura/escrita)**:
   - Se o offset `0x4c` (callback de leitura) não for nulo:
     - Zera o offset `0x4c`.
     - Chama `FUN_100b8557` duas vezes para logar mensagens de erro/aviso:
       1. `"It's an error to set both read d..."` (truncado no offset da string).
       2. `"same structure__Resetting write__"`.
4. **Reseta flag/estado interno**: Zera o offset `0x14c`.
5. **Retorna**.

## 4. Globais / Estruturas (Offsets)
> Base: `param_1` (ponteiro para estrutura de stream). Tamanho total desconhecido; offsets observados:

| Offset | Tipo | Significado Provável |
|--------|------|----------------------|
| `0x4c` | `int` (code*) | Callback de leitura (*read callback*). |
| `0x50` | `int` (code*) | Callback de escrita (*write callback*). |
| `0x54` | `undefined4` | Dado de usuário (*user data*) para callback de escrita. |
| `0x14c` | `undefined4` | Flag/estado interno (possivelmente *write pending*, *buffer state* ou *error flag*). |

**Strings referenciadas (read-only):**
- `s_It_s_an_error_to_set_both_read_d_1011839c` (offset `0x1011839c`)
- `s_same_structure__Resetting_write__10118368` (offset `0x10118368`)

## 5. Chamadas Importantes
| Endereço | Nome | Assinatura Inferida | Propósito |
|----------|------|---------------------|-----------|
| `FUN_100b6238` | `DefaultWriteCallback` (inferência) | `void (int stream, ...)` | Callback padrão de escrita usado quando `param_3 == 0`. |
| `FUN_100b8557` | `LogError` / `BBLog` (inferência) | `void (int stream, const char* msg)` | Função de logging de erro/aviso; chamada duas vezes em caso de conflito read/write. |

## 6. Pseudocódigo Limpo
```c
// Estrutura inferida (parcial)
typedef struct Stream {
    // ... outros campos ...
    void (*readCallback)(struct Stream*);   // offset 0x4c
    void (*writeCallback)(struct Stream*);  // offset 0x50
    void* writeUserData;                    // offset 0x54
    // ... outros campos ...
    int internalFlag;                       // offset 0x14c
} Stream;

// Callback padrão de escrita (endereço 0x100b6238)
void DefaultWriteCallback(Stream* stream); // (inferência)

// Função de log (endereço 0x100b8557)
void LogMessage(Stream* stream, const char* message); // (inferência)

void SetStreamWriteCallback(Stream* stream, void* userData, void (*writeCallback)(Stream*))
{
    // 1. Armazena user data
    stream->writeUserData = userData;

    // 2. Define callback de escrita
    if (writeCallback == NULL) {
        stream->writeCallback = DefaultWriteCallback;
    } else {
        stream->writeCallback = writeCallback;
    }

    // 3. Verifica se já existe callback de leitura (conflito)
    if (stream->readCallback != NULL) {
        stream->readCallback = NULL; // Reseta callback de leitura
        LogMessage(stream, "It's an error to set both read d..."); // String truncada no original
        LogMessage(stream, "same structure__Resetting write__");
    }

    // 4. Reseta flag interno
    stream->internalFlag = 0;
}
```