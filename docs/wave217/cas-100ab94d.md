# Relatório de Análise: `FUN_100ab94d`

## 1. Informações Gerais
*   **Endereço:** `0x100ab94d`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (padrão Blitz3D/BBB3D), recebe ponteiro em registrador/pilha.
*   **Tipo de Retorno:** `undefined4` (compatível com `int`, `float` ou ponteiro genérico de 32 bits).

## 2. Nome Provável
*   **`GetObjectField_C`** ou **`Entity_GetField12`** (inferência)
*   **Razão:** A função realiza uma desreferenciação dupla (`*param_1` seguido de offset `0xc`) típica de acesso a campo de estrutura de objeto/entidade Blitz3D. O sufixo `_C` sugere retorno de um campo do tipo "int/float/pointer" genérico (undefined4).

## 3. Parâmetros
| Nome (Decompilado) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` | Ponteiro para a estrutura base do objeto/entidade (geralmente `TEntity*` ou `TObject*` no contexto Blitz3D). |

## 4. Passo a Passo (Lógica da Função)
1.  **Verificação de Nulo:** Verifica se `param_1` é diferente de `NULL` (`0x0`).
2.  **Desreferenciação Primária:** Se válido, lê o valor apontado por `param_1` (obtém o endereço da estrutura real da entidade, `vtable` ou dados).
3.  **Acesso ao Campo (Offset `0xC`):** Lê o valor de 4 bytes (`undefined4`) localizado no offset `0xC` (12 decimal) a partir do endereço obtido no passo anterior.
4.  **Retorno:** Retorna o valor lido.
5.  **Caminho Nulo:** Se `param_1` for `NULL`, retorna `0`.

## 5. Globais, Estruturas e Offsets
*   **Estrutura Alvo (Inferência):** `TEntity` / `TObject` / `TMesh` (Blitz3D BBB3D).
*   **Offset `0x0` (em `*param_1`):** Ponteiro para a estrutura de dados real da entidade (ou vtable).
*   **Offset `0xC` (12 bytes):** Campo alvo da leitura.
    *   *Contexto Blitz3D Comum (Inferência):* Em `TEntity`, offset `0xC` costuma corresponder a **`parent`** (ponteiro para entidade pai) ou **`child`** (primeiro filho), dependendo da versão/exato layout da struct `TEntity` (geralmente: `vtable` @ 0, `next` @ 4, `prev` @ 8, `parent`/`child` @ C).
    *   *Nota:* Sem o dump da estrutura (`struct TEntity`), a semântica exata do campo `@ 0xC` é uma inferência baseada em padrões conhecidos do motor.

## 6. Chamadas Importantes
*   **Nenhuma.** Função *leaf* (folha) — não chama nenhuma outra função externa ou interna visível no snippet.

## 7. Pseudocódigo Limpo

```c
// Retorna o campo no offset 0xC da estrutura apontada por param_1
// Comum para acessar 'parent' ou 'child' em TEntity (inferência)
undefined4 GetObjectField_0xC(int *pEntityPtr)
{
    // Verifica ponteiro inválido
    if (pEntityPtr == NULL) {
        return 0;
    }

    // *pEntityPtr: Endereço base da estrutura da entidade (após indireção do handle/pointer)
    // + 0xC: Offset do campo desejado (12 bytes)
    return *(undefined4 *)(*pEntityPtr + 0xC);
}
```

## 8. Observações Finais
*   A função é um *getter* simples e seguro (com checagem de null).
*   O uso de `undefined4` indica que o tipo real do campo (ponteiro, int, float) não foi resolvido pelo decompilador, mas o tamanho é 32 bits.
*   Em scripts Blitz3D/BMX, isso equivale a algo como `EntityParent(entity)` ou `EntityChild(entity)` (inferência).