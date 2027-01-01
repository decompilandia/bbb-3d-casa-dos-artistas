# Relatório de Análise: `FUN_100b78ae`

## 1. Informações Gerais
*   **Endereço:** `0x100b78ae`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__thiscall` (recebe `this` em `param_1`).
*   **Tipo de Retorno:** `void`

## 2. Assinatura Provável
```cpp
void ResetEntityState(Entity* this); // (inferência)
```
*   **Parâmetro:**
    *   `param_1` (`Entity*`): Ponteiro para a estrutura principal da entidade/objeto de jogo (`this`).

## 3. Análise Passo a Passo
1.  **Recupera Subestrutura:** Lê o ponteiro no offset `0x194` de `param_1` e armazena em `iVar1`. Isso sugere uma subestrutura aninhada (ex: dados de física, IA, animação ou estado específico).
2.  **Zera Offsets na Entidade Principal (`param_1`):**
    *   Offset `0xC4`: Definido como `0` (inteiro/ponteiro).
    *   Offset `0x7C`: Definido como `0` (inteiro/ponteiro).
    *   Offset `0x17C`: Definido como `0` (inteiro/ponteiro).
3.  **Zera Offsets na Subestrutura (`iVar1`):**
    *   Offset `0xC`: Definido como `0` (byte/boolean).
    *   Offset `0xD`: Definido como `0` (byte/boolean).
    *   Offset `0x14`: Definido como `0` (inteiro/ponteiro).
    *   Offset `0xA0`: Definido como `0` (inteiro/ponteiro).
4.  **Retorno:** Função termina sem valor de retorno.

## 4. Estruturas e Offsets (Mapeamento de Memória)

### Estrutura Principal: `Entity` (base `param_1`)
| Offset | Tipo | Descrição (Inferida) |
| :--- | :--- | :--- |
| `0x7C` | `int*` / `void*` | Ponteiro/Contador genérico (zerado). |
| `0xC4` | `int*` / `void*` | Ponteiro/Contador genérico (zerado). |
| `0x17C` | `int*` / `void*` | Ponteiro/Contador genérico (zerado). |
| `0x194` | `SubState*` | **Ponteiro para subestrutura de estado** (acessada como `iVar1`). |

### Subestrutura: `SubState` (base `iVar1` = `*(param_1 + 0x194)`)
| Offset | Tipo | Descrição (Inferida) |
| :--- | :--- | :--- |
| `0xC` | `char` / `bool` | Flag de estado 1 (ex: `isActive`, `isGrounded`, `flag1`). |
| `0xD` | `char` / `bool` | Flag de estado 2 (ex: `isMoving`, `flag2`). |
| `0x14` | `int` / `float*` | Valor inteiro ou ponteiro (zerado). |
| `0xA0` | `int` / `float*` | Valor inteiro ou ponteiro (zerado). |

## 5. Chamadas Importantes
*   **Nenhuma chamada de função externa identificada.** A função realiza apenas escrita direta em memória (stores).

## 6. Pseudocódigo Limpo

```cpp
// Estruturas inferidas para clareza
struct SubState {      // Tamanho mínimo: 0xA4 bytes
    char padding_0[0xC];
    bool flag_0C;      // Offset 0xC
    bool flag_0D;      // Offset 0xD
    char padding_E[0x6];
    int  value_14;     // Offset 0x14
    char padding_18[0x88];
    int  value_A0;     // Offset 0xA0
};

struct Entity {        // Tamanho mínimo: 0x198 bytes
    char padding_0[0x7C];
    void* ptr_7C;      // Offset 0x7C
    char padding_80[0x44];
    void* ptr_C4;      // Offset 0xC4
    char padding_C8[0xB4];
    void* ptr_17C;     // Offset 0x17C
    char padding_180[0x14];
    SubState* pState;  // Offset 0x194
};

void ResetEntityState(Entity* entity) // FUN_100b78ae
{
    if (!entity) return; // (inferência: verificação de segurança padrão)

    SubState* state = entity->pState; // *(entity + 0x194)

    // Zera ponteiros/valores na entidade principal
    entity->ptr_C4  = nullptr; // *(entity + 0xC4) = 0
    entity->ptr_7C  = nullptr; // *(entity + 0x7C) = 0
    entity->ptr_17C = nullptr; // *(entity + 0x17C) = 0

    // Zera estado na subestrutura (se válida)
    if (state) { // (inferência: código original não checa nulo, mas acesso direto implica validade)
        state->flag_0C  = false; // *(state + 0xC) = 0
        state->flag_0D  = false; // *(state + 0xD) = 0
        state->value_14 = 0;     // *(state + 0x14) = 0
        state->value_A0 = 0;     // *(state + 0xA0) = 0
    }
}
```

## 7. Observações Finais
*   **Propósito:** A função aparenta ser uma rotina de **reset/inicialização de estado** ("Reset/Initialize State"). Prepara a entidade para um novo ciclo de vida (spawn, respawn, mudança de nível ou reinício de fase), limpando referências (ponteiros) e flags de controle.
*   **Segurança:** O código original **não verifica se `iVar1` (offset `0x194`) é nulo** antes de desreferenciar. Se `pState` for nulo, causará *Access Violation*. O pseudocódigo acima adiciona a checagem `(inferência)`.
*   **Contexto Blitz3D:** Em jogos Blitz3D compilados (BBB3D), esse padrão é comum em funções `Type`/`Entity` de inicialização (`Create`) ou reset (`ResetEntity`).