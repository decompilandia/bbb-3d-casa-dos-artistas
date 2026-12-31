# Relatório de tradução — `FUN_100dfd97`

## Nome provável (inferência)
`AtualizarOscilador` / `AplicarOnda` — atualiza um valor inteiro do objeto alvo com base em uma forma de onda, fase, passo e amplitude.

## Assinatura provável
```c
void AtualizarOscilador(void *contexto, void *oscilador);
```
- `param_1`: contexto/objeto que contém flags em `+0x5c8` (inferência).
- `param_2`: estrutura do oscilador/efeito.

## Passo a passo
1. Lê a fase atual em `param_2 + 0x52` como byte/char.
2. Lê o modo de onda em `param_2 + 0x73`.
3. Lê o ponteiro do objeto alvo em `param_2 + 0x10`.
4. Calcula `uVar5` conforme o modo:
   - `0`: consulta tabela `DAT_10123910[fase & 0x1f]`.
   - `1`: rampa linear: `(fase & 0x1f) * 8`; se a fase original for negativa, usa `(fase & 0x1f) * -8 - 1` convertido para byte.
   - `2`: valor constante `0xff`.
   - `3`: valor aleatório `rand() & 0xff`.
   - outro: `0`.
5. Calcula `delta = (amplitude * uVar5) >> 7`, onde amplitude está em `param_2 + 0x54`.
6. Se `param_1 + 0x5c8` tiver bit `0x10` ativo, dobra `delta`.
7. Se a fase atual for negativa, subtrai `delta` de `alvo + 0x34`; caso contrário, soma.
8. Avança a fase: `param_2 + 0x52 += param_2 + 0x53`.
9. Se a fase ficar maior que `0x1f`, subtrai `0x40`, mantendo faixa cíclica.
10. Marca o objeto alvo como alterado: `alvo + 0x20 |= 1`.

## Globais / estruturas e offsets
### `param_1`
- `+0x5c8`: byte de flags; bit `0x10` dobra o delta (inferência).

### `param_2` (oscilador)
- `+0x10`: ponteiro para objeto alvo.
- `+0x52`: char fase atual/índice de onda.
- `+0x53`: char passo de avanço da fase.
- `+0x54`: byte amplitude.
- `+0x73`: char modo de onda.

### Objeto alvo (`iVar3`)
- `+0x20`: byte de flags; bit `0x01` é ativado.
- `+0x34`: int valor modificado (inferência: coordenada/rotação/propriedade afetada).

### Global
- `DAT_10123910`: tabela de bytes usada no modo `0`, indexada por `fase & 0x1f`.

## Chamadas importantes
- `_rand()`: usado no modo de onda `3`.

## Pseudocódigo limpo
```c
void AtualizarOscilador(void *contexto, Oscilador *osc)
{
    signed char fase = osc->fase;          // +0x52
    char modo = osc->modo;                 // +0x73
    Objeto *alvo = osc->alvo;              // +0x10
    unsigned char amplitude = osc->amplitude; // +0x54

    unsigned int valorOnda;

    switch (modo) {
        case 0:
            valorOnda = tabelaOnda[fase & 0x1f]; // DAT_10123910
            break;
        case 1: {
            unsigned char i = fase & 0x1f;
            unsigned char v;
            if (fase >= 0)
                v = (unsigned char)(i * 8);
            else
                v = (unsigned char)(i * -8 - 1);
            valorOnda = v;
            break;
        }
        case 2:
            valorOnda = 0xff;
            break;
        case 3:
            valorOnda = rand() & 0xff;
            break;
        default:
            valorOnda = 0;
            break;
    }

    int delta = (int)(amplitude * valorOnda) >> 7;

    if (((unsigned char *)contexto)[0x5c8] & 0x10)
        delta <<= 1;

    if (fase < 0)
        alvo->campo34 -= delta;   // +0x34
    else
        alvo->campo34 += delta;   // +0x34

    osc->fase += osc->passo;      // +0x53

    if (osc->fase > 0x1f)
        osc->fase -= 0x40;

    alvo->flags |= 1;             // +0x20
}
```