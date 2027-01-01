## Relatório de Análise: `FUN_100efff1`

### 1. Nome Provável
**`EntitySetVisible`** ou **`ShowEntity`** (inferência)
*   **Justificativa:** Função *wrapper* que chama a implementação principal (`FUN_100efee4`) forçando o terceiro parâmetro (estado/flag) para `0` (geralmente "Visível" ou "True" em lógica booleana invertida comum em engines Blitz3D, ou índice de estado específico).

---

### 2. Parâmetros
| Ordem | Tipo (Ghidra) | Nome Sugerido | Significado Provável |
| :--- | :--- | :--- | :--- |
| 1 | `undefined4` | `entityHandle` | Handle/ponteiro da entidade (Blitz3D `TEntity` ou similar). |
| 2 | `undefined4` | `cameraOrMask` | Handle da câmera (para visibilidade seletiva) ou máscara de renderização (inferência). |

> **Nota:** `undefined4` equivale a `int` (32 bits) ou ponteiro genérico na arquitetura x86.

---

### 3. Passo a Passo
1.  **Entrada:** Recebe `entityHandle` e `cameraOrMask`.
2.  **Chamada Interna:** Invoca `FUN_100efee4` passando os dois parâmetros recebidos **mais uma constante `0`** como terceiro argumento.
3.  **Retorno:** Retorna ao chamador (void).

---

### 4. Globais / Estruturas (Offsets)
*   **Nenhum acesso direto** a globais ou estruturas identificado nesta função.
*   A lógica de manipulação de estrutura (ex: `entity->flags`, `entity->renderMask`) ocorre dentro de `FUN_100efee4`.

---

### 5. Chamadas Importantes
| Endereço | Função | Convenção | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100efee4` | `FUN_100efee4` | `cdecl` (inferência) | **Implementação central** de definição de visibilidade/estado. Recebe 3 args: Entidade, Câmera/Máscara, Estado/Flag. |

---

### 6. Pseudocódigo Limpo (C)

```c
// Wrapper para definir entidade como visível (estado = 0)
void EntitySetVisible(int entityHandle, int cameraOrMask)
{
    // Chama a rotina interna forçando o estado 'visible' (0)
    EntitySetVisibilityInternal(entityHandle, cameraOrMask, 0);
    return;
}

// Assinatura inferida da função chamada (FUN_100efee4)
/*
void EntitySetVisibilityInternal(int entityHandle, int cameraOrMask, int stateFlag);
    // stateFlag: 0 = Visível, 1 = Oculto (ou vice-versa, dependendo da engine)
*/
```

---

### 7. Observações Finais
*   Padrão clássico de **função de conveniência (helper)** em Blitz3D: expõe uma ação semântica clara (`Show`/`SetVisible`) ocultando a complexidade de flags numéricas da API interna.
*   O valor `0` hardcoded sugere que a engine usa `0` para "Ativo/Visível" e `1` (ou não-zero) para "Inativo/Oculto" — ou que `0` seleciona o "layer" ou "câmera" padrão. Verificar `FUN_100efee4` para confirmar semântica exata. (inferência)