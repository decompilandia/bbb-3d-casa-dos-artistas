# Relatório de Análise: `FUN_1006ad3f`

## 1. Informações Gerais
*   **Endereço:** `0x1006ad3f`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), com 6 parâmetros passados via stack/registros.
*   **Tipo de Retorno:** `void` (resultado escrito no ponteiro de saída `param_1`).

## 2. Nome Provável (Inferência)
`Entity_CreateFromTemplate` ou `Mesh_BuildFromPrototype`
*   *Justificativa:* A função recebe um ponteiro para saída (`param_1`), parâmetros de transformação/propriedades (`param_2`, `param_3`, `param_5`), um ponteiro para uma estrutura de "template" ou "prototype" (`param_4`), e um parâmetro extra (`param_6`). O fluxo busca dados no template (`param_4 + 0xc`), processa via `FUN_1006f5dc` e `FUN_1007ab53`, e finalmente chama uma rotina de construção/alocação (`FUN_1006b935`) copiando o resultado (parece um handle/ponteiro duplo, 8 bytes) para a saída.

## 3. Parâmetros
| Reg/Stack | Nome (Decompilado) | Tipo Provável | Descrição (Inferência) |
| :--- | :--- | :--- | :--- |
| `param_1` | `ppOutEntity` | `void **` | **Saída:** Ponteiro para receber o handle/ponteiro da entidade criada (8 bytes: `*param_1` e `param_1[1]`). |
| `param_2` | `arg1` | `void *` | Contexto do motor, cena, ou parâmetro de posição X/vetor. |
| `param_3` | `arg2` | `void *` | Parâmetro de posição Y/vetor ou rotação. |
| `param_4` | `pTemplate` | `struct Template *` | **Entrada:** Ponteiro para estrutura de template/protótipo. Acessa offset `0xC`. |
| `param_5` | `arg4` | `void *` | Parâmetro de posição Z/vetor, escala, ou flags de criação. |
| `param_6` | `pExtraData` | `void *` | Dados extras passados para `FUN_1006f5dc` (ex: userdata, config de spawn). |

## 4. Análise Passo a Passo
1.  **Extração de Dados do Template:** Lê `*(undefined4 *)(param_4 + 0xc)` (offset `0xC` da estrutura `param_4`). Passa esse valor, a constante `100` (tamanho de buffer? ID de tipo?), buffer local `local_c` (8 bytes) e `param_6` para `FUN_1006f5dc`.
2.  **Processamento Intermediário 1:** O retorno de `FUN_1006f5dc` (`uVar1`) e o buffer `local_54` (64 bytes) são passados para `FUN_1007ab53`. Provavelmente formata/serializa dados no buffer `local_54`.
3.  **Construção/Alocação Principal:** Chama `FUN_1006b935` com:
    *   Buffer `local_14` (8 bytes, saída local).
    *   Parâmetros originais `param_2`, `param_3`, `param_4`, `param_5`.
    *   Buffer processado `local_54`.
    *   Valor processado `uVar1`.
    *   Retorna ponteiro `puVar2` (aponta para `local_14` ou objeto alocado).
4.  **Cópia do Resultado:** Copia 8 bytes (`*puVar2` e `puVar2[1]`) para o ponteiro de saída `param_1`.

## 5. Globais, Estruturas e Offsets (Inferência)
*   **Estrutura `Template` (em `param_4`):**
    *   Offset `+0xC`: `dword` - Campo crítico lido para inicialização (pode ser ID do mesh, ponteiro para dados de geometria, ou handle de recurso).
*   **Buffers Locais (Stack):**
    *   `local_c` (8 bytes): Buffer de entrada/saída para `FUN_1006f5dc`.
    *   `local_54` (64 bytes): Buffer de trabalho para `FUN_1007ab53` (provavelmente matriz de transformação, vetores, ou descrição de entidade).
    *   `local_14` (8 bytes): Buffer de retorno da fábrica `FUN_1006b935` (provavelmente par `{ponteiro_objeto, handle_interno}` ou `{vtable, data}`).

## 6. Chamadas Importantes (Callees)
| Endereço | Nome (Simbólico) | Assinatura Inferida | Papel |
| :--- | :--- | :--- | :--- |
| `0x1006f5dc` | `Resource_GetData` / `Template_ResolveRef` | `void * FUN_1006f5dc(void *buf, int size, dword templateField, void *extra)` | Resolve referência do template (`param_4+0xC`) em dados utilizáveis. |
| `0x1007ab53` | `Util_PackEntityDesc` / `Math_BuildTransform` | `void * FUN_1007ab53(void *buf64, void *srcData)` | Preenche buffer de 64 bytes (`local_54`) com descrição final da entidade. |
| `0x1006b935` | `Entity_FactoryCreate` / `Object_Spawn` | `void * FUN_1006b935(void *outHandle, ...args..., void *desc, void *resData)` | **Rotina central de criação.** Aloca/inicializa a entidade no motor. Retorna ponteiro para handle (8 bytes). |

## 7. Pseudocódigo Limpo (Reconstruído)

```c
// Tipos inferidos para clareza
typedef struct { void* ptr; void* handle; } EntityHandle; // 8 bytes
typedef struct { /* ... */ dword field_0xC; /* ... */ } Template;

void Entity_CreateFromTemplate(
    EntityHandle* pOutHandle,   // param_1
    void* pArg1,                // param_2 (ex: posX / context)
    void* pArg2,                // param_3 (ex: posY)
    Template* pTemplate,        // param_4
    void* pArg4,                // param_5 (ex: posZ / flags)
    void* pExtraData            // param_6
) {
    // Buffers de stack
    char resolveBuf[8];      // local_c
    char entityDesc[64];     // local_54
    EntityHandle tempHandle; // local_14

    // 1. Resolve referência do template (offset 0xC) usando dado extra
    //    Constante 100 = tamanho do buffer 'resolveBuf'? (inferência)
    void* resolvedResource = Resource_GetData(resolveBuf, 100, pTemplate->field_0xC, pExtraData);

    // 2. Constrói descrição completa da entidade no buffer de 64 bytes
    //    Retorno ignorado/usado internamente, 'entityDesc' é preenchido por referência.
    Util_PackEntityDesc(entityDesc, resolvedResource);

    // 3. Chama fábrica do motor para criar a entidade
    //    Passa args originais, template, descrição montada e recurso resolvido.
    EntityHandle* pCreatedHandle = Entity_FactoryCreate(
        &tempHandle, 
        pArg1, pArg2, pTemplate, pArg4, 
        entityDesc, 
        resolvedResource
    );

    // 4. Copia handle resultante (8 bytes: ponteiro + handle/ID) para saída
    *pOutHandle = *pCreatedHandle; // Copia struct de 8 bytes (2 dwords)
}
```