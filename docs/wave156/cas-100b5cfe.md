# Relatório de Análise: `FUN_100b5cfe`

## 1. Informações Gerais
*   **Endereço:** `0x100b5cfe`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D).
*   **Nome Provável:** `AtualizarEntidadeOuCamera` / `ProcessarAtualizacaoFrame` (inferência baseada no padrão de atualização de ponteiro no offset `0x110` e verificações de flags).
*   **Tipo de Retorno:** `void`

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` / `Entity*` | `this` / `entidade` | Ponteiro para a estrutura principal da entidade/objeto (tamanho mínimo > `0x11c`). |
| `param_2` | `undefined4` | `arg1` / `tempoDelta` | Parâmetro genérico (provavelmente `float` tempo de frame ou matriz de view). |
| `param_3` | `undefined4` | `arg2` / `cameraPtr` | Parâmetro genérico (provavelmente ponteiro para câmera ou contexto de render). |

## 3. Estruturas e Offsets (Inferidos do `param_1`)
> **Nota:** A estrutura não possui nome real no binário. Offset base = `param_1`.

| Offset | Tipo | Tamanho | Nome Sugerido | Uso na Função |
| :--- | :--- | :--- | :--- | :--- |
| `+0x6c` | `uint32_t` | 4 bytes | `flags_estado` / `render_flags` | Verifica se bits `0x300` (bits 8 e 9) estão **ambos** setados. |
| `+0x6d` | `uint8_t` | 1 byte | `flags_misc` / `status_byte` | Verifica se bit `0x08` (bit 3) está setado. |
| `+0x110` | `uint32_t*` / `void*` | 4 bytes | `ptr_componente_atualizavel` / `subsistema_ptr` | Ponteiro lido, passado para `FUN_100bb05e` e atualizado com o retorno. |
| `+0x11c` | `uint8_t` | 1 byte | `flags_tipo` / `entidade_tipo_flags` | Verifica se bit `0x20` (bit 5) está setado para decidir branch de validação. |

## 4. Chamadas Importantes
| Endereço | Nome / Assinatura | Descrição |
| :--- | :--- | :--- |
| `0x100bb05e` | `FUN_100bb05e(ptr, p2, p3)` | Função de atualização/processamento de subcomponente. Recebe o ponteiro em `0x110` e os args originais. Retorna novo ponteiro (ou o mesmo) para ser salvo em `0x110`. |

## 5. Lógica Passo a Passo
1.  **Verificação de Flag de Tipo (`+0x11c`):**
    *   Testa **bit 5 (`0x20`)** em `entidade_tipo_flags`.
    *   **Se FALSE (bit limpo):** Entra no bloco "Tipo Comum".
        *   Verifica **bit 3 (`0x08`)** em `status_byte` (`+0x6d`).
        *   Se bit 3 **SETADO** → **Retorna imediatamente** (Early Exit).
    *   **Se TRUE (bit setado):** Entra no bloco "Tipo Especial".
        *   Verifica **bits 8 e 9 (`0x300`)** em `render_flags` (`+0x6c`).
        *   Se **AMBOS SETADOS** (`== 0x300`) → **Retorna imediatamente** (Early Exit).
2.  **Processamento Principal (Executado se nenhum Early Exit):**
    *   Lê o ponteiro do componente em `+0x110`.
    *   Chama `FUN_100bb05e(ponteiro_componente, param_2, param_3)`.
    *   Armazena o valor de retorno de volta em `+0x110`.
3.  **Fim da Função.**

## 6. Pseudocódigo Limpo (C-style)

```c
// Estrutura inferida para contexto (inferência)
typedef struct {
    // ... outros campos ...
    uint32_t render_flags;      // +0x6C
    uint8_t  status_byte;       // +0x6D
    // ... padding/outros ...
    void*    updatable_component; // +0x110
    // ... outros ...
    uint8_t  entity_type_flags;   // +0x11C
} EntityContext;

void AtualizarEntidadeOuCamera(EntityContext* ent, void* arg1, void* arg2)
{
    // Branch 1: Entidade "Comum" (bit 5 de 0x11C = 0)
    if ((ent->entity_type_flags & 0x20) == 0) 
    {
        // Se bit 3 (0x08) em status_byte (+0x6D) está ativo, aborta.
        if ((ent->status_byte & 0x08) != 0) 
        {
            return;
        }
    }
    // Branch 2: Entidade "Especial" (bit 5 de 0x11C = 1)
    else 
    {
        // Se bits 8 e 9 (0x300) em render_flags (+0x6C) estão AMBOS ativos, aborta.
        if ((ent->render_flags & 0x300) == 0x300) 
        {
            return;
        }
    }

    // Atualiza o componente/sub-sistema apontado em +0x110
    // FUN_100bb05e provavelmente processa animação, física ou render específico.
    ent->updatable_component = FUN_100bb05e(ent->updatable_component, arg1, arg2);
}
```

## 7. Observações Finais
*   A função atua como um **guardião de atualização** (*update guard*), filtrando quais entidades devem processar seu subcomponente (`+0x110`) baseado em flags de estado/tipo.
*   O ponteiro em `+0x110` sugere um padrão de **Composição/Delegação** (ex: `Entity` tem um `Controller*` ou `Animator*` que é atualizado aqui).
*   `FUN_100bb05e` retorna `undefined4` (ponteiro/handle), indicando que o subcomponente pode ser trocado ou recriado durante a atualização (ex: troca de estado de IA, troca de mesh).