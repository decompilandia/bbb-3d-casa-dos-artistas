# Relatório de Análise de Função Descompilada

### 1. Identificação
*   **Nome Provável:** `CreateEntityFromTemplate` ou `LoadMeshAnimation`
*   **Endereço:** `0x1006a0eb`
*   **Origem:** Executável do jogo Blitz3D (Casa dos Artistas/BBB3D).
*   **Inferência:** A função aloca um objeto (struct), copia dados de um "template" (parâmetro de entrada) e processa uma lista de sub-objetos ou "bones" (malha/esqueleto).

---

### 2. Parâmetros e Variáveis
*   **Parâmetro de Entrada:**
    *   `iVar1` (originado de `*(int *)(unaff_EBP + 8)`): Ponteiro para a estrutura de dados **Template/Fonte**.
*   **Parâmetro de Saída:**
    *   `extraout_ECX`: Ponteiro para a nova estrutura **Objeto Criado** (retornado no registro ECX, padrão *thiscall*).
*   **Variáveis Locais:**
    *   `iVar5`: Contador/Tamanho da lista deSub-itens.
    *   `pvVar4`: Ponteiro para memória alocada dinamicamente (`_malloc`).
    *   `bVar6`: Flag booleana para verificação de objeto nulo ou tipo especial.

---

### 3. Estruturas de Dados Inferidas (Offsets)
Observando os acessos à memória via ponteiro `iVar1` (Template) e `extraout_ECX` (Objeto):

**Estrutura do Template (`iVar1`):**
*   `+0x08`: Ponteiro para lista de sub-itens (ex: `pChildren`).
*   `+0x0C`: Campo A (ex: `ID` ou `Flags` - copiado para +0xC).
*   `+0x10`: Campo B (ex: `Transformation` ou `State` - copiado para +0x10).
*   `+0x14`: Campo C (Byte).
*   `+0x18`: Campo D (Byte).

**Estrutura do Objeto Criado (`extraout_ECX`):**
*   `+0x00`: Ponteiro para Tabela de Funções Virtuais (VTable).
*   `+0x04`: Contador/Estado (inicializado com 1).
*   `+0x08`: Ponteiro buffer dinâmico (ou nulo).
*   `+0x0C`: Campoherdado do Template.
*   `+0x10`: Campo herdado do Template.
*   `+0x14`: Campo herdado (Byte).
*   `+0x18`: Campo herdado (Byte).

---

### 4. Passo a Passo da Execução
1.  **Inicialização:** Chama `FUN_1007622c` (provável verificação/lock do engine).
2.  **Alocação:** Define a VTable inicial (`PTR_LAB_100d1e3c`) e copia campos básicos do Template para o novo objeto.
3.  **Setup:** Chama `FUN_10001fd7(0)` e `FUN_10001e5b`. *Inferência: Preparação do contexto gráfico ou gerenciador de memória.*
4.  **Verificação de Condicional:** Compara o ponteiro do Template (`iVar1`) com uma variável global `DAT_100fe5d0`.
    *   **Caminho Verdadeiro:** Se for igual ao global (provavelmente um objeto "Nulo" ou padrão):
        *   Chama `FUN_1006a2be` e `FUN_10069d5b`. *Inferência: Criação rápida de objeto padrão.*
    *   **Caminho Falso:** Processamento completo:
        *   Lê a quantidade de sub-itens (`iVar5`) do objeto.
        *   Aloca memória (`_malloc`) para o array de sub-itens.
        *   **Loop:** Itera sobre a lista de sub-itens do Template. Copia os ponteiros e chama `FUN_10016945` para cada um. *Inferência: Incrementa referência (AddRef) ou copia sub-objetos.*
5.  **Finalização:** Atualiza estados e retorna o objeto criado.

---

### 5. Chamadas Importantes
*   `_malloc`: Alocação dinâmica de memória.
*   `FUN_10016945`: Chamada dentro do loop. **Alta probabilidade de ser `AddRef` ou `CloneObject`**, garantindo que os sub-objetos sejam mantidos na memória.
*   `FUN_1006c77d`: Chamada se `_malloc` falhar. **Probabilidade de ser `RuntimeError` ou `Exit`**.
*   `FUN_1007622c`: Inicialização do escopo da função.

---

### 6. Pseudocódigo Limpo

```c
// Tipo inferido
typedef struct EntityTemplate {
    void* pVTable;
    void* pChildrenList;
    int   Field_C;
    int   Field_10;
    byte  Field_14;
    byte  Field_18;
} EntityTemplate;

Entity* CreateEntity(Entity* pTemplate) {
    Entity* pNewObj;
    void* pChildrenBuffer;
    int count;
    int i;

    // Inicialização do Engine/Contexto
    Engine_Lock(); // FUN_1007622c
    
    // Alocação e Cópia Superficial (Shallow Copy)
    pNewObj = AllocateObject();
    pNewObj->pVTable = &VTable_Entity; // PTR_LAB_100d1e3c
    pNewObj->refCount = 1;
    pNewObj->Field_C  = pTemplate->Field_C;
    pNewObj->Field_10 = pTemplate->Field_10;
    pNewObj->Field_14 = pTemplate->Field_14;
    pNewObj->Field_18 = pTemplate->Field_18;

    PrepareContext(0);
    SetupHandler(pTemplate + 0x18, 0, GlobalHandler); // FUN_10001e5b

    // Verifica se é o objeto Nulo/Global especial
    if (pTemplate == GlobalNullEntity) { // DAT_100fe5d0
        Entity* pDefault = CreateDefaultEntity(); // FUN_1006a2be
        AssignHandler(pDefault, 0x3F, pNewObj, 0);
        // ...
    } else {
        // Processamento de filhos/ossos
        count = pNewObj->Field_C; // Ou valor recuperado em iVar5
        
        if (count > 0) {
            pChildrenBuffer = malloc(count * 4);
            pNewObj->pChildren = pChildrenBuffer;
            
            if (!pChildrenBuffer) {
                RuntimeError("Falha malloc"); // FUN_1006c77d
            }

            // Loop de cópia referencial
            for (i = count - 1; i >= 0; i--) {
                void* childPtr = pTemplate->pChildrenList[i];
                pNewObj->pChildren[i] = childPtr;
                
                if (childPtr) {
                    IncreaseRefCount(childPtr); // FUN_10016945 (Inferência AddRef)
                }
            }
        }
    }

    FinalizeObject(); // FUN_10069550
    return pNewObj;
}
```