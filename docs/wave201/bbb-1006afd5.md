## Relatório de Análise: `FUN_1006afd5` (Destrutor de Entidade/Objeto)

### 1. Nome Provável
`Entity_Destructor` ou `TObject__Delete` (inferência)
*   **Justificativa:** O padrão de troca de vtable (`PTR_FUN_100d1ecc` -> `PTR_LAB_100d1e3c`) seguido de chamadas de limpeza em campos específicos (`param_1[2]`, `[4]`, `[5]`) é característico de um destrutor C++ em Blitz3D (BBB3D). A vtable final (`PTR_LAB_100d1e3c`) provavelmente aponta para uma tabela base/minimalista ou nula para evitar chamadas virtuais durante a destruição final da memória.

### 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` (fastcall) | `this` | `undefined4 *` | Ponteiro para a instância do objeto (estrutura da entidade). |

### 3. Passo a Passo (Análise Lógica)
1.  **Troca de VTable (Início da Destruição):** Substitui o ponteiro da tabela de funções virtuais (vtable) do objeto por `PTR_FUN_100d1ecc`.
    *   *Hipótese:* Esta vtable intermediária pode conter versões "seguras" ou "finais" dos métodos virtuais (ex: `Release`, `Update` nulos) para garantir que nenhuma lógica de jogo acesse o objeto meio destruído se houver callbacks pendentes.
2.  **Limpeza de Recursos (Campos 2, 4, 5):** Chama `FUN_10069565` para três ponteiros armazenados nos offsets `+8`, `+16` e `+20` (índices 2, 4, 5 de `undefined4 *`).
    *   `FUN_10069565` é quase certamente uma função genérica de **liberação de referência / destruição de sub-objeto** (ex: `BBRelease` ou `FreeEntity`).
    *   Os offsets sugerem que a entidade gerencia pelo menos 3 sub-recursos/componentes principais (ex: Mesh, Entity, Collision, ou Node raiz).
3.  **Troca de VTable (Finalização):** Substitui a vtable por `PTR_LAB_100d1e3c`.
    *   *Hipótese:* Marca o objeto como "morto/zumbi" ou aponta para a vtable da classe base `TObject` para permitir o `free` final seguro pelo coletor de lixo / gerenciador de memória.
4.  **Retorno:** Não libera a memória do próprio `this` (responsabilidade do chamador/GC).

### 4. Globais, Estruturas e Offsets (Inferidos do Código)

#### Estrutura: `EntityStruct` (Tamanho mínimo: 24 bytes / 0x18)
| Offset | Tipo | Nome Provável (inferência) | Uso na Função |
| :--- | :--- | :--- | :--- |
| `+0x00` | `void **` | `vptr` / `vtable` | Escrito 2x (Início e Fim). |
| `+0x08` | `void *` | `field_8` / `resource_1` | Passado para `FUN_10069565` (índice 2). |
| `+0x10` | `void *` | `field_10` / `resource_2` | Passado para `FUN_10069565` (índice 4). |
| `+0x14` | `void *` | `field_14` / `resource_3` | Passado para `FUN_10069565` (índice 5). |
| `+0x04` | `?` | `field_4` | **Não acessado** nesta função (índice 1). |
| `+0x0C` | `?` | `field_C` | **Não acessado** nesta função (índice 3). |

#### Globais / Constantes de Endereço
| Endereço | Símbolo Ghidra | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100d1ecc` | `PTR_FUN_100d1ecc` | `void **` | VTable intermediária de destruição (inferência). |
| `0x100d1e3c` | `PTR_LAB_100d1e3c` | `void **` | VTable final / Base `TObject` (inferência). |
| `0x10069565` | `FUN_10069565` | `void (__fastcall *)(void *)` | Função de liberação de sub-objeto / `Release`. |

### 5. Chamadas Importantes
1.  **`FUN_10069565(param_1[2])`**: Libera recurso no offset `+0x08`.
2.  **`FUN_10069565(param_1[4])`**: Libera recurso no offset `+0x10`.
3.  **`FUN_10069565(param_1[5])`**: Libera recurso no offset `+0x14`.
    *   *Nota:* A ordem (2, 4, 5) pula índices 1 e 3. Isso implica que esses campos não possuem ownership ou não são ponteiros para objetos gerenciados por refcount.

### 6. Pseudocódigo Limpo (Estilo C++)

```cpp
// Estrutura inferida da entidade (layout de memória)
struct EntityStruct {
    void** vptr;           // 0x00
    void*  field_4;        // 0x04 (Não usado no destrutor)
    void*  resource_A;     // 0x08 (Índice 2)
    void*  field_C;        // 0x0C (Não usado no destrutor)
    void*  resource_B;     // 0x10 (Índice 4)
    void*  resource_C;     // 0x14 (Índice 5)
    // ... possivelmente mais campos
};

// VTables globais (Endereços reais do binário)
extern void** VTable_DestructorIntermediary; // 0x100D1ECC
extern void** VTable_BaseObject_Final;       // 0x100D1E3C

// Função de liberação de sub-objeto (Provavelmente BBRelease / TObject_Release)
void __fastcall SubObject_Release(void* obj);

// ---------------------------------------------------------
// Destrutor da Entidade (FUN_1006afd5)
// ---------------------------------------------------------
void __fastcall Entity_Destructor(EntityStruct* this)
{
    // 1. Instala VTable intermediária (segurança contra callbacks virtuais durante destruição)
    this->vptr = &VTable_DestructorIntermediary; 

    // 2. Libera recursos/componentes filhos (Reference Counting)
    // Ordem: resource_A (offset 8), resource_B (offset 16), resource_C (offset 20)
    if (this->resource_A) SubObject_Release(this->resource_A);
    if (this->resource_B) SubObject_Release(this->resource_B);
    if (this->resource_C) SubObject_Release(this->resource_C);

    // 3. Instala VTable final (Base TObject / Zumbi) para liberação segura da memória pelo GC/Allocator
    this->vptr = &VTable_BaseObject_Final;
    
    // Nota: A memória de 'this' NÃO é liberada aqui (free/delete). 
    // O gerenciador de memória/GC do Blitz3D fará isso após o destrutor retornar.
}
```