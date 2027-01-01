# Relatório de tradução — `FUN_100bea4b`

## Nome provável (inferência)
`FUN_100bea4b` parece ser uma rotina de **processamento/atualização por etapas** de um objeto de mídia/stream (inferência), operando sobre um contador módulo 8 e um estado interno.

## Assinatura observada
```c
uint FUN_100bea4b(int *param_1)
```
- `param_1`: ponteiro para objeto/estrutura principal (inferência).
- Retorno: `uint`, aparentemente booleano de sucesso (`1`) ou falha (`0`).

## Passo a passo
1. Se `param_1[0x5f]` for `0`, chama `FUN_100bd56f(param_1)`.
2. Se o byte baixo do retorno for `0`, retorna `0` (falha).
3. Obtém a estrutura apontada por `param_1[0x65]`.
4. Se `param_1[0x5f] == *(param_1[0x65] + 0x10) + 0xd0`:
   - define `(*param_1)->campo_0x14 = 0x62`;
   - define `(*param_1)->campo_0x18 = *(param_1[0x65] + 0x10)`;
   - chama a função indireta em `(*param_1) + 4` com argumentos `(param_1, 3)`;
   - zera `param_1[0x5f]`.
5. Caso contrário:
   - chama a função indireta em `param_1[6] + 0x14` com argumentos `(param_1, *(param_1[0x65] + 0x10))`;
   - se o byte baixo do retorno for `0`, retorna `0`.
6. Incrementa `*(param_1[0x65] + 0x10)` com `+1 & 7`.
7. Retorna `1`.

## Globais/estruturas e offsets
| Expressão | Offset em bytes | Descrição inferida |
|---|---:|---|
| `param_1` | `0x00` | objeto principal |
| `*param_1` | `0x00` | ponteiro para estrutura auxiliar/vtable-like |
| `(*param_1) + 0x04` | função indireta | chamada com `(param_1, 3)` no ramo especial |
| `(*param_1) + 0x14` | `0x14` | campo inteiro definido como `0x62` |
| `(*param_1) + 0x18` | `0x18` | campo inteiro copiado do contador |
| `param_1[6]` | `0x18` | ponteiro para outra estrutura com função em `+0x14` |
| `param_1[0x5f]` | `0x17C` | estado/contador interno |
| `param_1[0x65]` | `0x194` | ponteiro para estrutura de controle |
| `*(param_1[0x65] + 0x10)` | `+0x10` | contador cíclico de 0 a 7 |
| constante `0xd0` | — | limiar comparado ao estado |
| constante `0x62` | — | valor atribuído ao campo `+0x14` |
| máscara `0xffffff00` | — | limpa o byte baixo no retorno de falha |

## Chamadas importantes
- `FUN_100bd56f(param_1)`: inicialização/preparação quando o estado é `0` (inferência).
- `(**(code **)(*param_1 + 4))(param_1, 3)`: chamada indireta no ramo de finalização/limiar.
- `(**(code **)(param_1[6] + 0x14))(param_1, *(param_1[0x65] + 0x10))`: chamada indireta de processamento normal.

## Pseudocódigo limpo
```c
uint FUN_100bea4b(Objeto *obj)
{
    if (obj->estado_17c == 0) {
        uint r = FUN_100bd56f(obj);
        if ((r & 0xFF) == 0) {
            return 0;
        }
    }

    Controle *ctrl = obj->ctrl_194;

    if (obj->estado_17c == ctrl->contador_10 + 0xD0) {
        obj->aux->campo_14 = 0x62;
        obj->aux->campo_18 = ctrl->contador_10;
        obj->aux->fn_04(obj, 3);
        obj->estado_17c = 0;
    } else {
        uint r = obj->obj6->fn_14(obj, ctrl->contador_10);
        if ((r & 0xFF) == 0) {
            return 0;
        }
    }

    ctrl->contador_10 = (ctrl->contador_10 + 1) & 7;
    return 1;
}
```