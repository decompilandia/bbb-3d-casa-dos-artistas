## Relatório de Análise: `FUN_100a4b4c` (Blitz3D - BBB3D/Casa dos Artistas)

### 1. Nome Provável
**`Entity_GetPickInfo`** ou **`Pick_GetResult`** (inferência)
*   **Justificativa:** A função preenche uma estrutura de 4 inteiros passada por referência (`param_3`) com dados de uma colisão/seleção ("pick"): ID da entidade, coordenadas (x, y) e a própria entidade chamadora. O uso de `FUN_100a8d5b` com o "magic number" `0x11` (17 decimal) sugere uma consulta específica ao sistema de picking/colisão do motor Blitz3D.

---

### 2. Assinatura e Parâmetros

```c
int* Entity_GetPickInfo(
    void* pick_context_ptr,   // param_1: Ponteiro para contexto de pick (provavelmente TPick ou similar)
    void* pick_context_ptr2,  // param_2: Segundo ponteiro de contexto (frequentemente ignorado ou parte da struct)
    int* out_result_buffer,   // param_3: Buffer de saída (array de 4 ints) - [entidade_id, x, y, self_entity]
    int self_entity_handle    // param_4: Handle da entidade que realiza o pick (chamador)
);
```

*   **Convenção de Chamada:** `__cdecl` / `__stdcall` (típico Blitz3D BB3D).
*   **Retorno:** `int*` (retorna `param_3` para encadeamento fluente).

---

### 3. Análise Passo a Passo

1.  **Preparação do Contexto (`FUN_100a4ba8`):**
    *   Chama `FUN_100a4ba8(&local_10, &param_1)`.
    *   Copia/normaliza os argumentos de entrada (`param_1`, `param_2`) para uma estrutura local temporária (`local_10`, `uStack_c`, `uStack_8`) de 10 bytes (2x `undefined4` + 1x `undefined2`). Isso sugere uma struct de "Ray" ou "PickContext" compacta (ex: origem x, y + flags/tipo).

2.  **Execução do Pick/Colisão (`FUN_100a8d5b`):**
    *   Chama `FUN_100a8d5b(local_10, uStack_c, uStack_8, 0x11, 0, &local_2c)`.
    *   **`0x11` (17):** Código de operação/tipo de pick (inferência: `PICK_TYPE_ENTITY` ou `COLLISION_MODE_BOX`).
    *   **`0`:** Máscara de camada/flags adicionais.
    *   **Saída (`&local_2c`):** Preenche `local_2c` (`short`, coordenada X?) e `local_2a` (`char`, coordenada Y? ou ID curto?). *Nota: O uso de `short` e `char` adjacentes sugere packing manual ou struct `{ short x; char y; char pad; }`.*

3.  **Preenchimento do Buffer de Saída (`param_3`):**
    *   `param_3[2] = iVar3`: **Offset +8** -> Armazena o retorno principal da API de pick (provavelmente **Handle da Entidade Atingida** ou **Distância/Contagem**).
    *   `*param_3 = (int)local_2a`: **Offset +0** -> Armazena o byte `local_2a` promovido a int (provavelmente **Coordenada Y da colisão** ou **Face/Normal Index**).
    *   `param_3[1] = (int)local_2c`: **Offset +4** -> Armazena o short `local_2c` promovido a int (provavelmente **Coordenada X da colisão**).

4.  **Captura de Estado da Entidade Chamadora (`FUN_100a41f0`):**
    *   Chama `FUN_100a41f0(param_4, local_28)`.
    *   Passa o handle da entidade (`param_4`) e um buffer de 24 bytes (`local_28`).
    *   Provavelmente preenche `local_28` com a matriz de transformação (posição/rotação/escala) ou bounding box da entidade chamadora para uso posterior (debug/logging), mas **não usa o resultado** no retorno imediato.

5.  **Finalização:**
    *   `param_3[3] = param_4`: **Offset +12** -> Armazena o handle da entidade chamadora (**Self Entity**).
    *   Retorna `param_3`.

---

### 4. Globais, Estruturas e Offsets (Inferidos)

#### Estrutura de Saída: `TPickResult` (Tamanho: 16 bytes / 4 ints)
| Offset | Tipo | Campo (Inferido) | Origem |
| :--- | :--- | :--- | :--- |
| **+0** | `int` | `hit_y` / `face_id` | `local_2a` (char -> int) |
| **+4** | `int` | `hit_x` / `triangle_id` | `local_2c` (short -> int) |
| **+8** | `int` | `hit_entity` / `pick_handle` | Retorno `FUN_100a8d5b` (`iVar3`) |
| **+12**| `int` | `self_entity` | `param_4` |

#### Estrutura Local: `TPickContext` / `TRay` (Tamanho: 10 bytes - `local_10` area)
| Offset (relativo a `&local_10`) | Tipo | Notas |
| :--- | :--- | :--- |
| **+0** | `undefined4` (`float` ou `int`) | Provavelmente X origem / Ray Dir X |
| **+4** | `undefined4` (`float` ou `int`) | Provavelmente Y origem / Ray Dir Y |
| **+8** | `undefined2` (`short`) | Flags / Tipo de Pick / Layer Mask |

#### Constantes
*   **`0x11` (17):** Opcode de Pick/Colisão específico (inferência: `PICK_ENTITY` ou `COLLISION_RAY`).

---

### 5. Chamadas Importantes (Import Thunks / Internas)

| Endereço | Nome Inferido | Função Provável |
| :--- | :--- | :--- |
| `FUN_100a4ba8` | `PickContext_Setup` / `Ray_Normalize` | Prepara struct de contexto de pick a partir de args variádicos/registradores. |
| `FUN_100a8d5b` | `Pick_Perform` / `World_RayCast` | **Core do motor:** Executa o raycast/pick na cena. Retorna handle da entidade atingida. Parâmetro `0x11` define o modo. |
| `FUN_100a41f0` | `Entity_GetTransform` / `Entity_GetMatrix` | Obtém matriz 4x3 (24 bytes = 6 floats) da entidade `param_4` em `local_28`. |

---

### 6. Pseudocódigo Limpo (Reconstruído)

```c
// Inferência: Struct de resultado do Pick (16 bytes)
typedef struct {
    int hit_coord_y;      // +0: Coordenada Y (ou Face ID) - vem de char
    int hit_coord_x;      // +4: Coordenada X (ou Tri ID) - vem de short
    int hit_entity;       // +8: Handle da entidade atingida (retorno da API interna)
    int self_entity;      // +12: Handle da entidade que disparou o pick
} TPickResult;

// Inferência: Contexto compacto de Pick/Ray (10 bytes)
typedef struct {
    int   origin_x;       // ou dir_x
    int   origin_y;       // ou dir_y
    short flags;          // layer mask / pick type
} TPickContext;

// 0x100A4B4C
TPickResult* Entity_GetPickResult(
    void* pick_arg1,      // Contexto bruto (coordenadas mouse/ray)
    void* pick_arg2,      // Contexto bruto extra
    TPickResult* out_result, // Buffer alocado pelo chamador (min 16 bytes)
    int self_entity       // Handle da entidade "atiradora"
) {
    // 1. Normaliza argumentos de entrada para struct interna (10 bytes)
    TPickContext ctx;
    PickContext_Setup(&ctx, &pick_arg1); // FUN_100a4ba8

    // 2. Executa o Pick/Raycast no motor (Opcode 0x11)
    //    Retorna handle da entidade atingida em 'hit_entity_handle'
    //    Preenche 'hit_x' (short) e 'hit_y' (char) por referência
    short hit_x_local;
    char  hit_y_local;
    int hit_entity_handle = Pick_Perform( 
        ctx.origin_x, 
        ctx.origin_y, 
        ctx.flags, 
        0x11,          // Modo: Pick Entidade (inferência)
        0,             // Flags extras / Máscara
        &hit_x_local,  // Saída X (short)
        &hit_y_local   // Saída Y (char) - *Atenção: stack layout sugere adjacência*
    );

    // 3. Preenche struct de saída promovendo tipos
    out_result->hit_coord_y  = (int)hit_y_local; // +0
    out_result->hit_coord_x  = (int)hit_x_local; // +4
    out_result->hit_entity   = hit_entity_handle; // +8

    // 4. Captura transform da entidade chamadora (24 bytes = matriz 4x3 / 6 floats)
    //    Resultado em 'local_28' não usado no retorno, possivelmente para log/debug interno.
    float entity_matrix[6]; 
    Entity_GetTransform(self_entity, entity_matrix); // FUN_100a41f0

    // 5. Registra quem fez o pick
    out_result->self_entity = self_entity; // +12

    return out_result;
}
```

---

### 7. Observações Finais & Alertas
*   **Stack Layout Crítico:** `local_2c` (`short`) e `local_2a` (`char`) estão adjacentes. O decompilador mostra `local_2c` primeiro (offset -0x2C) e `local_2a` depois (offset -0x2A). No pseudocódigo limpo, assumi que `FUN_100a8d5b` escreve X no short e Y no char. **Verificar ordem real (X/Y) no assembly da `FUN_100a8d5b`**.
*   **`FUN_100a41f0` Side-effect:** A chamada para obter a matriz da entidade (`param_4`) escreve 24 bytes em `local_28` mas o valor **não é copiado para `out_result`**. Isso implica que:
    1.  A função tem side-effect global (logging/debug).
    2.  Ou `local_28` é usado por uma função subsequente na mesma frame (ex: `Pick_GetNormal`).
    3.  Ou é código morto/legacy.
*   **Tipos de Coordenadas:** O uso de `short` (16-bit) e `char` (8-bit) para coordenadas de hit é atípico para world-space (float). Sugere fortemente **coordenadas de tela (pixels)**, **índices de buffer**, ou **coordenadas de textura/lightmap**. Dado o contexto "Pick", **coordenadas de tela (Mouse X/Y)** ou **índices de triângulo/face** são os candidatos mais fortes.