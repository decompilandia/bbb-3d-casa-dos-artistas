# Relatório de tradução — `FUN_1000b9bc`

## Nome provável (inferência)
Rotina de processamento/limpeza condicional de listas ligadas globais, com três etapas independentes controladas por parâmetros/flags.

## Assinatura observada
```c
void FUN_1000b9bc(int *param_1, int param_2, int param_3)
```

## Parâmetros
- `param_1`: ponteiro usado apenas como verificação de não-nulo; se não for `NULL`, a primeira lista é processada. O valor original é sobrescrito pela cabeça da lista global em `DAT_100fa91c` (inferência).
- `param_2`: flag; se diferente de `0`, processa/esvazia a segunda lista global.
- `param_3`: flag; se diferente de `0`, processa/esvazia a terceira lista global.

## Passo a passo
1. Se `param_1 != NULL`:
   - Obtém o primeiro nó da lista cujo sentinela/endereço base é `DAT_100fa91c`, via `*DAT_100fa91c`.
   - Enquanto o nó atual não for o sentinela `DAT_100fa91c`:
     - Lê `iVar1 = nó[3]`, ou seja, campo no offset `+0x0C` (inferência: payload/objeto associado ao nó).
     - Chama `FUN_10044c20()` sem argumentos.
     - Se o retorno for `0`:
       - Chama `FUN_10009dcb(iVar1)`, provavelmente liberação/remoção do objeto do nó.
       - Reinicia a iteração a partir de `*DAT_100fa91c`.
     - Caso contrário:
       - Chama `FUN_1000cfad()`; não há avanço explícito visível no decompilado (inferência: efeito colateral/avanço implícito ou omissão da decompilação).
2. Se `param_2 != 0`:
   - Enquanto `DAT_100fa944 != 0`:
     - Chama `FUN_10006ded(*(undefined4 *)(*DAT_100fa93c + 0xC))`.
     - Ou seja, obtém o primeiro nó da lista com sentinela `DAT_100fa93c`, lê seu campo `+0x0C` e passa para `FUN_10006ded`.
3. Se `param_3 != 0`:
   - Enquanto `DAT_100fa934 != 0`:
     - Chama `FUN_10006af8(*(undefined4 *)(*DAT_100fa92c + 0xC))`.
     - Mesmo padrão da etapa anterior, usando sentinela `DAT_100fa92c` e contador `DAT_100fa934`.

## Globais e estruturas (offsets)
- `DAT_100fa91c`: provável sentinela/cabeça de lista ligada; offset `0` contém ponteiro para o próximo nó (`*DAT_100fa91c`).
- Nó da primeira lista:
  - offset `0x00`: próximo nó (inferência).
  - offset `0x0C`: payload/objeto (`param_1[3]`).
- `DAT_100fa93c`: provável sentinela/cabeça da segunda lista; `*DAT_100fa93c` é o primeiro nó.
- `DAT_100fa944`: contador/quantidade associado à segunda lista (inferência).
- `DAT_100fa92c`: provável sentinela/cabeça da terceira lista; `*DAT_100fa92c` é o primeiro nó.
- `DAT_100fa934`: contador/quantidade associado à terceira lista (inferência).
- Campos `+0x0C` nas listas 2 e 3: payload/objeto passado às funções de remoção (inferência).

## Chamadas importantes
- `FUN_10044c20()`: teste/condição global sem argumentos; retorno `0` dispara remoção do objeto da primeira lista.
- `FUN_10009dcb(iVar1)`: provável liberação/remoção do objeto associado ao nó da primeira lista.
- `FUN_1000cfad()`: chamada no ramo alternativo da primeira lista; função exata não determinável pelo trecho (inferência).
- `FUN_10006ded(...)`: provável liberação/remoção de objeto da segunda lista.
- `FUN_10006af8(...)`: provável liberação/remoção de objeto da terceira lista.

## Pseudocódigo limpo
```c
void FUN_1000b9bc(void *unused_or_context, int flag_list2, int flag_list3)
{
    if (unused_or_context != NULL) {
        /* Lista 1: sentinela em 0x100fa91c */
        for (Node *node = *(Node **)0x100fa91c;
             node != (Node *)0x100fa91c;
             /* avanço não visível no ramo else */) {
            void *obj = node->field_0C; /* offset +0x0C */

            if (FUN_10044c20() == 0) {
                FUN_10009dcb(obj);
                node = *(Node **)0x100fa91c; /* reinicia */
            } else {
                FUN_1000cfad();
                /* Inferência: avanço/efeito colateral não representado explicitamente */
            }
        }
    }

    if (flag_list2 != 0) {
        while (*(int *)0x100fa944 != 0) {
            FUN_10006ded(*(void **)(*(void **)0x100fa93c + 0x0C));
        }
    }

    if (flag_list3 != 0) {
        while (*(int *)0x100fa934 != 0) {
            FUN_10006af8(*(void **)(*(void **)0x100fa92c + 0x0C));
        }
    }
}
```