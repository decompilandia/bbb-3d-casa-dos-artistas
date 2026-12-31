# Relatório de função decompilada

## Nome provável
`EscreverValorTipado` / serializador de inteiro com marcador de tipo (inferência).

## Assinatura observada
```c
void __thiscall FUN_1002f3ca(int *this, int param_2, int param_3)
```

- `this` (`param_1`): objeto/buffer com ponteiro base e posição atual.
- `param_2`: provável índice/canal/tipo auxiliar (inferência).
- `param_3`: valor a serializar; `-1` funciona como sentinela “não escrever” (inferência).

## Estrutura/offsets inferidos
| Offset | Tipo | Uso |
|---|---:|---|
| `this + 0x00` | `int` / ponteiro | Base do buffer de destino (`*param_1`). Se `0`, apenas calcula avanço de posição. |
| `this + 0x04` | `int` | Posição atual no buffer (`param_1[1]`). |

Escritas ocorrem em `base + posição`.

## Comportamento passo a passo
1. Se `param_3 == -1`, não faz nada.
2. Se `param_3` estiver fora do intervalo de byte com sinal `[-128, 127]`:
   - Obtém `base = *this`.
   - Se `param_2 == 0`:
     - Se `base != 0`, escreve byte `0x25` na posição atual.
   - Senão:
     - Se `base != 0`, escreve byte `0x81`.
     - Avança 1 byte.
     - Se `base != 0`, escreve byte `(char)param_2 - 0x20`.
   - Avança 1 byte.
   - Se `base != 0`, escreve `param_3` como inteiro de 4 bytes.
   - Avança 4 bytes.
3. Se `param_3` estiver dentro de `[-128, 127]`:
   - Se `base != 0`, escreve byte `0x83`.
   - Avança 1 byte.
   - Se `base != 0`, escreve byte `(char)param_2 - 0x20`.
   - Avança 1 byte.
   - Se `base != 0`, escreve byte `(char)param_3`.
   - Avança 1 byte.

## Chamadas importantes
- Nenhuma chamada de função externa observada.
- Operações são apenas leitura/escrita direta em memória e avanço de posição.

## Marcadores observados
- `0x25`: usado para valor grande quando `param_2 == 0`.
- `0x81`: usado para valor grande quando `param_2 != 0`, seguido de `param_2 - 0x20`.
- `0x83`: usado para valor pequeno, seguido de `param_2 - 0x20` e do byte do valor.

## Pseudocódigo limpo
```c
void EscreverValorTipado(BufferSerializador *self, int aux, int valor)
{
    if (valor == -1)
        return;

    unsigned char *base = self->dados;
    int pos = self->posicao;

    if (valor < -128 || valor > 127) {
        if (aux == 0) {
            if (base != NULL)
                base[pos] = 0x25;
        } else {
            if (base != NULL)
                base[pos] = 0x81;
            pos += 1;
            if (base != NULL)
                base[pos] = (char)aux - 0x20;
        }
        pos += 1;
        if (base != NULL)
            *(int *)(base + pos) = valor;
        pos += 4;
    } else {
        if (base != NULL)
            base[pos] = 0x83;
        pos += 1;
        if (base != NULL)
            base[pos] = (char)aux - 0x20;
        pos += 1;
        if (base != NULL)
            base[pos] = (char)valor;
        pos += 1;
    }

    self->posicao = pos;
}
```