# Relatório de tradução — `FUN_1001b9df`

## Nome provável
`InitObjectWithContext` / inicialização de objeto com contexto global (inferência).

## Parâmetros
- `param_1` (`int`/ponteiro): objeto/estrutura a ser inicializada. Campos usados: `+4` e `+12`.

## Passo a passo
1. Aloca uma estrutura temporária de `0x14` (20) bytes.
2. Inicializa `temp[1] = 0` (offset `+4`) e `temp[4] = 1` (offset `+16`).
3. Chama `FUN_100694b4()` (rotina auxiliar, possivelmente lock/entrada em seção crítica — inferência).
4. Se o global `DAT_100face4` for `NULL`:
   - torna a estrutura temporária o singleton global;
   - zera `*global` (offset `+0`) e `global[2]` (offset `+8`);
   - anula o ponteiro local `temp`.
5. Incrementa o contador global `_DAT_100face8`.
6. Chama `FUN_10069550()` (rotina auxiliar, possivelmente unlock/saída — inferência).
7. Se `temp` ainda não foi consumido, chama `FUN_10069565(temp)` (possível liberação/destruição — inferência).
8. Aloca uma segunda estrutura de `0x14` bytes (`pvVar2`).
9. Define `pvVar2[1] = DAT_100face4` (offset `+4`) e `pvVar2[4] = 0` (offset `+16`).
10. Define `param_1 + 4 = pvVar2` e `param_1 + 12 = 0`.
11. Define `*pvVar2 = pvVar2` (offset `+0`) e `pvVar2[2] = pvVar2` (offset `+8`), criando autoligação circular.
12. Retorna.

## Globais / estruturas (offsets)
- `DAT_100face4`: ponteiro global para estrutura singleton/contexto de 20 bytes.
  - `+0`: campo genérico/ponteiro.
  - `+4`: campo inicializado em `0` no singleton.
  - `+8`: campo inicializado em `0` no singleton.
  - `+16`: campo usado como contador/flag (`1` na temporária).
- `_DAT_100face8`: contador global incrementado a cada chamada.
- Estrutura temporária/alocada (`0x14` bytes): campos nos offsets `0`, `4`, `8`, `16`.
- Estrutura vinculada a `param_1` (`0x14` bytes): campos nos offsets `0`, `4`, `8`, `16`.
- `param_1`:
  - `+4`: ponteiro para a estrutura alocada.
  - `+12`: inicializado com `0`.

## Chamadas importantes
- `operator_new(0x14)`: alocação de 20 bytes.
- `FUN_100694b4()`: rotina auxiliar sem argumentos (inferência: entrada em lock/seção crítica).
- `FUN_10069550()`: rotina auxiliar sem argumentos (inferência: saída de lock/seção crítica).
- `FUN_10069565(local_8)`: rotina auxiliar com ponteiro (inferência: liberação/destruição da temporária não usada).

## Pseudocódigo limpo
```c
void InitObjectWithContext(int *obj) // inferência
{
    TempStruct *temp = (TempStruct *)operator_new(0x14);

    temp->field_4 = 0;
    temp->field_16 = 1;

    FUN_100694b4(); // inferência: lock

    if (g_context == NULL) {
        g_context = temp;
        g_context->field_0 = 0;
        temp = NULL;
        g_context->field_8 = 0;
    }

    g_counter++;

    FUN_10069550(); // inferência: unlock

    if (temp != NULL) {
        FUN_10069565(temp); // inferência: free/delete
    }

    LinkedStruct *node = (LinkedStruct *)operator_new(0x14);
    node->field_4 = g_context;
    node->field_16 = 0;

    obj->field_4 = node;
    obj->field_12 = 0;

    node->field_0 = node;
    node->field_8 = node;
}
```