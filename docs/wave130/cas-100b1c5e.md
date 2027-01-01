# Relatório de Análise: `FUN_100b1c5e`

## 1. Nome Provável
**`GetEntityRenderState`** ou **`GetMeshRenderFlags`** (inferência)
*Baseado na verificação de flag `0x80` no offset `+8` e leitura de parâmetros de renderização (offsets `0x70`, `0x74`, `0x78`) de uma estrutura de entidade/malha.*

---

## 2. Parâmetros
| Reg/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` | `context` / `unused` | Verificado se não-nulo, mas não utilizado no corpo (inferência: contexto de dispositivo/engine). |
| `param_2` | `int` | `pEntity` / `pMesh` | Ponteiro para estrutura de objeto (entidade/malha). Deve ter flag `0x80` ativa em `+8`. |
| `param_3` | `undefined4 *` | `out_param_a` | Saída opcional: valor do offset `+0x70` (inferência: handle de textura, shader ou matrix pointer). |
| `param_4` | `undefined4 *` | `out_param_b` | Saída opcional: valor do offset `+0x74` (inferência: segundo handle de textura, cor, ou matrix pointer). |
| `param_5` | `uint *` | `out_flags` / `out_alpha` | Saída opcional: byte do offset `+0x78` estendido para `uint` (inferência: flags de blend, alpha ref, ou render queue). |

---

## 3. Passo a Passo
1.  **Inicialização**: Define retorno `uVar1 = 0` (falha/padrão).
2.  **Validação Básica**: Verifica se `param_1` e `param_2` são não-nulos.
3.  **Verificação de Flag de Renderização**: Testa se o byte em `param_2 + 0x8` tem o bit `0x80` (bit 7) setado.
    *   *Significado provável*: Objeto visível, renderizável, ou possui estado de render customizado ativo.
4.  **Leitura de Saídas (Condicional)**:
    *   Se `param_3 != NULL`: Copia `*(uint32*)(param_2 + 0x70)` para `*param_3`. Atualiza retorno para `0x80`.
    *   Se `param_4 != NULL`: Copia `*(uint32*)(param_2 + 0x74)` para `*param_4`. Atualiza retorno para `0x80`.
    *   Se `param_5 != NULL`: Copia `*(byte*)(param_2 + 0x78)` (zero-extended) para `*param_5`. Atualiza retorno para `0x80`.
5.  **Retorno**: Retorna `0` (falha/flag não setada) ou `0x80` (sucesso, flag setada e pelo menos uma saída preenchida).

---

## 4. Globais / Estruturas (Offsets)
**Estrutura Principal: `Entity` / `Mesh` / `Renderable` (inferência) — Base: `param_2`**

| Offset | Tamanho | Tipo | Descrição Inferida |
| :--- | :--- | :--- | :--- |
| `+0x08` | 1 byte | `uint8_t` | **Flags de Status**. Bit `0x80` (`RENDER_ACTIVE` / `VISIBLE` / `CUSTOM_STATE`). |
| `+0x70` | 4 bytes | `uint32_t` / `void*` | **RenderParam A**. (Ex: Texture Handle 0, World Matrix Ptr, Shader Ptr). |
| `+0x74` | 4 bytes | `uint32_t` / `void*` | **RenderParam B**. (Ex: Texture Handle 1, Material Ptr, Color ARGB). |
| `+0x78` | 1 byte | `uint8_t` | **RenderParam C / Flags Extras**. (Ex: Alpha Ref, Blend Mode Index, Render Queue ID). |

*Nota: Offsets altos (`0x70+`) sugerem estrutura grande (comum em `TEntity` ou `TMesh` do Blitz3D com muitos campos de transformação, hierarquia, física, etc.).*

---

## 5. Chamadas Importantes
**Nenhuma chamada de função externa identificada.** Função puramente de acesso a memória (getter).

---

## 6. Pseudocódigo Limpo

```c
// Retorna 0x80 se flag ativa e dados copiados, 0 caso contrário.
uint32_t GetEntityRenderState(
    void* context,           // param_1: Não utilizado (inferência: device/context)
    Entity* pEntity,         // param_2: Ponteiro para entidade/malha
    uint32_t* outParamA,     // param_3: Saída offset +0x70
    uint32_t* outParamB,     // param_4: Saída offset +0x74
    uint32_t* outParamC      // param_5: Saída offset +0x78 (byte -> uint32)
) {
    // Validação de ponteiros e flag de renderização (bit 7 em +0x08)
    if (context == NULL || pEntity == NULL) return 0;
    if ((pEntity->flags_0x08 & 0x80) == 0) return 0;

    uint32_t result = 0x80; // Sucesso / Flag confirmada

    // Copia parâmetros de renderização se ponteiros de saída válidos
    if (outParamA != NULL) {
        *outParamA = pEntity->renderParamA_0x70; // uint32_t / pointer
    }
    if (outParamB != NULL) {
        *outParamB = pEntity->renderParamB_0x74; // uint32_t / pointer
    }
    if (outParamC != NULL) {
        *outParamC = (uint32_t)pEntity->renderParamC_0x78; // Byte expandido
    }

    return result;
}
```

---

## 7. Observações Finais
*   A função atua como um **getter seguro** para um bloco de estado de renderização específico dentro da entidade.
*   O retorno `0x80` espelha a flag verificada, servindo como confirmação booleana de que o estado "custom/ativo" está ligado.
*   `param_1` é verificado mas ignorado; típico de callbacks ou vtables onde o `this`/`device` é passado mas não necessário para leitura direta de memória.
*   A estrutura em `param_2` é quase certamente uma **`TEntity`** ou **`TMesh`** do Blitz3D (BBB3D), onde `+0x08` armazena `flags` (bit 7 = `RENDER` / `VISIBLE` / `HIDDEN` invertido) e a região `0x70-0x78` armazena ponteiros/handles de textura/material ou matrizes de shader.