# Relatório de Análise: `FUN_1005fdf0`

## 1. Informações Gerais
*   **Endereço:** `0x1005FDF0`
*   **Convenção de Chamada:** `cdecl` (sem parâmetros formais, usa registradores/pilha para locais).
*   **Tipo de Retorno:** `uint` (32 bits sem sinal).
*   **Nome Provável (inferência):** `ReadAndSwapStreamDword` / `Stream_ReadUInt32_BE` — Lê 1 DWORD (4 bytes) de um stream, realiza troca de endianness (Big-Endian para Little-Endian ou vice-versa) e retorna o valor.

## 2. Parâmetros
*   **Nenhum parâmetro explícito** na assinatura.
*   **Dependências Implícitas (Globais):**
    *   `DAT_1012bf40` — Provavelmente um handle/ponteiro para o objeto **Stream** ou **Arquivo** ativo (contexto de leitura).
    *   `DAT_1012bf38` — Provavelmente um handle/ponteiro para um objeto **Buffer**, **BitStream** ou estado de parsing auxiliar.

## 3. Variáveis Locais
| Variável | Tipo | Uso Provável |
| :--- | :--- | :--- |
| `local_8` | `uint` | Buffer temporário para armazenar os 4 bytes lidos do stream (raw). |
| `local_c` | `int` | Posição/offset atual no stream ou buffer auxiliar (resultado de `FUN_1009c946`). |
| `local_4` | `int` | Offset relativo ou tamanho lido/calculado (usado para atualizar `local_c`). |
| `iVar1` | `int` | Código de retorno (sucesso/falha) da operação de leitura. |

## 4. Globais e Estruturas (Offsets)
| Símbolo | Endereço | Descrição (inferência) |
| :--- | :--- | :--- |
| `DAT_1012bf40` | `0x1012BF40` | **Stream Context** — Ponteiro global para a estrutura de I/O (arquivo, memória, rede). Passado como `this`/`context` para `FUN_1009cac9` e `FUN_1009c946`. |
| `DAT_1012bf38` | `0x1012BF38` | **Parser State / Bit Buffer** — Ponteiro global para estrutura de estado de leitura bit-a-bit ou buffer secundário. Passado para `FUN_10086940`. |

## 5. Chamadas Importantes
| Endereço | Função | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `0x1009CAC9` | `FUN_1009cac9` | `int ReadBytes(void* dest, int size, int count, void* stream)` | Lê `count` elementos de `size` bytes do `stream` para `dest`. Retorna 0 em falha/EOF. |
| `0x1009C946` | `FUN_1009c946` | `int Stream_Tell(void* stream)` | Retorna a posição atual (offset) do cursor no `stream`. |
| `0x10086940` | `FUN_10086940` | `void BitBuffer_SeekOrSkip(void* bitbuf, int mode, int* pos)` | Atualiza o estado do buffer de bits (`bitbuf`) com base na nova posição `pos`. `mode=1` sugere "Seek Absolute" ou "Sync". |

## 6. Passo a Passo (Lógica da Função)
1.  **Tentativa de Leitura:** Chama `FUN_1009cac9` para ler **1 elemento de 8 bytes** (parâmetros: `&local_8`, `8`, `1`, `stream`) para o buffer `local_8`.
    *   *Nota:* `local_8` é `uint` (4 bytes), mas pede-se para ler 8 bytes. Isso sugere **buffer overflow intencional** (escrita em `local_8` + `local_4` na pilha) ou que `local_8`/`local_4` formam um `uint64` temporário. O retorno em `local_8` (32 bits) indica que apenas a parte baixa (ou alta) é usada, ou que a leitura real é de 4 bytes e o `size=8` é um artefato/bug do decompilador/tipo original.
    *   Se a leitura falhar (`iVar1 == 0`), retorna `0` imediatamente.
2.  **Obter Posição Atual:** Chama `FUN_1009c946(stream)` para obter o offset atual do stream após a leitura. Armazena em `local_c`.
3.  **Ajustar Posição:** Soma `local_4` (provavelmente bytes lidos ou offset relativo contido nos dados lidos/estado anterior) a `local_c`.
4.  **Sincronizar Buffer Secundário:** Chama `FUN_10086940(bitbuf, 1, &local_c)` para reposicionar o buffer de bits/parser para a nova posição calculada.
5.  **Troca de Endianness (Byte Swap):** Realiza manipulação bit-a-bit em `local_8` para inverter a ordem dos 4 bytes (Big Endian <-> Little Endian).
    *   Expressão: `((local_8 & 0xFF00) | (local_8 << 0x10) | (local_8 >> 0x10 & 0xFF)) << 8 | (local_8 >> 0x18)`
    *   Equivale a: `Byte3 Byte2 Byte1 Byte0` -> `Byte0 Byte1 Byte2 Byte3`.
6.  **Retorno:** Retorna o valor com bytes invertidos.

## 7. Pseudocódigo Limpo

```c
// Inferência: Lê um UInt32 Big-Endian do stream principal, sincroniza buffer de bits e retorna como Little-Endian (host).
uint32_t Stream_ReadUInt32_BE_Sync(void)
{
    // Estrutura local para capturar 64 bits (inferência: size=8 na chamada real)
    // O decompilador separou em local_8 (low 32b) e local_4 (high 32b/offset).
    uint64_t raw_read_buffer; // Mapeia local_8 + local_4 na pilha
    uint32_t raw_dword;       // Mapeia local_8 (parte baixa usada no retorno)
    int32_t stream_pos;       // Mapeia local_c
    int32_t read_status;

    // 1. Ler 8 bytes do stream global (DAT_1012bf40)
    // Aviso: 'raw_read_buffer' tem 8 bytes. Se a struct da pilha for apenas 2x int32, isso escreve em local_8 e local_4.
    read_status = Stream_ReadRaw(DAT_1012bf40, &raw_read_buffer, 8, 1);
    
    if (read_status == 0) 
    {
        return 0; // Falha na leitura / EOF
    }

    // raw_dword agora contém os 4 primeiros bytes lidos (Little Endian na memória x86)
    // local_4 contém os 4 bytes seguintes (ou lixo/offset se a leitura foi curta)

    // 2. Obter posição atual do stream (após ler 8 bytes)
    stream_pos = Stream_Tell(DAT_1012bf40);

    // 3. Ajustar posição com valor contido em local_4 (inferência: offset relativo ou tamanho do chunk lido)
    stream_pos += (int32_t)raw_read_buffer >> 32; // Acesso a local_4 via high 32 bits do buffer

    // 4. Sincronizar buffer de bits/parser global (DAT_1012bf38) para nova posição
    // Modo 1 = Seek Absolute / Sync Position
    BitBuffer_Seek(DAT_1012bf38, 1, &stream_pos);

    // 5. Converter Endianness dos 4 bytes úteis (local_8) : BE -> LE
    // Entrada (memória): [B0, B1, B2, B3] (B0 = byte menos significativo lido primeiro do stream BE)
    // Saída desejada:    [B3, B2, B1, B0] (Valor numérico correto)
    uint32_t val = (uint32_t)raw_read_buffer; // Cast para 32 bits (local_8)
    
    val = ((val & 0x0000FF00) << 8) |       // B1 -> pos B2
          ((val & 0x00FF0000) >> 8) |       // B2 -> pos B1
          ((val & 0xFF000000) >> 24) |      // B3 -> pos B0
          ((val & 0x000000FF) << 24);       // B0 -> pos B3
          
    // Equivalente à expressão original ofuscada:
    // return ((val & 0xff00) | (val << 0x10) | (val >> 0x10 & 0xff)) << 8 | (val >> 0x18);

    return val;
}
```

## 8. Observações Finais
*   **Tamanho da Leitura:** A chamada `FUN_1009cac9(..., 8, 1, ...)` lendo 8 bytes para uma variável local de 4 bytes (`uint local_8`) implica **corrupção de pilha controlada** (escrita em `local_4` adjacente). O código usa `local_4` logo após (`local_c = local_c + local_4`), confirmando que `local_4` recebe os **bytes 4-7** da leitura. (inferência forte).
*   **Semântica de `local_4`:** Como `local_4` é somado à posição do stream (`Stream_Tell`), ele atua como um **tamanho de payload** ou **offset relativo** contido no header lido (bytes 4-7).
*   **Endianness:** A rotina de swap assume que o stream armazena dados em **Big Endian** (comum em formatos de rede/arquivos antigos como Blitz3D `.b3d` chunks) e o host é **Little Endian** (x86).
*   **Sincronização:** A chamada `FUN_10086940` sugere uma arquitetura de **dual stream**: um stream de bytes brutos (`DAT_1012bf40`) e um leitor de bits/tokens (`DAT_1012bf38`) que deve ser mantido alinhado manualmente.