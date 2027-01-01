# Relatório de Função Decompilada

## Nome provável
`CleanupGlobalResources` / `FreeAudioOrDeviceHandles` (inferência — função de liberação de recursos globais)

## Assinatura
```c
void FUN_100d35ae(void);
```
Sem parâmetros, retorno `void`.

## Passo a passo
1. Verifica se o ponteiro global `DAT_1013a9d0` é não-nulo.
2. Se for, chama o método da vtable no offset `+0x14` passando quatro zeros (`0,0,0,0`).
3. Re-verifica `DAT_1013a9d0`; se ainda não-nulo, chama o método no offset `+0x98`, depois o método no offset `+0x08` (provável `Release`/`Free`), e zera o ponteiro.
4. Verifica `DAT_1013a9d4`; se não-nulo, chama método `+0x08` e zera.
5. Verifica `DAT_1013a9d8`; se não-nulo, chama método `+0x08` e zera.
6. Verifica `DAT_1013a9cc`; se não-nulo, chama método `+0x08` e zera.
7. Retorna.

## Globais / Estruturas (offsets)
| Símbodo | Tipo inferido | Uso |
|---|---|---|
| `DAT_1013a9d0` | `int*` (objeto COM-like/BBObject) | Recurso principal; vtable offsets `+0x14`, `+0x98`, `+0x08` |
| `DAT_1013a9d4` | `int*` | Recurso secundário; vtable offset `+0x08` |
| `DAT_1013a9d8` | `int*` | Recurso secundário; vtable offset `+0x08` |
| `DAT_1013a9cc` | `int*` | Recurso secundário; vtable offset `+0x08` |

Offsets de vtable observados:
- `+0x08` — provável `Release`/`Free`/destrutor (inferência)
- `+0x14` — método com 4 parâmetros int (chamado com zeros); provável `Reset`/`Set`/`Clear` (inferência)
- `+0x98` — método sem args visíveis além do `this`; provável `Stop`/`Flush`/`Commit` (inferência)

## Chamadas importantes
- Chamada indireta via vtable em `DAT_1013a9d0 + 0x14` com `(this, 0, 0, 0, 0)`.
- Chamada indireta via vtable em `DAT_1013a9d0 + 0x98` com `(this)`.
- Chamada indireta via vtable em `DAT_1013a9d0 + 0x08` com `(this)` (liberação).
- Chamadas indiretas via vtable em `DAT_1013a9d4/d8/cc + 0x08` com `(this)` (liberação).

## Pseudocódigo limpo
```c
void CleanupGlobalResources(void)
{
    if (g_objMain != NULL) {
        g_objMain->vtbl->method_0x14(g_objMain, 0, 0, 0, 0);   // inferência: Reset/Clear
        if (g_objMain != NULL) {
            g_objMain->vtbl->method_0x98(g_objMain);             // inferência: Stop/Flush
            g_objMain->vtbl->Release(g_objMain);                 // inferência
            g_objMain = NULL;
        }
    }

    if (g_objA != NULL) {
        g_objA->vtbl->Release(g_objA);
        g_objA = NULL;
    }

    if (g_objB != NULL) {
        g_objB->vtbl->Release(g_objB);
        g_objB = NULL;
    }

    if (g_objC != NULL) {
        g_objC->vtbl->Release(g_objC);
        g_objC = NULL;
    }
}
```