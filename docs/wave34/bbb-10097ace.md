# Relatório de `FUN_10097ace`

## Nome provável
Decodificador de fluxo compactado em registros de 5 bytes por índice, com cache de campos e flags por índice (inferência). Não há símbolo original disponível.

## Assinatura
```c
void FUN_10097ace(int param_1)
```
`param_1` é tratado como ponteiro para uma estrutura de estado/destino (passado como `int`).

## Parâmetros
- `param_1`: ponteiro para estrutura que contém contador, cursor de entrada, caches e buffer de destino.

## Comportamento passo a passo
1. Lê o cursor de entrada em `param_1 + 0x1d0`.
2. Se o cursor for não nulo:
   1. Lê a quantidade de registros em `param_1 + 0x140`.
   2. Zera o buffer de destino em `param_1 + 0x354` com `quantidade * 5` bytes via `_memset`.
   3. Entra em loop:
      - Lê um byte de comando do cursor e avança.
      - Se o comando for `0`, encerra o loop.
      - Calcula o índice: `idx = (comando - 1) & 0x3f`.
      - Obtém o registro de destino: `dest = param_1 + 0x354 + idx * 5`.
      - Se o bit 7 do comando estiver limpo, usa flags em cache em `param_1 + 0x314 + idx`.
      - Se o bit 7 estiver setado, lê um novo byte de flags do cursor, armazena em cache e usa esse valor.
      - Conforme os bits das flags:
        - bit 0: lê byte do cursor, incrementa se for menor que `0xfe`, grava em `dest[0]` e cache `param_1 + 0x1d4 + idx`.
        - bit 1: lê byte do cursor, grava em `dest[1]` e cache `param_1 + 0x214 + idx`.
        - bit 2: lê byte do cursor, soma 1, grava em `dest[2]` e cache `param_1 + 0x254 + idx`.
        - bit 3: lê dois bytes do cursor, grava em `dest[3]`, `dest[4]` e caches `param_1 + 0x294 + idx`, `param_1 + 0x2d4 + idx`.
        - bit 4: copia cache `param_1 + 0x1d4 + idx` para `dest[0]`.
        - bit 5: copia cache `param_1 + 0x214 + idx` para `dest[1]`.
        - bit 6: copia cache `param_1 + 0x254 + idx` para `dest[2]`.
        - bit 7: copia caches `param_1 + 0x294 + idx` e `param_1 + 0x2d4 + idx` para `dest[3]` e `dest[4]`.
3. Retorna.

## Globais/estruturas (offsets)
Não foram identificadas variáveis globais nomeadas; os acessos são campos da estrutura apontada por `param_1`.

| Offset | Tipo inferido | Uso |
|---|---:|---|
| `+0x140` | `int` | Quantidade de registros de destino |
| `+0x1d0` | `byte *` | Cursor/fluxo de entrada |
| `+0x1d4 + idx` | `byte` | Cache do campo 0 por índice |
| `+0x214 + idx` | `byte` | Cache do campo 1 por índice |
| `+0x254 + idx` | `byte` | Cache do campo 2 por índice |
| `+0x294 + idx` | `byte` | Cache do campo 3 por índice |
| `+0x2d4 + idx` | `byte` | Cache do campo 4 por índice |
| `+0x314 + idx` | `byte` | Flags em cache por índice |
| `+0x354 + idx*5` | `byte[5]` | Registro de destino por índice |

Observação: `idx` é limitado a `0..63` por `(comando - 1) & 0x3f` (inferência).

## Chamadas importantes
- `_memset`: zera o buffer de destino antes do processamento.
- Leitura/avanço manual do cursor de bytes de entrada.

## Pseudocódigo limpo
```c
void FUN_10097ace(int param_1)
{
    unsigned char **pp_cursor = (unsigned char **)(param_1 + 0x1d0);

    if (*pp_cursor != NULL) {
        int count = *(int *)(param_1 + 0x140);
        unsigned char *cursor = *pp_cursor;

        memset((void *)(param_1 + 0x354), 0, count * 5);

        for (;;) {
            unsigned char cmd = *cursor++;
            if (cmd == 0) {
                break;
            }

            unsigned int idx = (cmd - 1) & 0x3f;
            unsigned char *rec = (unsigned char *)(param_1 + 0x354 + idx * 5);
            unsigned char flags;

            if ((cmd & 0x80) == 0) {
                flags = *(unsigned char *)(param_1 + 0x314 + idx);
            } else {
                flags = *cursor++;
                *(unsigned char *)(param_1 + 0x314 + idx) = flags;
            }

            if (flags & 0x01) {
                unsigned char v = *cursor++;
                if (v < 0xfe) {
                    v++;
                }
                rec[0] = v;
                *(unsigned char *)(param_1 + 0x1d4 + idx) = v;
            }

            if (flags & 0x02) {
                rec[1] = *cursor++;
                *(unsigned char *)(param_1 + 0x214 + idx) = rec[1];
            }

            if (flags & 0x04) {
                /* O decompilado trata a leitura como char com sinal antes de somar 1. */
                signed char sc = (signed char)(*cursor++);
                rec[2] = (unsigned char)(sc + 1);
                *(unsigned char *)(param_1 + 0x254 + idx) = rec[2];
            }

            if (flags & 0x08) {
                rec[3] = *cursor++;
                rec[4] = *cursor++;
                *(unsigned char *)(param_1 + 0x294 + idx) = rec[3];
                *(unsigned char *)(param_1 + 0x2d4 + idx) = rec[4];
            }

            if (flags & 0x10) {
                rec[0] = *(unsigned char *)(param_1 + 0x1d4 + idx);
            }

            if (flags & 0x20) {
                rec[1] = *(unsigned char *)(param_1 + 0x214 + idx);
            }

            if (flags & 0x40) {
                rec[2] = *(unsigned char *)(param_1 + 0x254 + idx);
            }

            if (flags & 0x80) {
                rec[3] = *(unsigned char *)(param_1 + 0x294 + idx);
                rec[4] = *(unsigned char *)(param_1 + 0x2d4 + idx);
            }
        }

        *pp_cursor = cursor;
    }
}
```