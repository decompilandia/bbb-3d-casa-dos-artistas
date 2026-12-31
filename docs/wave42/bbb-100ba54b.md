# Relatório de `FUN_100ba54b`

## Nome provável
`bbSwapOrRotatePixelBlocks` / conversor de ordenação de bytes de pixels (inferência).

## Parâmetros
- `param_1`: ponteiro para estrutura/descritor de dados (inferência), com:
  - offset `0`: quantidade de blocos a processar (`int`);
  - offset `4`: ponteiro base dos dados (`int`/ponteiro);
  - offset `8`: campo de formato/flags, lido como byte baixo;
  - offset `9`: byte adicional de formato/flags (segundo byte do campo em offset `8`).
- `param_2`: deslocamento em bytes aplicado ao ponteiro base antes do processamento.

## Passo a passo
1. Lê `iVar6 = *param_1`, ou seja, a quantidade de blocos.
2. Calcula o ponteiro inicial como `param_1[1] + param_2`.
3. Se o byte em offset `8` for `6`:
   - Se o byte em offset `9` for `8`: processa blocos de 4 bytes, rotacionando cada bloco 1 byte para a direita.
   - Caso contrário: processa blocos de 8 bytes, rotacionando cada bloco 2 bytes para a direita.
4. Se o byte em offset `8` for `4`:
   - Se o byte em offset `9` for `8`: processa blocos de 2 bytes, trocando os dois bytes.
   - Caso contrário: processa blocos de 4 bytes, rotacionando cada bloco 2 bytes para a direita.
5. O processamento ocorre bloco a bloco, do fim para o início do intervalo (inferência), mas os blocos são independentes.
6. Não há chamadas a outras funções no trecho analisado.

## Globais / estruturas
- Nenhuma variável global aparente no trecho.
- Estrutura inferida em `param_1`:
  - `+0x00`: `count` (`int`)
  - `+0x04`: `data` (`void*`/`int`)
  - `+0x08`: `format_or_flags` (`int`, lido como byte baixo)
  - `+0x09`: byte secundário de `format_or_flags`

## Chamadas importantes
- Nenhuma chamada de função identificada.

## Pseudocódigo limpo

```c
typedef struct {
    int count;          // +0x00
    unsigned char *data;// +0x04
    int format;         // +0x08; byte baixo e byte em +0x09 são usados
} PixelDesc;

void FUN_100ba54b(PixelDesc *desc, int offset)
{
    int n = desc->count;
    unsigned char *p = desc->data + offset;
    unsigned char *q = p;

    if ((unsigned char)desc->format == 6) {
        if (((unsigned char *)desc)[9] == 8) {
            // blocos de 4 bytes: rotação à direita de 1 byte
            while (n--) {
                unsigned char a = p[-4], b = p[-3], c = p[-2], d = p[-1];
                p -= 4;
                q -= 4;
                q[0] = d; q[1] = a; q[2] = b; q[3] = c;
            }
        } else {
            // blocos de 8 bytes: rotação à direita de 2 bytes
            while (n--) {
                unsigned char a=p[-8], b=p[-7], c=p[-6], d=p[-5];
                unsigned char e=p[-4], f=p[-3], g=p[-2], h=p[-1];
                p -= 8;
                q -= 8;
                q[0]=g; q[1]=h; q[2]=a; q[3]=b;
                q[4]=c; q[5]=d; q[6]=e; q[7]=f;
            }
        }
    } else if ((unsigned char)desc->format == 4) {
        if (((unsigned char *)desc)[9] == 8) {
            // blocos de 2 bytes: troca
            while (n--) {
                unsigned char a = p[-2], b = p[-1];
                p -= 2;
                q -= 2;
                q[0] = b; q[1] = a;
            }
        } else {
            // blocos de 4 bytes: rotação à direita de 2 bytes
            while (n--) {
                unsigned char a = p[-4], b = p[-3], c = p[-2], d = p[-1];
                p -= 4;
                q -= 4;
                q[0] = c; q[1] = d; q[2] = a; q[3] = b;
            }
        }
    }
}
```