# Relatório de tradução — `FUN_100ce68b`

## Nome provável
`inicializar_tabela_de_metodos` / `configurar_callbacks_do_objeto` (inferência).  
A função parece preencher uma tabela de ponteiros de função (vtable/callbacks) de um objeto/estrutura.

## Parâmetros
- `param_1` (`int` usado como ponteiro): objeto/estrutura cujos campos de função serão inicializados.

## Passo a passo
1. Recebe um ponteiro para uma estrutura em `param_1`.
2. Preenche vários campos consecutivos, de `+0x180` até `+0x1d8`, com ponteiros de função.
3. A maioria dos campos recebe `FUN_100ce793`, provavelmente um handler padrão/no-op (inferência).
4. Campos específicos recebem rótulos de código:
   - `+0x188` → `LAB_100ce796`
   - `+0x1b0` → `LAB_100ce7a4`
   - `+0x1b4` → `LAB_100ce7bd`
   - `+0x1d0` → `LAB_100ce8f5`
5. Retorna sem valor.

## Globais / estruturas (offsets)
Campos inicializados na estrutura apontada por `param_1`:

| Offset | Decimal | Valor atribuído |
|---|---:|---|
| `+0x180` | 384 | `FUN_100ce793` |
| `+0x184` | 388 | `FUN_100ce793` |
| `+0x188` | 392 | `LAB_100ce796` |
| `+0x18c` | 396 | `FUN_100ce793` |
| `+0x190` | 400 | `FUN_100ce793` |
| `+0x194` | 404 | `FUN_100ce793` |
| `+0x198` | 408 | `FUN_100ce793` |
| `+0x19c` | 412 | `FUN_100ce793` |
| `+0x1a0` | 416 | `FUN_100ce793` |
| `+0x1a4` | 420 | `FUN_100ce793` |
| `+0x1a8` | 424 | `FUN_100ce793` |
| `+0x1ac` | 428 | `FUN_100ce793` |
| `+0x1b0` | 432 | `LAB_100ce7a4` |
| `+0x1b4` | 436 | `LAB_100ce7bd` |
| `+0x1b8` | 440 | `FUN_100ce793` |
| `+0x1bc` | 444 | `FUN_100ce793` |
| `+0x1c0` | 448 | `FUN_100ce793` |
| `+0x1c4` | 452 | `FUN_100ce793` |
| `+0x1c8` | 456 | `FUN_100ce793` |
| `+0x1cc` | 460 | `FUN_100ce793` |
| `+0x1d0` | 464 | `LAB_100ce8f5` |
| `+0x1d4` | 468 | `FUN_100ce793` |
| `+0x1d8` | 472 | `FUN_100ce793` |

Observação: no código original, `+0x1d4` é atribuído antes de `+0x1d0`; o estado final é o listado acima.

## Chamadas importantes
- `FUN_100ce793`: handler padrão atribuído à maioria dos slots (inferência: função vazia/no-op ou comportamento genérico).
- `LAB_100ce796`, `LAB_100ce7a4`, `LAB_100ce7bd`, `LAB_100ce8f5`: rótulos de código usados como handlers específicos em slots selecionados (inferência).

## Pseudocódigo limpo

```c
void inicializar_tabela_de_metodos(void *objeto)
{
    objeto->slot_0x180 = FUN_100ce793;
    objeto->slot_0x184 = FUN_100ce793;
    objeto->slot_0x188 = LAB_100ce796;
    objeto->slot_0x18c = FUN_100ce793;
    objeto->slot_0x190 = FUN_100ce793;
    objeto->slot_0x194 = FUN_100ce793;
    objeto->slot_0x198 = FUN_100ce793;
    objeto->slot_0x19c = FUN_100ce793;
    objeto->slot_0x1a0 = FUN_100ce793;
    objeto->slot_0x1a4 = FUN_100ce793;
    objeto->slot_0x1a8 = FUN_100ce793;
    objeto->slot_0x1ac = FUN_100ce793;
    objeto->slot_0x1b0 = LAB_100ce7a4;
    objeto->slot_0x1b4 = LAB_100ce7bd;
    objeto->slot_0x1b8 = FUN_100ce793;
    objeto->slot_0x1bc = FUN_100ce793;
    objeto->slot_0x1c0 = FUN_100ce793;
    objeto->slot_0x1c4 = FUN_100ce793;
    objeto->slot_0x1c8 = FUN_100ce793;
    objeto->slot_0x1cc = FUN_100ce793;
    objeto->slot_0x1d4 = FUN_100ce793;
    objeto->slot_0x1d0 = LAB_100ce8f5;
    objeto->slot_0x1d8 = FUN_100ce793;
}
```