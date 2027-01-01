# Relatório de Análise: `FUN_100aee55`

## 1. Informações Gerais
*   **Endereço:** `0x100aee55`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, argumentos na pilha, `eax`/`ecx`/`edx` voláteis).
*   **Nome Provável:** `Entity_InitFromTemplate` ou `Object_SetupFromPrototype` (inferência).
*   **Retorno:** `int` (sempre retorna `0` — código de sucesso).

## 2. Assinatura e Parâmetros
```c
int FUN_100aee55(void *pDestStruct, void *pSrcTemplate);
```

| Parâmetro | Tipo (inferido) | Descrição |
| :--- | :--- | :--- |
| `param_1` (`pDestStruct`) | `undefined4 *` (ponteiro para struct de **0x2C bytes**) | Estrutura de destino a ser inicializada (provavelmente uma instância de entidade/objeto ativa). |
| `param_2` (`pSrcTemplate`) | `undefined4 *` (ponteiro para struct de template/protótipo) | Estrutura fonte contendo dados base (provavelmente um template de entidade ou "prefab"). |

## 3. Análise Passo a Passo

1.  **Zerar Destino:** `memset(param_1, 0, 0x2C)` — Limpa os **44 bytes (0x2C)** da estrutura de destino (`pDestStruct`).
2.  **Copiar Ponteiro do Template:** `param_1[3] = param_2` — Armazena o ponteiro para o template/protótipo no **offset +0x0C** da instância.
3.  **Copiar Campo Comum [1]:** `param_1[1] = param_2[1]` — Copia o valor do **offset +0x04** do template para o **offset +0x04** da instância (ex: ID de mesh, tipo, ou ponteiro para dados compartilhados).
4.  **Copiar Campo Comum [2]:** `param_1[2] = param_2[1]` — Copia o **mesmo valor** (`param_2[1]`) para o **offset +0x08** da instância (inicialização redundante ou campos distintos com mesmo valor inicial).
5.  **Copiar Campo Base [0]:** `*param_1 = *param_2` — Copia o valor do **offset +0x00** (primeiro DWORD) do template para a instância (ex: vtable, flags base, ou ponteiro para próximo).
6.  **Alocar/Inicializar Recurso 1 (Offset +0x14):**
    *   Chama `FUN_100ae91f(param_2[2], param_2[1], 0)`.
    *   `param_2[2]` = offset +0x08 do template.
    *   `param_2[1]` = offset +0x04 do template.
    *   Resultado salvo em `param_1[5]` (**offset +0x14**).
7.  **Alocar/Inicializar Recurso 2 (Offset +0x10):**
    *   Chama `FUN_100aeaf3(param_2, param_2[1], 0)`.
    *   Passa o ponteiro do template inteiro e o campo +0x04.
    *   Resultado salvo em `param_1[4]` (**offset +0x10**).
8.  **Retorno:** Retorna `0`.

## 4. Estruturas e Offsets (Inferidos)

### `pDestStruct` (Instância - Tamanho: 0x2C bytes / 44 bytes)
| Offset | Campo (inferido) | Origem / Uso |
| :--- | :--- | :--- |
| **+0x00** | `field_00` / `base_ptr` / `vtable` | Cópia direta de `pSrcTemplate[0]`. |
| **+0x04** | `field_04` / `shared_data_ptr` / `type_id` | Cópia de `pSrcTemplate[1]`. |
| **+0x08** | `field_08` / `shared_data_ptr_2` | Cópia de `pSrcTemplate[1]` (mesmo valor que +0x04). |
| **+0x0C** | `pTemplate` / `pPrototype` | Ponteiro para `pSrcTemplate` (back-reference). |
| **+0x10** | `resource_a` / `handle_1` | Retorno de `FUN_100aeaf3`. |
| **+0x14** | `resource_b` / `handle_2` | Retorno de `FUN_100ae91f`. |
| **+0x18 ... +0x2B** | `(zerados)` | Preenchidos com 0 pelo `memset`. |

### `pSrcTemplate` (Template/Protótipo - Tamanho Mínimo: 0x0C bytes)
| Offset | Campo (inferido) | Uso na Função |
| :--- | :--- | :--- |
| **+0x00** | `base_value` | Copiado para `pDestStruct[0]`. |
| **+0x04** | `key_param_1` | Passado como 2º arg para `FUN_100ae91f` e `FUN_100aeaf3`; copiado para `pDestStruct[1]` e `[2]`. |
| **+0x08** | `key_param_2` | Passado como 1º arg para `FUN_100ae91f`. |

## 5. Chamadas Importantes (Callees)

| Endereço | Nome (Original) | Assinatura Inferida | Contexto |
| :--- | :--- | :--- | :--- |
| `0x100ae91f` | `FUN_100ae91f` | `undefined4 FUN_100ae91f(undefined4 arg1, undefined4 arg2, int zero)` | Cria/aloca recurso usando `template[2]` e `template[1]`. Salvo em `inst[5]` (+0x14). |
| `0x100aeaf3` | `FUN_100aeaf3` | `undefined4 FUN_100aeaf3(void *pTemplate, undefined4 arg2, int zero)` | Cria/aloca recurso usando o template inteiro e `template[1]`. Salvo em `inst[4]` (+0x10). |
| `memset` | (CRT) | `void *memset(void *dest, int val, size_t count)` | Zera 0x2C bytes da instância. |

## 6. Pseudocódigo Limpo (C)

```c
// Tamanho da estrutura de instância: 0x2C (44 bytes)
typedef struct _ENTITY_INSTANCE {
    uint32_t field_00;        // +0x00: Copiado do template[0]
    uint32_t shared_param_1;  // +0x04: Copiado do template[1]
    uint32_t shared_param_2;  // +0x08: Copiado do template[1] (duplicado)
    void*    pTemplate;       // +0x0C: Ponteiro para o template original
    uint32_t resource_handle_a; // +0x10: Resultado de FUN_100aeaf3
    uint32_t resource_handle_b; // +0x14: Resultado de FUN_100ae91f
    uint8_t  padding[0x18];   // +0x18 a +0x2B: Zerados
} ENTITY_INSTANCE, *PENTITY_INSTANCE;

// Template mínimo acessado
typedef struct _ENTITY_TEMPLATE {
    uint32_t base_value;      // +0x00
    uint32_t key_param_1;     // +0x04 (Usado extensivamente)
    uint32_t key_param_2;     // +0x08 (Passado para FUN_100ae91f)
    // ... outros campos não acessados diretamente aqui
} ENTITY_TEMPLATE, *PENTITY_TEMPLATE;

/**
 * Inicializa uma instância de entidade a partir de um template/protótipo.
 * 
 * @param pInst     Ponteiro para a estrutura da instância (deve ter >= 0x2C bytes).
 * @param pTemplate Ponteiro para o template de dados base.
 * @return          0 (Sucesso).
 */
int Entity_InitFromTemplate(PENTITY_INSTANCE pInst, PENTITY_TEMPLATE pTemplate)
{
    // 1. Zera a estrutura da instância (44 bytes)
    memset(pInst, 0, sizeof(ENTITY_INSTANCE)); // 0x2C

    // 2. Guarda referência ao template
    pInst->pTemplate = pTemplate;               // +0x0C = param_2

    // 3. Copia parâmetros compartilhados/chave
    pInst->shared_param_1 = pTemplate->key_param_1; // +0x04 = param_2[1]
    pInst->shared_param_2 = pTemplate->key_param_1; // +0x08 = param_2[1] (inferência: inicialização espelhada)
    pInst->field_00       = pTemplate->base_value;  // +0x00 = param_2[0]

    // 4. Aloca/Inicializa recursos dependentes (ordem invertida no asm: 5 depois 4)
    //    FUN_100ae91f(template[2], template[1], 0)
    pInst->resource_handle_b = FUN_100ae91f(pTemplate->key_param_2, pTemplate->key_param_1, 0); // +0x14

    //    FUN_100aeaf3(template, template[1], 0)
    pInst->resource_handle_a = FUN_100aeaf3(pTemplate, pTemplate->key_param_1, 0); // +0x10

    return 0;
}
```

## 7. Observações e Inferências
*   **Ordem das Chamadas:** No assembly, `param_1[5]` (+0x14) é preenchido *antes* de `param_1[4]` (+0x10). O pseudocódigo reflete essa ordem.
*   **Duplicação de `param_2[1]`:** O campo `+0x04` e `+0x08` da instância recebem o mesmo valor (`template[1]`). Pode indicar dois contadores/estados iniciando iguais (ex: `current_health` / `max_health` ou `frame_start` / `frame_current`).
*   **`memset` de 0x2C:** Confirma tamanho fixo da struct de instância. Campos após `+0x14` são explicitamente zerados e não inicializados por parâmetros aqui.
*   **Funções Callee:** `FUN_100ae91f` e `FUN_100aeaf3` parecem ser *factory functions* ou alocadores de componentes (mesh, physics, AI, etc.) dado que recebem parâmetros do template e retornam handles/ponteiros armazenados na instância.