# Relatório de função `FUN_1009a7ab`

## Nome provável (inferência)
`FreeObject` / `ReleaseResource` — liberador genérico de objeto/recurso, com caminhos especializados para tipos globais `2` e `3`, e fallback para liberador genérico.

## Assinatura provável
```c
void FreeObject(int objectPtr);
```
- `param_1`: ponteiro/identificador do objeto a liberar. Se for `0`, a função retorna sem fazer nada (inferência).

## Comportamento passo a passo
1. Se `param_1 == 0`, retorna imediatamente.
2. Se `DAT_1016a488 == 3`:
   - Configura tratamento de exceções/SEH.
   - Chama `FUN_1009de63(9)`, provavelmente inicialização, validação ou lock de contexto (inferência).
   - Obtém um handle interno com `FUN_1009ffc8(param_1)`.
   - Se esse handle for diferente de `0`, chama `FUN_1009fff3(handle, param_1)`, provavelmente liberação/remoção especializada (inferência).
   - Executa limpeza `FUN_1009a815()`.
   - Se o handle for diferente de `0`, retorna.
3. Caso contrário, se `DAT_1016a488 == 2`:
   - Configura tratamento de exceções/SEH.
   - Chama `FUN_1009de63(9)`.
   - Obtém metadados/buffers com `FUN_100a0d23(param_1, &local_2c, &local_24)`.
   - Se o resultado for diferente de `0`, chama `FUN_100a0d7a(local_2c, local_24, resultado)`, provavelmente liberação dos buffers/metadados (inferência).
   - Executa limpeza `FUN_1009a86d()`.
   - Se o resultado for diferente de `0`, retorna.
4. Se nenhum caminho especializado liberou o objeto, ou o tipo global não é `2` nem `3`, chama o liberador genérico:
   ```c
   (*DAT_10100154)(DAT_1016a484, 0, param_1);
   ```

## Globais relevantes
- `DAT_1016a488`: global inteiro, provável tipo atual de recurso/objeto ou modo de alocação. Valores observados: `2` e `3` selecionam caminhos especializados (inferência).
- `DAT_1016a484`: global ponteiro/identificador de heap, arena ou contexto, passado ao liberador genérico (inferência).
- `DAT_10100154`: ponteiro de função para liberador genérico, com assinatura provável `void (*)(void* contexto, int flags, void* ptr)` (inferência).
- `ExceptionList`, `puStack_c`, `puStack_10`, `local_14`, `local_8`: infraestrutura de SEH/compilador, não são globais de domínio do jogo (inferência).

## Estruturas / offsets
- Não há offsets explícitos de estrutura no trecho decompilado.
- Variáveis locais usadas pelo Ghidra: `local_20`, `local_28`, `local_2c`, `local_24`, `local_14`, `local_8`.
- Os endereços listados acima são os únicos offsets/globais observáveis no código.

## Chamadas importantes
- `FUN_1009de63(9)`: provável preparação/validação/lock de contexto antes da liberação (inferência).
- `FUN_1009ffc8(param_1)`: provável obtenção de handle interno para o caminho do tipo `3` (inferência).
- `FUN_1009fff3(local_20, param_1)`: provável liberação/remoção especializada associada ao handle (inferência).
- `FUN_1009a815()`: provável limpeza/finally do caminho do tipo `3` (inferência).
- `FUN_100a0d23(param_1, &local_2c, &local_24)`: provável obtenção de metadados/buffers para o caminho do tipo `2` (inferência).
- `FUN_100a0d7a(local_2c, local_24, local_28)`: provável liberação dos metadados/buffers obtidos (inferência).
- `FUN_1009a86d()`: provável limpeza/finally do caminho do tipo `2` (inferência).
- `(*DAT_10100154)(DAT_1016a484, 0, param_1)`: liberador genérico fallback (inferência).

## Pseudocódigo limpo
```c
void FreeObject(int objectPtr)
{
    int handleOrResult;

    if (objectPtr == 0) {
        return;
    }

    if (g_currentType == 3) {
        PrepareContext(9);
        handleOrResult = GetInternalHandle(objectPtr);
        if (handleOrResult != 0) {
            ReleaseSpecialized(handleOrResult, objectPtr);
        }
        CleanupType3();
        if (handleOrResult != 0) {
            return;
        }
    }
    else if (g_currentType == 2) {
        PrepareContext(9);
        handleOrResult = GetMetadata(objectPtr, &outA, &outB);
        if (handleOrResult != 0) {
            FreeMetadata(outA, outB, handleOrResult);
        }
        CleanupType2();
        if (handleOrResult != 0) {
            return;
        }
    }

    GenericFree(g_heapOrContext, 0, objectPtr);
}
```