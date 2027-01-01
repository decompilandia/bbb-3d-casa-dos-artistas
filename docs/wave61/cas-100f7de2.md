# Relatório de tradução — `FUN_100f7de2`

## Nome provável
`floor0_unpack` (inferência): rotina de desempacotamento de parâmetros de **floor tipo 0** do Vorbis, a partir de um buffer Ogg.

## Parâmetros
- `param_1`: ponteiro para estrutura de contexto/info do Vorbis (inferência: provavelmente `vorbis_info` ou equivalente). Em `param_1 + 0x1c` obtém-se outra estrutura (`iVar1`), usada para validar índices de codebook.
- `param_2`: ponteiro para buffer de leitura de bits (inferência: `oggpack_buffer`).

## Retorno
- Ponteiro para estrutura alocada de 0x60 bytes com os parâmetros do floor 0.
- `NULL` se os valores lidos forem inválidos.

## Passo a passo
1. Obtém `iVar1 = *(int *)(param_1 + 0x1c)`.
2. Aloca 0x60 bytes (`FUN_100d244c`), com rastreio de arquivo/linha (`F:\dev\fmodsrc372win\ogg_vorbis\...`, linha `0x4e`).
3. Lê e armazena:
   - `piVar2[0]`: 8 bits — provável `order`;
   - `piVar2[1]`: 16 bits — provável `rate`;
   - `piVar2[2]`: 16 bits — provável tamanho do mapa bark;
   - `piVar2[3]`: 6 bits — provável bits de amplitude;
   - `piVar2[4]`: 8 bits — provável offset de amplitude em dB;
   - `piVar2[5]`: 4 bits + 1 — provável número de codebooks usados.
4. Valida se `order`, `rate`, tamanho do mapa bark e número de codebooks são `>= 1`. Se não, libera a estrutura e retorna `NULL`.
5. Para cada um dos `piVar2[5]` codebooks:
   - lê 8 bits;
   - armazena em `piVar2[6 + i]`;
   - valida se o índice está entre `0` e `*(iVar1 + 0x18) - 1`;
   - se inválido, libera a estrutura e retorna `NULL`.
6. Retorna o ponteiro alocado.

## Globais / estruturas (offsets)
- `param_1 + 0x1c`: ponteiro para estrutura auxiliar (`iVar1`), inferência: contexto/codec setup do Vorbis.
- `iVar1 + 0x18`: limite superior para índices de codebook (inferência: quantidade de codebooks disponíveis).
- Estrutura retornada:
  - offset `0x00`: `order` (8 bits)
  - offset `0x04`: `rate` (16 bits)
  - offset `0x08`: tamanho do mapa bark (16 bits)
  - offset `0x0C`: bits de amplitude (6 bits)
  - offset `0x10`: offset de amplitude (8 bits)
  - offset `0x14`: número de codebooks (4 bits + 1)
  - offset `0x18` em diante: lista de índices de codebooks (até 16 entradas, inferência)

## Chamadas importantes
- `FUN_100d244c(0, 0x60, ..., 0x4e)`: alocação de memória com informação de arquivo/linha.
- `FUN_100f53d0(param_2, n)`: leitura de `n` bits do buffer Ogg.
- `FUN_100f7d4f(piVar2)`: liberação da estrutura em caso de erro.

## Pseudocódigo limpo

```c
int *floor0_unpack(void *vi, void *opb)
{
    void *codec = *(void **)((char *)vi + 0x1c);
    int *fi = (int *)alloc(0x60, "F:\\dev\\fmodsrc372win\\ogg_vorbis\\...", 78);

    fi[0] = oggpack_read(opb, 8);   /* order */
    fi[1] = oggpack_read(opb, 16);  /* rate */
    fi[2] = oggpack_read(opb, 16);  /* bark map size */
    fi[3] = oggpack_read(opb, 6);   /* amplitude bits */
    fi[4] = oggpack_read(opb, 8);   /* amplitude offset */
    fi[5] = oggpack_read(opb, 4) + 1; /* number of books */

    if (fi[0] < 1 || fi[1] < 1 || fi[2] < 1 || fi[5] < 1) {
        free(fi);
        return NULL;
    }

    int *books = fi + 6;
    for (int i = 0; i < fi[5]; i++) {
        int book = oggpack_read(opb, 8);
        books[i] = book;

        if (book < 0 || book >= *(int *)((char *)codec + 0x18)) {
            free(fi);
            return NULL;
        }
    }

    return fi;
}
```