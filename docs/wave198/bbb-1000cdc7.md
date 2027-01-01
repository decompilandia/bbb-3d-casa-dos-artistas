## Relatório de Análise: `FUN_1000cdc7`

### 1. Informações Gerais
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1000CDC7` |
| **Convenção de Chamada** | `__thiscall` (ECX = `param_1`, `this` pointer) |
| **Nome Provável** | `Entity_Init` / `Object_Setup` / `Node_Construct` (inferência) |
| **Tipo de Retorno** | `undefined1 *` (retorna `this` / `param_1`) |

---

### 2. Parâmetros
| Reg/Stack | Nome Original | Tipo | Nome Sugerido | Descrição (inferência) |
| :--- | :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `undefined1 *` | `this` | Ponteiro para a estrutura do objeto/entidade a ser inicializada. |
| `Stack[+4]` | `param_2` | `undefined1 *` | `pSourceData` | Ponteiro para dados de origem (ex: template, mesh, ou outro objeto). |
| `Stack[+8]` | `param_3` | `undefined1` | `flags` / `type` | Byte de configuração (flags, tipo de entidade, layer, etc). |
| `Stack[+C]` | `param_4` | `undefined1 *` | `pConfig` / `pParams` | Ponteiro para estrutura de parâmetros de criação (posição, rotação, etc). |

---

### 3. Análise Passo a Passo
1.  **`*param_1 = *param_4;`**
    *   Copia o **primeiro byte** (ou `undefined1`) apontado por `param_4` para o **offset 0x0** de `this`.
    *   *Inferência:* Provavelmente copia um **Type ID**, **Flags** ou **Estado Inicial** da configuração para o objeto.

2.  **`param_1[1] = *param_2;`**
    *   Copia o **primeiro byte** apontado por `param_2` para o **offset 0x1** de `this`.
    *   *Inferência:* Copia um byte de identificação ou estado da fonte (`pSourceData`) para o objeto. Pode ser um **Sub-type**, **Layer** ou **Render Flag**.

3.  **`param_1[8] = param_3;`**
    *   Armazena o valor do parâmetro `param_3` (passado por valor no stack) no **offset 0x8** de `this`.
    *   *Inferência:* Armazena flags de criação, *collision layer*, *render group* ou *script ID* passado diretamente na chamada.

4.  **`FUN_1000d844();`**
    *   Chamada de função **sem parâmetros aparentes** (provavelmente usa registradores globais ou `this` implícito via registrador preservado, ou inicializa subsistemas globais).
    *   *Inferência:* Rotina de **pós-inicialização** (registrar na cena, alocar recursos, adicionar à linked list global, inicializar física/IA).

5.  **`return param_1;`**
    *   Retorna o ponteiro `this` (padrão construtor/chain).

---

### 4. Globais, Estruturas e Offsets (Inferidos)
> **Atenção:** Offsets baseados em acesso `byte` (`undefined1`). A estrutura real pode ter campos maiores (int, float, ptr) começando nesses offsets.

| Offset | Tamanho (acesso) | Nome Sugerido | Uso Contexto |
| :--- | :--- | :--- | :--- |
| **`+0x0`** | 1 Byte | `m_type` / `m_state` / `m_id` | Recebe `*param_4` (configuração). |
| **`+0x1`** | 1 Byte | `m_subType` / `m_layer` / `m_srcFlag` | Recebe `*param_2` (dados fonte). |
| **`+0x8`** | 1 Byte | `m_flags` / `m_collisionLayer` / `m_scriptID` | Recebe `param_3` (argumento imediato). |
| **`+0x?`** | Desconhecido | *Outros campos* | Não tocados nesta função. |

**Estrutura Mínima Inferida (C-style):**
```c
struct EntityBase_minimal {
    uint8_t  field_0x0;   // Config byte (from param_4)
    uint8_t  field_0x1;   // Source byte (from param_2)
    // 0x2 - 0x7: Padding ou outros campos (6 bytes)
    uint8_t  field_0x8;   // Flags/Type byte (from param_3)
    // ... resto da entidade (vtable, pos, mesh ptr, etc)
};
```

**Globais/Chamadas Importantes:**
*   **`FUN_1000d844`**: Função crítica chamada no final. Provavelmente `Entity_LinkToScene`, `Object_PostInit` ou `List_AddHead`. **Requer análise separada.**

---

### 5. Pseudocódigo Limpo (C Anotado)

```c
// Convenção: __thiscall -> 'this' em ECX
// Retorna: EntityBase* (this)
EntityBase* __thiscall Entity_Init(
    EntityBase*       this,        // param_1 (ECX)
    const uint8_t*    pSourceData, // param_2
    uint8_t           initFlags,   // param_3 (byte imediato)
    const uint8_t*    pConfig      // param_4
)
{
    // 1. Copia byte de configuração (Tipo/Estado inicial) para offset 0x0
    this->field_0x0 = *pConfig; 

    // 2. Copia byte da fonte (Template/Origem) para offset 0x1
    this->field_0x1 = *pSourceData; 

    // 3. Armazena flags de inicialização passadas por valor no offset 0x8
    this->field_0x8 = initFlags; 

    // 4. Finalização / Registro no Engine (Scene Graph, Lists, Systems)
    //    Provavelmente usa 'this' preservado em registrador (EDI/ESI/EBX) ou global.
    Entity_PostInit_Internal(); // FUN_1000d844

    return this;
}
```

---

### 6. Observações Finais & Próximos Passos
1.  **Tamanho dos Campos:** O código acessa apenas **bytes** (`undefined1`). Verifique se `field_0x0`, `field_0x1`, `field_0x8` são realmente `uint8_t` ou se são o byte menos significativo de `int`/`float`/`ptr` (little-endian).
2.  **`FUN_1000d844`**: **Prioridade alta** para análise. Ela define o comportamento real do objeto no mundo (adição à lista de render, física, scripts).
3.  **`param_2` e `param_4`**: São ponteiros (`undefined1 *`), mas apenas o **primeiro byte** é lido. Podem ser:
    *   Ponteiros para estruturas maiores onde o primeiro byte é um ID.
    *   Ponteiros para arrays de bytes (stream de dados).
    *   Strings (primeiro char).
4.  **Construtor Padrão:** O padrão `init -> post_init -> return this` é clássico de **Blitz3D/BlitzMax** para criação de tipos `Type` ou entidades `Entity`.