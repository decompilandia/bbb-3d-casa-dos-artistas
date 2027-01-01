# Relatório de Análise: `FUN_10097ede`

## 1. Informações Gerais
*   **Endereço:** `0x10097EDE`
*   **Convenção de Chamada:** `__fastcall` (parâmetro `param_1` em `ECX`)
*   **Tipo de Retorno:** `void`
*   **Nome Provável:** `Entity_InitMeshReferences` (inferência) / `SetupEntityMeshPointers` (inferência)
*   **Contexto:** Jogo Blitz3D (BBB3D/Casa dos Artistas). Função de inicialização de campos de uma estrutura de entidade.

---

## 2. Parâmetros
| Registrador/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `Entity*` (inferência) | Ponteiro para a estrutura da entidade/objeto a ser inicializada. |

---

## 3. Análise Passo a Passo
1.  **Chamada `FUN_100940e8(0)`**: Invoca função passando `0` como argumento. Provavelmente recupera um handle, índice ou ponteiro base para um recurso (mesh/modelo) padrão ou nulo (inferência).
2.  **Chamada `FUN_1008fb05(uVar1)`**: Processa o retorno da etapa anterior. Comum em Blitz3D para converter handles/índices em ponteiros de objeto interno (`TMesh*` ou similar) ou incrementar contagem de referência (inferência).
3.  **Escrita em `param_1 + 0x8`**: Armazena o resultado final no offset `0x8` da estrutura da entidade. **Campo provável:** `meshPrimary` ou `meshHandle1` (inferência).
4.  **Chamada `FUN_1009412e(0)`**: Segunda chamada similar à primeira, mas para função distinta (`0x1009412e`). Provavelmente busca um segundo recurso/mesh (ex: shadow mesh, LOD, ou collision mesh) (inferência).
5.  **Chamada `FUN_1008fb05(uVar1)`**: Processa o segundo retorno da mesma forma.
6.  **Escrita em `param_1 + 0xC`**: Armazena o resultado no offset `0xC`. **Campo provável:** `meshSecondary` ou `meshHandle2` (inferência).
7.  **Retorno**: Fim da função.

---

## 4. Globais, Estruturas e Offsets
Nenhuma variável global acessada diretamente (acesso via ponteiros de função).

**Estrutura da Entidade (inferência - `Entity` / `TEntity`):**
| Offset | Tamanho | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x08` | 4 bytes | `field_8_meshA` | Ponteiro/Handle para primeiro mesh (resultado de `FUN_100940e8` -> `FUN_1008fb05`). |
| `+0x0C` | 4 bytes | `field_C_meshB` | Ponteiro/Handle para segundo mesh (resultado de `FUN_1009412e` -> `FUN_1008fb05`). |

**Funções Importantes Chamadas:**
| Endereço | Nome/Assinatura | Papel Provável (inferência) |
| :--- | :--- | :--- |
| `0x100940E8` | `FUN_100940e8(int)` | Factory/Getter de recurso primário (Mesh/Model). |
| `0x1009412E` | `FUN_1009412e(int)` | Factory/Getter de recurso secundário (Mesh/Model). |
| `0x1008FB05` | `FUN_1008fb05(int)` | Conversor/Resolver de Handle para Ponteiro Interno (`HandleToMeshPtr`) ou `AddRef`. |

---

## 5. Pseudocódigo Limpo (C-style)

```c
// Estrutura inferida da entidade
typedef struct Entity {
    // ... campos 0x0 a 0x7 ...
    void* meshPrimary;   // Offset 0x08
    void* meshSecondary; // Offset 0x0C
    // ... demais campos ...
} Entity;

// Protótipos das funções auxiliares (inferidos)
void* ResolveMeshResource(int resourceId);      // FUN_1008fb05
void* GetPrimaryMeshResource(int param);        // FUN_100940e8
void* GetSecondaryMeshResource(int param);      // FUN_1009412e

void __fastcall Entity_InitMeshReferences(Entity* entity)
{
    void* resourceHandle;
    void* meshPtr;

    // Inicializa Mesh Primário (Offset 0x08)
    resourceHandle = GetPrimaryMeshResource(0);
    meshPtr = ResolveMeshResource(resourceHandle);
    entity->meshPrimary = meshPtr;

    // Inicializa Mesh Secundário (Offset 0x0C)
    resourceHandle = GetSecondaryMeshResource(0);
    meshPtr = ResolveMeshResource(resourceHandle);
    entity->meshSecondary = meshPtr;
}
```

---

## 6. Observações Finais
*   A função assume que `param_1` é um ponteiro válido para uma estrutura com pelo menos `0x10` bytes.
*   O argumento `0` passado para as funções `Get...Resource` sugere a seleção de um recurso "padrão", "base" ou "índice 0" (inferência).
*   `FUN_1008fb05` atua como um ponto central de resolução de handles, típico do gerenciamento de recursos do Blitz3D (inferência).