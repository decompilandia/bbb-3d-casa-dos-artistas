# Relatório de função `FUN_1008d0fc`

## Nome provável (inferência)
`RemoveListNodeAndRecycleObject` — remove um nó de uma lista duplamente encadeada, recicla/libera o objeto associado movendo-o para uma lista global, e retorna o próximo nó.

## Parâmetros
- `param_1`: ponteiro para um nó de lista (`int *`).  
  - offset `0`: ponteiro para nó anterior (`prev`).
  - offset `4`: ponteiro para próximo nó (`next`).
  - offset `8`: ponteiro para objeto associado (`obj`).
  - offset `24` (`param_1 + 6` bytes): flag de byte, zerada na limpeza.

## Passo a passo
1. Se `param_1 == NULL` ou `param_1[2] == 0`, retorna `NULL`.
2. Obtém `obj = param_1[2]`.
3. Chama `FUN_1008a5ad(obj[2])` (objeto em offset `+8`).
   - Se retorno diferente de `0`, não faz limpeza e retorna `param_1`.
   - Se retorno `0`, executa limpeza.
4. Chama `FUN_1008a3fe(obj[2], 0)`.
5. Zera o byte em `param_1 + 24`.
6. Remove `obj` de sua lista duplamente encadeada atual:
   - `obj->prev->next = obj->next`
   - `obj->next->prev = obj->prev`
7. Insere `obj` na lista global cujo sentinela está em `PTR_DAT_100e885c + 0x8c`:
   - `obj->prev = PTR_DAT_100e885c + 0x8c`
   - `obj->next = *(PTR_DAT_100e885c + 0x90)`
   - `(obj->prev)->next = obj`
   - `(obj->next)->prev = obj`
8. Limpa o bit `0x20` em `obj + 0x34`.
9. Remove `param_1` de sua lista duplamente encadeada:
   - `next = param_1->next`
   - `param_1->prev->next = next`
   - `next->prev = param_1->prev`
   - `param_1->next = param_1`
   - `param_1->prev = param_1`
10. Retorna `next`.

## Globais / estruturas (offsets)
- `PTR_DAT_100e885c`: ponteiro global para estrutura/manager.
  - `+0x8c`: base de nó sentinela da lista global de reciclagem.
  - `+0x90`: campo `next` desse sentinela.
- Objeto `obj = param_1[2]`:
  - offset `0`: `prev` na lista do objeto.
  - offset `4`: `next` na lista do objeto.
  - offset `8`: ponteiro passado para `FUN_1008a5ad` e `FUN_1008a3fe`.
  - offset `0x34`: flags `uint`; bit `0x20` é limpo.
- Nó `param_1`:
  - offset `0`: `prev`.
  - offset `4`: `next`.
  - offset `8`: ponteiro para `obj`.
  - offset `24`: flag de byte.

## Chamadas importantes
- `FUN_1008a5ad(ptr)`: teste sobre o recurso em `obj + 8` (inferência: verifica uso/bloqueio).
- `FUN_1008a3fe(ptr, 0)`: operação sobre o recurso em `obj + 8` (inferência: desativa/libera).

## Pseudocódigo limpo
```c
int *FUN_1008d0fc(int *node)
{
    if (node == NULL || node->obj == NULL)
        return NULL;

    Obj *obj = node->obj;

    if (FUN_1008a5ad(obj->ptr8) != 0)
        return node; // inferência: recurso ainda em uso

    FUN_1008a3fe(obj->ptr8, 0);
    node->byte24 = 0;

    // remove obj da lista atual
    obj->prev->next = obj->next;
    obj->next->prev = obj->prev;

    // insere obj na lista global de reciclagem
    obj->prev = (Node *)(g + 0x8c);
    obj->next = *(Node **)(g + 0x90);
    obj->prev->next = obj;
    obj->next->prev = obj;

    obj->flags &= ~0x20;

    // remove node da lista atual e o torna auto-referenciado
    int *next = node->next;
    node->prev->next = next;
    next->prev = node->prev;
    node->next = node;
    node->prev = node;

    return next;
}
```