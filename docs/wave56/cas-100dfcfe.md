# Relatório de tradução — `FUN_100dfcfe`

## Nome provável
`AtualizarOscilador` / `AplicarDeslocamentoOscilatorio` (inferência).

## Assinatura provável
```c
void AtualizarOscilador(void *contexto, void *oscilador);
```

## Parâmetros
- `param_1` (`contexto`): ponteiro para objeto/contexto que possui flags em `+0x5c8`.
- `param_2` (`oscilador`): ponteiro para estrutura de oscilação/efeito.

## Passo a passo
1. Lê a fase atual em `oscilador + 0x52`.
2. Lê o tipo de forma de onda em `oscilador + 0x73`.
3. Lê o ponteiro do alvo em `oscilador + 0x10`.
4. Calcula o valor base conforme o tipo:
   - `0`: usa a tabela global `DAT_10123910[fase & 0x1f]` (inferência: LUT de forma de onda).
   - `1`: rampa linear baseada em `fase & 0x1f`, com ajuste quando a fase é negativa.
   - `2`: valor constante `255`.
   - `3`: valor aleatório `rand() & 0xff`.
   - outro: `0`.
5. Escala o valor base pela amplitude em `oscilador + 0x54`: `(amplitude * base) >> 6`, forçando resultado par.
6. Se `contexto + 0x5c8` tiver o bit `0x10` ativo, dobra o delta.
7. Avança a fase: `oscilador + 0x52 += oscilador + 0x53`.
8. Se a fase ultrapassar `0x1f`, subtrai `0x40`.
9. Se a fase resultante for negativa, soma o delta em `alvo + 0x34`; caso contrário, subtrai.
10. Marca `alvo + 0x20 |= 1`.

## Globais e estruturas

### Global
- `DAT_10123910`: tabela global de 32 bytes, usada como LUT de forma de onda (inferência).
- `_rand`: função da CRT para geração de número aleatório.

### Estrutura de `oscilador` (`param_2`)
- `+0x10`: ponteiro para o alvo afetado.
- `+0x52`: fase atual, `signed char`/`byte`.
- `+0x53`: passo de avanço da fase, `signed char`/`byte`.
- `+0x54`: amplitude, `byte`.
- `+0x73`: tipo de forma de onda, `signed char`.

### Estrutura de `contexto` (`param_1`)
- `+0x5c8`: byte de flags; bit `0x10` dobra o delta (inferência).

### Estrutura de `alvo` (`iVar3`)
- `+0x20`: byte de flags/status; recebe `|= 1`.
- `+0x34`: inteiro atualizado com o delta calculado.

## Chamadas importantes
- `_rand`

## Pseudocódigo limpo
```c
void AtualizarOscilador(void *contexto, Oscilador *osc)
{
    signed char fase = osc->fase;          // +0x52
    signed char tipoOnda = osc->tipoOnda;  // +0x73
    Alvo *alvo = osc->alvo;               // +0x10

    unsigned int base;

    switch (tipoOnda) {
        case 0:
            base = tabelaOnda[fase & 0x1f]; // DAT_10123910
            break;
        case 1: {
            unsigned char indice = fase & 0x1f;
            int rampa = indice * 8;
            if (fase < 0) {
                rampa = indice * -8 - 1;
            }
            base = (unsigned char)rampa;
            break;
        }
        case 2:
            base = 255;
            break;
        case 3:
            base = rand() & 0xff;
            break;
        default:
            base = 0;
            break;
    }

    unsigned int delta = ((osc->amplitude * base) >> 6) & ~1u;

    if (((unsigned char *)contexto)[0x5c8] & 0x10) {
        delta <<= 1;
    }

    osc->fase += osc->passo; // +0x53

    if (osc->fase > 0x1f) {
        osc->fase -= 0x40;
    }

    if (osc->fase < 0) {
        alvo->valor34 += delta; // +0x34
    } else {
        alvo->valor34 -= delta; // +0x34
    }

    alvo->flags20 |= 1; // +0x20
}
```