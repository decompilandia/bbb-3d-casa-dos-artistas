# Relatório de função decompilada

## Nome provável
`FUN_100a35ec` — provável rotina interna de animação/estado de animação (inferência). Pode estar relacionada a comandos como `SetAnimTime`/`Animate` do runtime Blitz3D, mas o nome exato não pode ser confirmado pelos dados fornecidos.

## Assinatura decompilada
```c
float10 FUN_100a35ec(
    undefined4 param_1,
    undefined4 param_2,
    undefined4 param_3,
    undefined4 param_4,
    undefined4 param_5,
    undefined4 param_6,
    undefined4 param_7,
    undefined4 param_8,
    undefined4 param_9
);
```

## Parâmetros (inferência)
- `param_1`: provável entidade/objeto alvo da operação.
- `param_2`: provável identificador/índice/sequência de animação, resolvido por `FUN_100a369c`.
- `param_3` a `param_6`: campos auxiliares de configuração/estado, copiados para a estrutura local.
- `param_7` e `param_8`: provavelmente as duas metades de um valor `double` (por exemplo tempo, velocidade ou transição), conforme o retorno `CONCAT44(param_8, param_7)`.
- `param_9`: provável contexto, flags ou parâmetro adicional passado para `FUN_100a3861`.

## Passo a passo
1. Chama `FUN_100a369c(param_2)` e armazena o resultado em `local_20`.
2. Se `local_20 != 0`:
   - Copia `param_3`, `param_4`, `param_5` e `param_6` para campos locais.
   - Define `local_24 = param_1`.
   - Define `local_c = param_7` e `uStack_8 = param_8`.
   - Chama `FUN_100a3861(param_9, 0xffff)`.
   - Chama `FUN_100a8958(&local_24)` e armazena o retorno em `iVar1`.
   - Se `iVar1 == 0`, chama `FUN_100a3674(param_1)`.
   - Retorna o valor `double` formado por `uStack_8:local_c`, equivalente a `param_8:param_7`.
3. Se `local_20 == 0`:
   - Chama `FUN_100a3861(param_9, 0xffff)`.
   - Chama `FUN_100a3674(param_1)`.
   - Retorna o valor `double` formado por `param_8:param_7`.

## Estrutura local passada para `FUN_100a8958`
Endereço base: `&local_24`. Campos observados (offsets relativos ao ponteiro):

| Offset | Valor armazenado |
|---:|---|
| `+0x00` | `param_1` (`local_24`) |
| `+0x04` | resultado de `FUN_100a369c(param_2)` (`local_20`) |
| `+0x08` | `param_3` (`local_1c`) |
| `+0x0C` | `param_4` (`local_18`) |
| `+0x10` | `param_5` (`local_14`) |
| `+0x14` | `param_6` (`local_10`) |
| `+0x18` | `param_7` (`local_c`) |
| `+0x1C` | `param_8` (`uStack_8`) |

## Chamadas importantes
- `FUN_100a369c(param_2)`: resolve/valida a sequência ou recurso de animação associado a `param_2`.
- `FUN_100a3861(param_9, 0xffff)`: operação auxiliar com valor constante `0xffff`; função exata não identificável pelos dados fornecidos.
- `FUN_100a8958(&local_24)`: processa a estrutura local de animação/estado; retorno zero indica falha ou necessidade de limpeza.
- `FUN_100a3674(param_1)`: limpeza, liberação ou reset associado a `param_1`, chamado em caso de falha ou sequência inválida.

## Pseudocódigo limpo
```c
float10 FUN_100a35ec(
    p1, p2, p3, p4, p5, p6, p7, p8, p9
) {
    int seq = FUN_100a369c(p2);

    if (seq != 0) {
        struct {
            void* entity;      // +0x00 = p1
            int   seq;         // +0x04 = seq
            u32   field_08;    // +0x08 = p3
            u32   field_0C;    // +0x0C = p4
            u32   field_10;    // +0x10 = p5
            u32   field_14;    // +0x14 = p6
            u32   value_lo;    // +0x18 = p7
            u32   value_hi;    // +0x1C = p8
        } ctx;

        ctx.entity   = p1;
        ctx.seq      = seq;
        ctx.field_08 = p3;
        ctx.field_0C = p4;
        ctx.field_10 = p5;
        ctx.field_14 = p6;
        ctx.value_lo = p7;
        ctx.value_hi = p8;

        FUN_100a3861(p9, 0xffff);

        int ok = FUN_100a8958(&ctx);
        if (ok == 0) {
            FUN_100a3674(p1);
        }

        return (double)CONCAT(p8, p7);
    }

    FUN_100a3861(p9, 0xffff);
    FUN_100a3674(p1);
    return (double)CONCAT(p8, p7);
}
```