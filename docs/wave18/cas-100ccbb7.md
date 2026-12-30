# Relatório de Análise de Função Descompilada

## Identificação
- **Nome Provável:** `Entity_AssignTarget` (Atribuir Alvo/Entidade)
- **Endereço:** `0x100ccbb7`
- **Retorno:** `undefined1` (provavelmente `bool` ou `char`, indicando sucesso/falha).

## Parâmetros
1.  `param_1` (int): Ponteiro para a estrutura da **Entidade Atual** (ex: Participante).
2.  `param_2` (int): Ponteiro para a estrutura da **Entidade Alvo** (ex: Item ou outro Participante).

## Passo a Passo da Execução
1.  **Log/Trava:** Chama `FUN_100cea24` (provável função de log ou lock de thread) com uma global `DAT_1015b1c0`.
2.  **Verificação de Alvo:** Verifica o offset `0x168` de `param_2`. Se for nulo (0), define o código de erro global (`DAT_101337d8`) como `0xE` (14) e pula para o final retornando falha.
3.  **Configuração Básica:**
    *   Chama `FUN_100ccd5f(param_1)` (provável limpeza ou reset do estado anterior).
    *   Salva `param_2` no offset `0x5c` de `param_1` (Associação direta: `Atual->Alvo = Alvo`).
4.  **Verificação de Flag (0x40):**
    *   Prepara um ponteiro `puVar1` apontando para `param_1 + 0xc4`.
    *   Verifica se o byte em `param_2 + 0x125` contém a flag `0x40`.
    *   **Se tiver:** Copia o valor de `param_2 + 0x168` para `puVar1`.
    *   **Se não tiver:** Chama uma função de criação/busca através de um ponteiro de função em `DAT_10138b80 + 0x14`. Se falhar, copia o valor default ou trata erro.
5.  **Processamento de Dados Complementares:**
    *   Verifica flags em `param_2 + 0x124` e uma condição global em `PTR_DAT_1011b8c4`.
    *   Executa lógica condicional complexa: se flag `0x4000` estiver ligada, copia dado de `param_2 + 0x170` para `param_1 + 0xcc`. Caso contrário, chama uma função virtual do objeto referenciado.
    *   Se qualquer operação falhar aqui, define erro global para `5` e retorna falha.
6.  **Finalização:** Chama `FUN_100cea36` (liberação de trava/log) e retorna `true` (1) ou `false` (0).

## Globais e Estruturas (Offsets Inferidos)
### Estrutura: Entidade/Participante (`param_1` & `param_2`)
- **0x5c:** Ponteiro para Entidade Alvo (`Entity* target`).
- **0x124:** Campo de Flags (Máscara de bits). Observados bits `0x1000` e `0x4000`.
- **0x125:** Campo de Flags (Byte). Observado bit `0x40` (Possivelmente flag "Pronto" ou "Estado Especial").
- **0x168:** Ponteiro para Objeto Base/Recurso (`void* objectHandle`).
- **0x170:** Ponteiro para Dados Estendidos (`void* extendedData`).

### Estrutura: Entidade Atual (`param_1`)
- **0xc4:** Ponteiro/Handle para recurso (Possivelmente `AssetHandle` ou `MeshRef`).
- **0xcc:** Campo de Dados/Contexto (Possivelmente `void* context` ou `TextureRef`).

### Variáveis Globais
- **DAT_101337d8:** Variável de Estado Global / Código de Erro (Possivelmente `g_gameState` ou `g_lastError`).
    - Valor `0xE` (14): Erro de "Alvo Inválido".
    - Valor `5`: Erro genérico de execução.
- **DAT_10138b80:** Tabela de Funções Virtual ou Gerenciador de Objetos.

## Chamadas Importantes
- **`FUN_100cea24` / `FUN_100cea36`:** Par de funções de entrada/saída crítica (Lock/Unlock Mutex ou Log Start/Stop).
- **`FUN_100ccd5f`:** `Entity_ClearTarget` ou `Entity_ResetState`.
- **`(*(code *)**(undefined4 **)*puVar1)`:** Chamada de método virtual do objeto apontado por `puVar1`.

## Pseudocódigo Limpo
```c
bool Entity_AssignTarget(Entity* current, Entity* target) {
    bool success = false;
    FUN_Lock(DAT_GLOBAL_LOCK);

    // Verificação de validade do alvo
    if (target->objectHandle == NULL) { // Offset 0x168
        g_lastError = 0xE; // Error Code: Invalid Target
        goto cleanup;
    }

    // Inicialização da associação
    Entity_ClearTarget(current); // FUN_100ccd5f
    current->targetEntity = target; // Offset 0x5c

    void** resourceSlot = (void**)(current + 0xc4);

    // Verifica Flag Special (0x40)
    if (target->flagsByte & 0x40) {
        *resourceSlot = target->objectHandle;
    } else {
        // Tentativa de criação via Manager/VTable
        int result = Manager_CreateObject(DAT_10138b80, target->objectHandle, resourceSlot);
        if (result == 0) goto process_data; // Sucesso na criação ou já existe
        // Note: O código original tem lógica complexa de goto aqui
    }

process_data:
    // Verifica condições globais e flags adicionais (0x1000)
    if (PTR_GLOBAL_CONFIG->condition && (target->flags & 0x1000)) {
        
        // Se flag 0x4000 NÃO estiver presente, tenta obter dados via função virtual
        if (!(target->flags & 0x4000)) {
            // Chamada virtual complexa
            int vResult = (*resourceSlot)->vtable->method0(resourceSlot, &CONST_DATA_101035d0, current->contextData);
            if (vResult != 0) {
                g_lastError = 5; // Error Code: Execution Failure
                goto cleanup;
            }
        } else {
            // Se flag 0x4000 presente, copia direto
            current->contextData = target->extendedData; // Offset 0xcc <- 0x170
        }
    }
    success = true;

cleanup:
    FUN_Unlock(DAT_GLOBAL_LOCK);
    return success;
}
```
*(Nota: Estruturas como `Entity` e nomes como `Manager_CreateObject` são inferências baseadas no padrão de uso.)*