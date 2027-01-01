## Relatório de Análise: `FUN_100bcf5c`

### 1. Nome Provável
`Object_Create` ou `Entity_Allocate` (inferência)
*   **Justificativa:** Padrão clássico de factory/alocação em Blitz3D: verifica parâmetro, chama alocador interno (`FUN_100b8cff`) e inicializa estrutura via `FUN_100bcf8d` (provavelmente um construtor ou `memset`/`setup` de campos).

---

### 2. Parâmetros
| Registrador/Stack | Nome Sugerido | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` (ECX/Stack) | `type_id` / `class_id` | `int` | Identificador do tipo de objeto/entidade a ser criado. Se 0, retorna falha (NULL). |

---

### 3. Passo a Passo (Análise Lógica)

1.  **Validação de Entrada:** Verifica se `param_1` (`type_id`) é zero. Se verdadeiro, retorna `0` (NULL/Erro) imediatamente.
2.  **Alocação de Memória:** Chama `FUN_100b8cff(2)`.
    *   O argumento fixo `2` sugere um **pool de memória específico** ou **tamanho de bloco pré-definido** (ex: pool de entidades pequenas, ou tamanho fixo de 2KB/bytes dependendo da implementação do allocator).
    *   *Nota:* O valor original de `param_1` (`type_id`) é **descartado/sobrescrito** pelo retorno desta chamada (ponteiro para memória bruta alocada).
3.  **Verificação de Sucesso da Alocação:** Testa se o ponteiro retornado (`param_1` reutilizado) não é NULL.
4.  **Inicialização/Construção:** Se alocação bem-sucedida, chama `FUN_100bcf8d(&param_1, 0x120)`.
    *   Passa o **endereço do ponteiro** (`&param_1`), permitindo que a função chamada modifique o ponteiro (ex: ajuste de offset de vtable, header de pool) ou inicialize a estrutura apontada.
    *   `0x120` (288 decimal) é o **tamanho da estrutura** a ser inicializada/zerada (provavelmente `sizeof(Entity)` ou `sizeof(Object)`).
5.  **Retorno:** Retorna o ponteiro para o objeto inicializado (ou NULL se falhou).

---

### 4. Globais, Estruturas e Offsets (Inferidos)

| Item | Endereço/Offset | Descrição |
| :--- | :--- | :--- |
| **Tamanho da Estrutura** | `0x120` (288 bytes) | Tamanho passado para inicialização. Compatível com structs de entidade Blitz3D (vtable + matrizes + flags + links de lista + dados custom). |
| **Pool/Allocator ID** | `2` (Literal) | Índice ou flag passada para `FUN_100b8cff`. (inferência: Pool de "Entidades Dinâmicas" ou "Tamanho Médio"). |
| **Estrutura Alvo** | `struct Entity` / `struct TObject` | Provavelmente a estrutura base de objeto do motor. Offset `0x0` = VTable, `0x4` = Flags/RefCount, `0x8`...`0x4C` = Matrizes/Transforms, resto = dados específicos. |

---

### 5. Chamadas Importantes (Callees)

| Endereço | Nome Sugerido | Convenção | Descrição |
| :--- | :--- | :--- | :--- |
| `FUN_100b8cff` | `Mem_AllocPool` / `BBAlloc` | `__cdecl` / `__stdcall` | Alocador de memória do motor. Recebe `int pool_id_or_size`. Retorna `void*`. |
| `FUN_100bcf8d` | `Entity_Init` / `Object_Construct` / `Mem_ZeroAndSetup` | `__cdecl` / `__thiscall` | Inicializa a memória alocada. Recebe `void** ppObj` (ponteiro para o ponteiro) e `int size` (`0x120`). Provavelmente zera memória (`memset`) e configura VTable/RefCount inicial. |

---

### 6. Pseudocódigo Limpo (Estilo C)

```c
// Typedefs inferidos para legibilidade
typedef void* EntityHandle;
typedef int EntityTypeID;

// Assinaturas das funções auxiliares (inferidas)
EntityHandle  Mem_AllocPool(int pool_id);                 // 0x100b8cff
void          Entity_Construct(EntityHandle* ppObj, int size); // 0x100bcf8d

/**
 * Cria e inicializa uma instância de entidade/objeto do motor.
 *
 * @param type_id Identificador do tipo de entidade (não utilizado diretamente na alocação,
 *                mas verificado para NULL). Provavelmente usado em versões debug ou
 *                para selecionar pool/vtable em builds completos.
 * @return Ponteiro para a entidade inicializada (tamanho 0x120 bytes) ou NULL em falha.
 */
EntityHandle Object_Create(EntityTypeID type_id)
{
    // 1. Guarda de cláusula nula
    if (type_id == 0) {
        return NULL;
    }

    // 2. Alocação bruta no Pool ID 2 (inferência: pool de entidades padrão)
    // O retorno sobrescreve 'type_id' (reuso de registrador/stack slot pelo compilador)
    EntityHandle pNewEntity = Mem_AllocPool(2);

    // 3. Se alocação falhou, propaga NULL
    if (pNewEntity == NULL) {
        return NULL;
    }

    // 4. Inicialização da estrutura (Zerar memória + Setup VTable/RefCount)
    // Passa endereço do ponteiro (permite fixup de header/pool se necessário)
    // 0x120 = 288 bytes = Tamanho padrão da struct Entity/Object no Blitz3D
    Entity_Construct(&pNewEntity, 0x120);

    // 5. Retorna instância pronta para uso
    return pNewEntity;
}
```

---

### 7. Observações Finais
*   **Padrão Blitz3D:** A função segue o padrão `bbObjectNew` / `CreateEntity`: Aloca -> Inicializa -> Retorna.
*   **Parâmetro `type_id` ignorado:** No snippet fornecido, `type_id` é apenas validado contra zero. Em builds completos, ele provavelmente indexa uma tabela de VTables ou seleciona o pool correto antes da chamada a `FUN_100b8cff`. Aqui, o pool é fixo (`2`).
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (limpeza de stack pelo caller), típico de exports Blitz3D. O uso de `param_1` tanto para input quanto para output (reuso de slot) é otimização de compilador (MSVC).