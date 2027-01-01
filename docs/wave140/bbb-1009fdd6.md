# Relatório de Análise: `FUN_1009fdd6`

## 1. Informações Gerais
*   **Endereço:** `0x1009FDD6`
*   **Nome Provável:** `LoadSampleFromBuffer` / `DecodeAudioSample` (inferência)
*   **Convenção de Chamada:** `__cdecl` / `__stdcall` (comum em Blitz3D/BBB3D, passa ponteiro em registrador/pilha)
*   **Retorno:** `BOOL` / `int` (0 = Falha, 1 = Sucesso)

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` / `unsigned short **` | **Ponteiro para ponteiro de buffer** (cursor de leitura). Aponta para o início dos dados do sample no buffer de arquivo/pacote. Atualizado para posição pós-leitura. |

## 3. Variáveis Globais / Estruturas (Offsets)
| Endereço | Nome (Original) | Tipo Provável | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `0x1010D6B4` | `DAT_1010d6b4` | `void *` / `TSample *` | Handle/ponteiro para o **sample de áudio recém-criado** (retorno do allocator). |
| `0x1010D6B8` | `DAT_1010d6b8` | `void *` / `TSample *` | **Sample ativo/global atual** (recebe o valor de `DAT_1010d6b4` em sucesso). |
| `0x1010D6BC` | `DAT_1010d6bc` | `int` / `DWORD` | **Flag/Estado/Contador** do sample ativo. Setado para `0x20` (32) em sucesso. (inferência: flags de loop, formato, ou refcount). |

## 4. Chamadas Importantes
| Endereço | Função | Assinatura Estimada | Descrição |
| :--- | :--- | :--- | :--- |
| `0x10091AE1` | `FUN_10091ae1` | `void * __cdecl(int unk1, int size, char *fmt, int line)` | **Allocator de Sample**. Provavelmente `CreateSample` ou `AllocSampleMemory`. Recebe tamanho (`uVar2 + 0x400`), string de formato/debug (`s_C__dev_fmod360src_src_format_it__100eb51c`) e linha (`0x6c` = 108). |
| `0x10076400` | `FUN_10076400` | `void __cdecl(void *sample, void *src, int size)` | **Carregador/Decoder de Dados**. Copia/decodifica `size` bytes de `src` (buffer atual) para o sample `sample`. Provavelmente `DecodeSampleData` ou `LoadSampleData`. |

## 5. Passo a Passo (Lógica da Função)
1.  **Leitura do Tamanho:** Lê um `unsigned short` (2 bytes) do endereço apontado por `*param_1`. Este valor é o **tamanho dos dados brutos do sample** (`uVar2`).
2.  **Avanço do Cursor (Header):** Incrementa `*param_1` em 2 bytes (tamanho do `ushort`), pulando o campo de tamanho lido no passo 1.
3.  **Alocação do Sample:** Chama `FUN_10091ae1` solicitando memória para o sample.
    *   Tamanho solicitado = `uVar2 + 0x400` (1024 bytes extras para header/estrutura interna FMOD/Blitz3D).
    *   Passa info de debug (arquivo `format.it`, linha 108).
4.  **Verificação de Falha:** Se retorno for `NULL` (0), zera `EAX` e retorna **Falha (0)**.
5.  **Carregamento dos Dados:** Chama `FUN_10076400` passando:
    *   Handle do sample alocado (`DAT_1010d6b4`).
    *   Ponteiro atual do buffer (`*param_1`, agora apontando para o payload de áudio).
    *   Tamanho do payload (`uVar2`).
6.  **Atualização do Cursor (Payload):** Avança `*param_1` em `uVar2` bytes, posicionando no próximo chunk/arquivo.
7.  **Atualização de Estado Global:**
    *   `DAT_1010d6bc` = `0x20` (Seta flag/estado do sample ativo).
    *   `DAT_1010d6b8` = `DAT_1010d6b4` (Define este sample como o "sample atual" global).
8.  **Retorno de Sucesso:** Retorna **1** (lower byte = 1, upper bytes = ponteiro do sample truncado/shiftado - padrão Blitz3D para retornar handle + bool).

## 6. Pseudocódigo Limpo (C-style)

```c
// Tipos inferidos
typedef void* HSAMPLE; // Handle interno do sample (FMOD/Blitz3D)

// Globais (Endereços reais mantidos)
HSAMPLE g_CurrentSampleHandle   = NULL; // 0x1010D6B4
HSAMPLE g_ActiveSampleGlobal    = NULL; // 0x1010D6B8
int     g_ActiveSampleState     = 0;    // 0x1010D6BC (Flags/RefCount/Mode)

// Protótipos das chamadas internas
HSAMPLE  __cdecl Sample_Alloc(int unk, int sizeBytes, const char* debugFile, int debugLine);
void     __cdecl Sample_LoadData(HSAMPLE handle, const void* srcBuffer, int sizeBytes);

/**
 * Carrega um sample de áudio a partir de um buffer de arquivo (formato IT/Mod-like).
 * 
 * @param ppBuffer Ponteiro para o cursor do buffer (IN/OUT). 
 *                 Deve apontar para: [ushort Size][byte Data...].
 *                 É avançado para após o sample lido.
 * @return 1 (Sucesso) / 0 (Falha na alocação).
 */
int __cdecl LoadSampleFromBuffer(unsigned short **ppBuffer)
{
    unsigned short dataSize;
    HSAMPLE hSample;

    // 1. Ler tamanho do sample (USHORT)
    dataSize = **ppBuffer;
    
    // 2. Avançar cursor após o tamanho (sizeof(ushort) == 2)
    *ppBuffer = *ppBuffer + 1; // Aritmética de ponteiro ushort* += 1 -> +2 bytes

    // 3. Alocar estrutura do sample (+0x400 bytes overhead para header FMOD/Blitz)
    //    String de debug: "C:\\dev\\fmod360\\src\\src\\format.it", Linha 108 (0x6C)
    hSample = Sample_Alloc(0, dataSize + 0x400, "C:\\dev\\fmod360\\src\\src\\format.it", 0x6C);
    
    g_CurrentSampleHandle = hSample; // DAT_1010d6b4

    if (hSample == NULL)
    {
        return 0; // Falha na alocação
    }

    // 4. Copiar/Decodificar dados de áudio para o sample
    Sample_LoadData(hSample, *ppBuffer, dataSize);

    // 5. Avançar cursor do buffer após os dados de áudio
    //    *ppBuffer é ushort*, então cast para byte* para aritmética correta ou:
    *ppBuffer = (unsigned short*)((char*)*ppBuffer + dataSize);

    // 6. Atualizar estado global do sample ativo
    g_ActiveSampleState  = 0x20;          // DAT_1010d6bc = 32 (Flag: Loaded/Ready/LoopMode?)
    g_ActiveSampleGlobal = hSample;       // DAT_1010d6b8 = hSample

    // 7. Retorno Blitz3D típico: (Handle >> 8) | 1  ->  EAX != 0 indica sucesso
    return 1; 
}
```

## 7. Observações e Inferências
*   **Formato do Buffer:** O buffer de entrada segue padrão **Length-Prefixed**: `[USHORT Length][BYTE Data[Length]]`.
*   **Overhead `+0x400`:** Indica que a estrutura interna do sample (provavelmente `TSample` do Blitz3D ou `FMOD_SAMPLE`) reserva 1KB para metadados/cabeçalho antes dos dados de PCM.
*   **String de Debug:** `s_C__dev_fmod360src_src_format_it__100eb51c` confirma uso de **FMOD 3.60** (ou similar) e parser de formato **Impulse Tracker (.IT)** compilado em `format.it` (linha 108).
*   **Globais `DAT_1010d6b8` / `DAT_1010d6bc`:** Sugerem um sistema de "Sample Ativo Único" ou stack de samples onde o último carregado torna-se o corrente para reprodução imediata.
*   **Retorno `CONCAT31`:** O código assembly retorna o ponteiro shiftado 8 bits à direita ORado com 1. Em C alto nível, a função costuma ser tratada como retornando `int` (BOOL), mas o handle fica disponível na global `DAT_1010d6b4`.