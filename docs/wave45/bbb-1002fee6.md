# Relatório de função `FUN_1002fee6`

## Nome provável (inferência)
`AjustarDimensoesTextura` / `CalcularTamanhoTexturaComRestricoes` — função que recebe largura/altura por ponteiro e as reescreve conforme restrições obtidas de `param_3`.

## Parâmetros
- `param_1`: `int *` — ponteiro para largura de entrada/saída.
- `param_2`: `int *` — ponteiro para altura de entrada/saída.
- `param_3`: `int *` — ponteiro para objeto/fonte de restrições; possui vtable e método no offset `0x0c`.

## Passo a passo
1. Zera `local_f0` e 58 dwords a partir de `local_ec` (total de 236 bytes a partir de `local_f0`).
2. Chama o método virtual `param_3->vtable[3](param_3, &local_f0)`, armazenando o retorno em `iVar2`.
3. Se o retorno for negativo, define `*param_2 = 0x100` e `*param_1 = 0x100`.
4. Caso contrário:
   - Lê largura original em `iVar1 = *param_1` e altura original em `iVar2 = *param_2`.
   - Se `local_94 & 0x02` estiver ativo, arredonda largura e altura para cima até a próxima potência de 2.
   - Se `local_94 & 0x20` estiver ativo e a altura for menor que a largura, iguala a altura à largura.
   - Se `local_60 != 0`, calcula a razão de aspecto e, se ela exceder `local_60`, ajusta a menor dimensão para respeitar esse limite.
   - Aplica limites mínimos: `local_74` para largura e `local_70` para altura.
   - Aplica limites máximos: `local_6c` para largura e `local_68` para altura.
   - Escreve o resultado em `*param_1` e `*param_2`.

## Globais/estruturas (offsets)
Estrutura preenchida pela chamada virtual, com base em `&local_f0`:

| Offset | Variável local | Tipo observado | Uso inferido |
|---|---|---|---|
| `0x00` | `local_f0` | `undefined4` | Primeiro campo da estrutura / buffer inicial |
| `0x5c` | `local_94` | `byte` | Flags; bits `0x02` e `0x20` controlam potência de 2 e ajuste quadrado |
| `0x7c` | `local_74` | `int` | Limite mínimo de largura (inferência) |
| `0x80` | `local_70` | `int` | Limite mínimo de altura (inferência) |
| `0x84` | `local_6c` | `int` | Limite máximo de largura (inferência) |
| `0x88` | `local_68` | `int` | Limite máximo de altura (inferência) |
| `0x90` | `local_60` | `int` | Razão de aspecto máxima (inferência) |

- `param_3` é tratado como objeto com vtable; método usado está no offset `0x0c` da vtable.

## Chamadas importantes
- Chamada virtual em `*param_3 + 0x0c`: `(**(code **)(*param_3 + 0xc))(param_3, &local_f0)` — obtém dados/restrições para o buffer local.
- Retorno negativo é tratado como falha, resultando em dimensões padrão `0x100`.

## Pseudocódigo limpo

```c
void AjustarDimensoesTextura(int *largura, int *altura, void *fonteRestricoes)
{
    unsigned char flags;
    int minLargura, minAltura, maxLargura, maxAltura, maxAspecto;
    int w, h, wOrig, hOrig;
    int hr;

    /* buffer local zerado */
    /* hr = fonteRestricoes->vtable[3](fonteRestricoes, &buffer); */
    hr = ObterRestricoes(fonteRestricoes, &buffer);

    if (hr < 0) {
        *altura = 0x100;
        *largura = 0x100;
        return;
    }

    wOrig = *largura;
    hOrig = *altura;

    w = wOrig;
    h = hOrig;

    if (flags & 0x02) {
        w = 1;
        h = 1;

        if (wOrig > 1) {
            do { w *= 2; } while (w < wOrig);
        }
        if (hOrig > 1) {
            do { h *= 2; } while (h < hOrig);
        }
    }

    if ((flags & 0x20) && (h < w)) {
        h = w;
    }

    if (maxAspecto != 0) {
        int aspecto = (h < w) ? (w / h) : (h / w);

        if (maxAspecto < aspecto) {
            if (h < w) {
                h = w / maxAspecto;
            } else {
                w = h / maxAspecto;
            }
        }
    }

    if (minLargura != 0 && w < minLargura) {
        w = minLargura;
    }
    if (minAltura != 0 && h < minAltura) {
        h = minAltura;
    }
    if (maxLargura != 0 && maxLargura < w) {
        w = maxLargura;
    }
    if (maxAltura != 0 && maxAltura < h) {
        h = maxAltura;
    }

    *largura = w;
    *altura = h;
}
```