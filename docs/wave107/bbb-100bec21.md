# Relatório de decompilação — `FUN_100bec21`

## Nome provável (inferência)
`ProcessarEstadoDoDecodificador` / `AtualizarEstadoDeCarregamento` — função de máquina de estados de um contexto de decodificação/carregamento.

## Assinatura
```c
int FUN_100bec21(int *contexto);
```

## Parâmetros
- `contexto`: ponteiro para uma estrutura de contexto (inferência), tratada como vetor de `int`.

## Comportamento passo a passo
1. Lê o estado atual em `contexto[5]`.
2. Se o estado for `200` (`0xC8`):
   - chama o método no slot `+4` do objeto apontado por `contexto[100]`, passando `contexto`;
   - chama o método no slot `+8` do objeto apontado por `contexto[6]`, passando `contexto`;
   - altera o estado para `201` (`0xC9`).
3. Se o estado não for `201` (`0xC9`) após o tratamento acima:
   - se for `202` (`0xCA`), retorna `1`;
   - se for maior que `202` e menor que `209`, ou igual a `210` (`0xD2`), chama o método no slot `0` do objeto apontado por `contexto[100]` e retorna seu resultado;
   - caso contrário, registra erro no objeto apontado por `*contexto`: campo `+0x14` recebe `20`, campo `+0x18` recebe o estado atual, chama o método no slot `0` desse objeto e retorna `0`.
4. Para os estados `200` (após transição) ou `201`:
   - chama o método no slot `0` do objeto apontado por `contexto[100]`;
   - se retornar `1`, chama `FUN_100becbd(contexto)` e altera o estado para `202` (`0xCA`);
   - retorna o resultado dessa chamada.

## Globais / estruturas (offsets observados)
Nenhuma global direta identificada no trecho. Offsets relativos a `contexto` (índices em `int`, 4 bytes cada):

| Campo | Offset em bytes | Uso |
|---|---:|---|
| `contexto[0]` | `0x00` | ponteiro para objeto de erro/handler; método slot `0` chamado com `contexto` |
| `contexto[5]` | `0x14` | estado atual da máquina de estados |
| `contexto[6]` | `0x18` | ponteiro para objeto secundário; método slot `+8` chamado com `contexto` |
| `contexto[100]` | `0x190` | ponteiro para objeto principal/decodificador; métodos slots `0` e `+4` chamados com `contexto` |

Offsets no objeto de erro (`*contexto`):

| Campo | Offset em bytes | Uso |
|---|---:|---|
| `+0x14` | `20` decimal | código de erro atribuído (`0x14`) |
| `+0x18` | `24` decimal | estado que causou o erro |

## Chamadas importantes
- `FUN_100becbd(contexto)` — helper chamado quando o método principal retorna `1`; provavelmente finaliza/avança o processamento (inferência).
- Chamadas indiretas por vtable:
  - `contexto[100]->slot0(contexto)`
  - `contexto[100]->slot1(contexto)` (offset `+4`)
  - `contexto[6]->slot2(contexto)` (offset `+8`)
  - `(*contexto)->slot0(contexto)`

## Pseudocódigo limpo
```c
int FUN_100bec21(int *contexto)
{
    int estado = contexto[5];

    if (estado == 200) {                 /* 0xC8 */
        ((void (*)(int *))contexto[100])[1](contexto); /* slot +4 */
        ((void (*)(int *))contexto[6])[2](contexto);   /* slot +8 */
        contexto[5] = 201;               /* 0xC9 */
    }
    else if (estado != 201) {            /* 0xC9 */
        if (estado == 202) {             /* 0xCA */
            return 1;
        }

        if (estado > 202 && (estado < 209 || estado == 210)) { /* 0xCA < estado < 0xD1 ou == 0xD2 */
            return ((int (*)(int *))contexto[100])[0](contexto); /* slot 0 */
        }

        /* estado inválido para esta etapa */
        *(int *)(*contexto + 0x14) = 20;   /* 0x14 */
        *(int *)(*contexto + 0x18) = contexto[5];
        ((void (*)(int *))*contexto)(contexto); /* slot 0 */
        return 0;
    }

    estado = ((int (*)(int *))contexto[100])[0](contexto); /* slot 0 */

    if (estado == 1) {
        FUN_100becbd(contexto);
        contexto[5] = 202;               /* 0xCA */
    }

    return estado;
}
```