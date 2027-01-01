# Relatório de Análise: `FUN_100cba0a`

## 1. Informações Gerais
*   **Endereço:** `0x100cba0a`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), recebe 1 argumento inteiro/ponteiro.
*   **Retorno:** `uint` (valor numérico não assinado, 32 bits).
*   **Nome Provável:** `CalcularValorComModificadores` ou `ObterPontuacaoAjustada` **(inferência)**. A função busca um objeto via ID/ponteiro, verifica flags de estado e aplica divisões por 2 (shifts right) condicionais a um valor base.

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` | Ponteiro para uma estrutura de contexto/entidade (provavelmente `Entity*` ou `GameContext*`). O campo no offset `0x10` é usado como argumento para `FUN_100c5798`. |

## 3. Variáveis Locais
| Nome (Original) | Tipo | Offset (Stack) | Descrição |
| :--- | :--- | :--- | :--- |
| `local_10` | `undefined4` (uint32) | `-0x10` | Inicializado com valor `4`. Passado por referência para `DAT_10100360`. **(inferência: buffer de entrada/saída ou struct de parâmetros)** |
| `local_c` | `uint` | `-0xc` | **Não inicializado explicitamente antes do uso.** Recebe valor modificado por `DAT_10100360` (escrita no endereço `&local_10 + 0xc` implica escrita em `local_c` se stack contíguo). Usado para cálculos finais. **(inferência: variável de saída da callback/global)** |

## 4. Globais e Estruturas (Offsets)

### Globais
| Endereço | Símbolo (Ghidra) | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x10100360` | `DAT_10100360` | `void (*)(void*, void*, int)` | Ponteiro de função (callback/hook). Chamada com `(DAT_10138960, &local_10, 0xc)`. |
| `0x10138960` | `DAT_10138960` | `void*` | Contexto global/estado do jogo passado como primeiro argumento para a callback. |

### Estrutura Apontada por `FUN_100c5798` (Retorno `uVar1`)
| Offset | Tipo | Flags/Bits | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x124` | `byte` | `0x10` (bit 4) | Flag "Metade 1". Se setada, `local_c >>= 1`. |
| `+0x124` | `byte` | `0x40` (bit 6) | Flag "Metade 2". Se setada, `uVar2 = local_c >> 1` (sobrescreve anterior). |

### Estrutura `param_1`
| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x10` | `uint` / `void*` | ID ou ponteiro passado para `FUN_100c5798` (provavelmente `entity_id` ou `ptr_componente`). |

## 5. Chamadas Importantes
1.  **`FUN_100c5798(*(undefined4 *)(param_1 + 0x10))`**
    *   Busca um objeto/estrutura interna usando um handle/ID extraído de `param_1`.
    *   Retorna `0` se não encontrado (guarda early-exit).
2.  **`(*DAT_10100360)(DAT_10138960, &local_10, 0xc)`**
    *   Executa callback global.
    *   `arg1`: Contexto global (`DAT_10138960`).
    *   `arg2`: Ponteiro para stack local (`&local_10`), tamanho implícito `0xc` (12 bytes). Provavelmente preenche `local_10` (4 bytes) e `local_c` (4 bytes) e talvez mais 4 bytes.
    *   **Efeito Colateral Crítico:** Inicializa `local_c` (que era lixo de stack).

## 6. Passo a Passo (Lógica)
1.  **Busca Objeto:** Chama `FUN_100c5798` com o valor em `param_1 + 0x10`. Salva resultado em `uVar1`.
2.  **Verificação Nulo:** Se `uVar1 == 0`, pula bloco principal e retorna `0` (valor inicial de `uVar2`).
3.  **Prepara Argumentos:** Define `local_10 = 4`.
4.  **Callback Global:** Chama função ponteiro `DAT_10100360` com contexto global `DAT_10138960` e buffer local `&local_10` (tamanho 12). **Isso popula `local_c`.**
5.  **Flag 0x10 (Bit 4):** Verifica `*(byte *)(uVar1 + 0x124) & 0x10`. Se verdadeiro: `local_c = local_c / 2` (shift right 1).
6.  **Flag 0x40 (Bit 6):** Verifica `*(byte *)(uVar1 + 0x124) & 0x40`. Se verdadeiro: `uVar2 = local_c / 2`. **Nota:** Isso sobrescreve o resultado do passo 5 em `uVar2`, mas `local_c` em memória permanece com o valor do passo 5.
7.  **Retorno:** Retorna `uVar2` (valor final calculado).

## 7. Pseudocódigo Limpo (C)

```c
// Tipos inferidos para clareza
typedef struct {
    uint8_t flags_0x124; // Offset 0x124
    // ... outros campos
} GameObject_t; // Inferido: retorno de FUN_100c5798

typedef struct {
    uint32_t field_0x10; // Handle/ID para busca
    // ... outros campos
} Context_t; // Inferido: param_1

// Protótipos das externas
uint32_t FUN_100c5798(uint32_t handle);
void __cdecl GlobalCallback_10100360(void* global_context, void* buffer, int size); // DAT_10100360
extern void* GlobalContext_10138960; // DAT_10138960

uint32_t CalcularValorComModificadores(Context_t* ctx)
{
    uint32_t result = 0;
    GameObject_t* obj = (GameObject_t*)FUN_100c5798(ctx->field_0x10);

    if (obj != NULL)
    {
        // Buffer local para callback (12 bytes = 3 x uint32)
        // layout inferido: [0] = input_val (4), [4] = padding?, [8] = output_val (local_c)
        uint32_t input_val = 4;      // local_10
        uint32_t padding = 0;        // inferido para alinhamento/tamanho 0xc
        uint32_t output_val = 0;     // local_c (não inicializado)

        // Chama callback global que popula 'output_val'
        GlobalCallback_10100360(GlobalContext_10138960, &input_val, 12);

        // Aplica modificadores baseados em flags do objeto (offset 0x124)
        // Flag 0x10: Divide o valor base por 2 (modifica variável local)
        if (obj->flags_0x124 & 0x10)
        {
            output_val >>= 1; 
        }

        // Flag 0x40: Define resultado final como valor base / 2 
        // (Sobrescreve resultado anterior, ignora se 0x10 também setou output_val)
        if (obj->flags_0x124 & 0x40)
        {
            result = output_val >> 1;
        }
        else
        {
            // Se apenas 0x10 setado, resultado é output_val (já dividido)
            // Se nenhum setado, resultado é output_val (original da callback)
            result = output_val;
        }
    }

    return result;
}
```

## 8. Observações Críticas / Riscos
1.  **`local_c` não inicializado:** O código original **não inicializa `local_c`** antes de chamar `DAT_10100360`. A correção depende **inteiramente** da callback escrever no offset `+8` ou `+0xc` do buffer (`&local_10`). Se a callback falhar em escrever, retorna lixo de stack.
2.  **Lógica de Flags Mutuamente Exclusivas?:** A flag `0x40` sobrescreve `uVar2` com `local_c >> 1`. Se ambas flags (`0x10` e `0x40`) estiverem setadas:
    *   `local_c` vira `val/2`.
    *   `uVar2` vira `(val/2)/2` = `val/4`.
    *   Se apenas `0x40`: `uVar2` = `val/2`.
    *   Se apenas `0x10`: `uVar2` = `val/2` (via `local_c`).
3.  **Tamanho Buffer (0xc):** A callback recebe tamanho 12. O stack tem `local_10` (4 bytes) e `local_c` (4 bytes) = 8 bytes. Há 4 bytes extras (provavelmente `local_14` ou padding não mostrado/nomeado pelo Ghidra) entre `local_10` e `local_c` ou após `local_c`. O pseudocódigo acima modela um `padding` intermediário.