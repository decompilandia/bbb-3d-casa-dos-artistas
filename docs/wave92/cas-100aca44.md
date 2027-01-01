# Relatório de tradução — `FUN_100aca44`

## Nome provável
`InitObjectHandle` / inicializador de nó de lista global (inferência). A função aloca e registra um novo objeto em uma lista global compartilhada e vincula esse nó ao objeto passado em `param_1`.

## Parâmetros
- `param_1` (int* implícito): ponteiro para estrutura do objeto a ser inicializada; recebe em `+4` o ponteiro para o novo nó alocado e zera `+0xc`.

## Passo a passo
1. Aloca 24 bytes (`0x18`) em `local_8` (nó candidato).
2. Zera `local_8[1]` (offset +4) e seta `local_8[5]` (offset +20) = 1.
3. Chama `FUN_1008cbab()` (inferência: entrada em seção crítica / lock).
4. Se a lista global `DAT_101337a8` for NULL:
   - Torna `local_8` a cabeça da lista (`DAT_101337a8 = local_8`);
   - Zera `*local_8` (offset 0) e `DAT_101337a8[2]` (offset 8);
   - Anula `local_8` (para não ser liberado depois).
5. Incrementa contador global `_DAT_101337ac`.
6. Chama `FUN_1008cc47()` (inferência: saída da seção crítica / unlock).
7. Se `local_8` ainda não for NULL (caso em que não virou cabeça), libera com `FUN_1008cc5c(local_8)` (inferência: delete).
8. Aloca outro bloco de 24 bytes (`pvVar2`).
9. `pvVar2+4` = `DAT_101337a8` (ponteiro para a cabeça global).
10. `pvVar2+20` = 0.
11. `param_1+4` = `pvVar2` (vincula o nó ao objeto).
12. `param_1+12` = 0.
13. `*pvVar2` = `pvVar2` (auto-referência em offset 0).
14. `pvVar2+8` = `pvVar2` (auto-referência em offset 8) — estrutura de lista circular / sentinel.

## Globais / estruturas
- `DAT_101337a8` (undefined4*): cabeça da lista global de nós (offset 0/4/8/20 usados).
- `_DAT_101337ac`: contador global (int) incrementado a cada chamada.
- Estrutura de 24 bytes (0x18):
  - `+0x00`: ponteiro (self/next, circular)
  - `+0x04`: ponteiro para cabeça global
  - `+0x08`: ponteiro (self/prev, circular)
  - `+0x0c`: (não inicializado aqui; zerado em param_1)
  - `+0x10`: (não usado aqui)
  - `+0x14`: int (flag/contador, 0 ou 1)
- Objeto `param_1`:
  - `+0x04`: ponteiro para o nó alocado
  - `+0x0c`: int (zerado)

## Chamadas importantes
- `FUN_1008cbab()` — inferência: lock de mutex/seção crítica.
- `FUN_1008cc47()` — inferência: unlock.
- `FUN_1008cc5c(ptr)` — inferência: liberação (delete) do nó candidato.
- `operator_new(0x18)` — alocação de 24 bytes.

## Pseudocódigo limpo
```c
void InitObjectHandle(int *obj) {
    Node *candidate = (Node*)operator_new(24);
    candidate->field4 = 0;
    candidate->field20 = 1;

    Lock(); // FUN_1008cbab
    if (g_head == NULL) {
        g_head = candidate;
        candidate->field0 = 0;
        candidate = NULL;
        g_head->field8 = 0;
    }
    g_counter++; // _DAT_101337ac
    Unlock(); // FUN_1008cc47

    if (candidate != NULL) {
        Delete(candidate); // FUN_1008cc5c
    }

    Node *node = (Node*)operator_new(24);
    node->parent = g_head;   // +4
    node->field20 = 0;       // +0x14
    obj->node = node;        // obj+4
    obj->field12 = 0;        // obj+0xc
    node->field0 = node;     // +0  (circular)
    node->field8 = node;     // +8  (circular)
}
```