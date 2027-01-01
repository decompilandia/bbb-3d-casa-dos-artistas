# Relatório de tradução — `FUN_1000fe7d`

## Nome provável
`LeftRotate` / rotação à esquerda em árvore binária balanceada (inferência: padrão clássico de rotação; possivelmente árvore rubro-negra).

## Assinatura
```c
void __thiscall FUN_1000fe7d(void *this, Node *node)
```
No código original:
```c
void __thiscall FUN_1000fe7d(int param_1, int param_2)
```

## Parâmetros
- `param_1` (`this`): contexto/objeto da árvore ou nó de referência usado para atualizar o ponteiro especial da raiz/sentinela (inferência).
- `param_2`: nó sobre o qual a rotação à esquerda será aplicada.

## Passo a passo
1. Obtém o filho direito de `param_2` em `piVar1` (`param_2->right`).
2. Move o filho esquerdo de `piVar1` para ser o novo filho direito de `param_2`.
3. Se esse filho movido não for o sentinela global `DAT_100fa998`, atualiza seu ponteiro de pai para `param_2`.
4. Define o pai de `piVar1` como o antigo pai de `param_2`.
5. Atualiza o ponteiro do pai em relação a `param_2`:
   - Caso especial: se `param_2` for o nó referenciado por `*(param_1 + 4) + 4`, atualiza esse campo para `piVar1`.
   - Caso contrário, obtém o pai de `param_2`; se `param_2` era filho esquerdo, substitui o filho esquerdo por `piVar1`; se era filho direito, substitui o filho direito por `piVar1`.
6. Define `param_2` como filho esquerdo de `piVar1`.
7. Define `piVar1` como pai de `param_2`.

## Globais / estruturas (offsets)
Estrutura de nó inferida:
- offset `+0`: filho esquerdo (`left`)
- offset `+4`: pai (`parent`)
- offset `+8`: filho direito (`right`)

Contexto/objeto em `param_1`:
- offset `+4`: ponteiro para um nó cujo campo `+4` é usado no caso especial de atualização da raiz/sentinela (inferência).

Global:
- `DAT_100fa998`: sentinela/nil global usado como nó nulo (inferência).

## Chamadas importantes
Nenhuma chamada de função importante; a rotina opera apenas por leituras/escritas de ponteiros.

## Pseudocódigo limpo
```c
void LeftRotate(TreeContext *ctx, Node *x)
{
    Node *y = x->right;

    // Move subárvore esquerda de y para direita de x
    x->right = y->left;
    if (y->left != NIL) {
        y->left->parent = x;
    }

    // Liga y ao pai de x
    y->parent = x->parent;

    // Atualiza o ponteiro do pai para y
    if (x == *(Node **)(ctx + 4)->parent) { // caso especial de raiz/sentinela (inferência)
        *(Node **)(ctx + 4)->parent = y;
    } else {
        Node *p = x->parent;
        if (x == p->left) {
            p->left = y;
        } else {
            p->right = y;
        }
    }

    // Coloca x como filho esquerdo de y
    y->left = x;
    x->parent = y;
}
```