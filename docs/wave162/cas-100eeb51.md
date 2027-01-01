# Relatório de Análise: `FUN_100eeb51`

## 1. Informações Gerais
*   **Endereço:** `0x100eeb51`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D).
*   **Nome Provável:** `ParseIntVector4AndGetEntity` (inferência) / `ReadFourIntsAndFindEntity` (inferência)
*   **Retorno:** `bool` (Sucesso/Falha)

## 2. Assinatura e Parâmetros
```c
bool FUN_100eeb51(undefined4 param_1, int *param_2);
```

| Parâmetro | Tipo Original | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` | `streamHandle` / `fileHandle` / `bbBank` | Handle de origem de dados (arquivo, bank, stream de rede). Usado como contexto nas funções chamadas. |
| `param_2` | `int *` | `outEntityHandle` | Ponteiro para saída. Recebe o handle/ID da entidade encontrada (ou -1 em falha). |

## 3. Variáveis Locais (Stack Frame)
| Offset (EBP) | Tamanho | Tipo Original | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `-0x14` | 4 bytes | `undefined1 [4]` | `outVal1` | Buffer para o 1º inteiro lido (`%d`). |
| `-0x10` | 4 bytes | `undefined1 [4]` | `outVal2` | Buffer para o 2º inteiro lido (`%d`). |
| `-0x0c` | 4 bytes | `undefined1 [4]` | `outVal3` | Buffer para o 3º inteiro lido (`%d`). |
| `-0x08` | 4 bytes | `undefined1 [4]` | `outVal4` | Buffer para o 4º inteiro lido (`%d`). |
| `-0x04` | 4 bytes | `int` | `parseCount` / `iVar1` | Retorno da função de parsing (qtd itens lidos) e depois retorno da busca de entidade. |

> **Nota:** `undefined1 [4]` indica variáveis de 32 bits (provavelmente `int`), alocadas como arrays de bytes pelo descompilador devido à passagem por referência (`&local_xx`).

## 4. Globais, Estruturas e Constantes
*   **String de Formato:** `s__d__d__d__d_1012345c` (Endereço `0x1012345c`)
    *   Formato: `"%d %d %d %d"` (inferência baseada no padrão `%d` repetido 4 vezes).
    *   Espera 4 inteiros decimais separados por whitespace.
*   **Nenhuma estrutura complexa (struct) acessada diretamente** nesta função. Os dados lidos são consumidos imediatamente pela chamada seguinte.

## 5. Chamadas Importantes (Callees)

| Endereço | Nome Original | Nome Provável / Descrição | Convenção / Observações |
| :--- | :--- | :--- | :--- |
| `0x100f8add` | `FUN_100f8add` | `bbScanf` / `Stream_ReadFormatted` / `Bank_ReadInts` | **Crítica.** Lê 4 inteiros do `param_1` usando a string de formato. Retorna contagem de itens lidos com sucesso. |
| `0x100aa362` | `FUN_100aa362` | `FindEntityByID` / `GetEntityFromIndex` / `bbEntityFromHandle` | **Crítica.** Recebe `param_1` (contexto) e procura uma entidade. Retorna handle/ponteiro da entidade ou `-1` se não encontrada. **Observação:** Não recebe os 4 inteiros lidos como argumentos explícitos; presume-se que use estado global, contexto no `param_1`, ou que os valores lidos foram armazenados globalmente pela função de parsing (inferência). |

## 6. Passo a Passo (Lógica da Função)

1.  **Parsing de Entrada:** Chama `FUN_100f8add` passando o handle `param_1`, a string de formato `"%d %d %d %d"` e os endereços das 4 variáveis locais (`local_14` a `local_8`).
2.  **Validação de Leitura:** Verifica se o retorno (`iVar1`) é **menor que 4**.
    *   Se sim: Falha no parsing (EOF, formato inválido, dados insuficientes). Retorna `false` (0).
3.  **Busca de Entidade:** Chama `FUN_100aa362(param_1)`.
    *   **Inferência:** Esta função provavelmente usa um dos 4 inteiros lidos (ex: o primeiro como ID/Index) armazenado em estado global ou no contexto `param_1` pela rotina de parsing, pois não há passagem de parâmetros dos valores lidos.
4.  **Armazenamento do Resultado:** Salva o retorno da busca (`iVar1`) no ponteiro de saída `*param_2`.
5.  **Verificação Final:** Retorna `true` (1) se o handle da entidade **não for -1** (entidade válida encontrada), caso contrário `false` (0).

## 7. Pseudocódigo Limpo (Reconstruído)

```c
// Tipos assumidos para clareza (inferência)
typedef void* BBStream;      // ou BBBank, BBFile
typedef int BBEntity;        // Handle de entidade Blitz3D (-1 = null)
typedef bool BBBool;

// Protótipos das chamadas internas (inferência)
int  bbScanf(BBStream stream, const char* fmt, int* out1, int* out2, int* out3, int* out4);
BBEntity bbFindEntity(BBStream stream); // Usa contexto/estado interno para achar entidade

BBBool ParseIntVector4AndGetEntity(BBStream stream, BBEntity* outEntity)
{
    int val1, val2, val3, val4;
    int itemsRead;
    BBEntity foundEntity;

    // 1. Tenta ler 4 inteiros do stream ("%d %d %d %d")
    // Endereço da string de formato: 0x1012345c
    itemsRead = bbScanf(stream, "%d %d %d %d", &val1, &val2, &val3, &val4);

    // 2. Falha se não leu os 4 inteiros esperados
    if (itemsRead < 4)
    {
        return FALSE; // 0
    }

    // 3. Tenta obter entidade baseada no contexto/estado (provavelmente usando val1 como ID)
    // Endereço: 0x100aa362
    foundEntity = bbFindEntity(stream);

    // 4. Retorna handle da entidade (ou -1) via ponteiro de saída
    *outEntity = foundEntity;

    // 5. Sucesso apenas se entidade válida (diferente de -1)
    return (foundEntity != -1);
}
```

## 8. Observações Finais / Inferências Críticas
1.  **Descarte de Dados Lidos (Inferência Forte):** A função lê **4 inteiros** (`val1` a `val4`) mas **não os passa** para `FUN_100aa362`. Isso implica que:
    *   `FUN_100f8add` (scanf) armazena o resultado em variáveis globais/estáticas do motor (ex: `g_lastReadInts[4]`).
    *   `FUN_100aa362` consome essas variáveis globais.
    *   **Ou** `param_1` é um objeto/contexto que armazena o estado do parsing internamente.
    *   **Ou** apenas o **primeiro inteiro (`val1`)** é relevante (ID da entidade) e os outros 3 são lidos para avançar o cursor do stream/descartados (menos provável dado o custo da chamada).
2.  **Formato da String:** O endereço `0x1012345c` contém `s__d__d__d__d`. Em C, `__d` costuma representar `%d` em strings de formato wide/obfuscadas ou apenas um artefato do descompilador para `%d %d %d %d`.
3.  **Retorno -1:** Padrão clássico Blitz3D (`Null` / `0` em handles brutos muitas vezes mapeia para `-1` em wrappers C++ ou vice-versa). A checagem `!= -1` confirma que `-1` é o sentinela de "Entidade Inválida/Não Encontrada".