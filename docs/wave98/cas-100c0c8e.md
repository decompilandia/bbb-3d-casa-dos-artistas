# Relatório de tradução — `FUN_100c0c8e`

## Nome provável (inferência)
`expand_rows_horiz_2x` / rotina de duplicação horizontal de bytes por linha (escala largura ×2), possivelmente usada em processamento de imagem/buffer.

## Assinatura observada
```c
void FUN_100c0c8e(int param_1, undefined4 param_2, int param_3, undefined4 *param_4)
```

## Parâmetros
| Parâmetro | Tipo observado | Interpretação provável |
|---|---:|---|
| `param_1` | `int` / ponteiro para estrutura | Objeto/estrutura com metadados; campos usados: `+0x5c` e `+0x114` |
| `param_2` | `undefined4` | Não é usado no corpo da função (inferência: reservado/legado/parâmetro não utilizado) |
| `param_3` | `int` | Base de um array de ponteiros para linhas de origem (`unsigned char **`) |
| `param_4` | `undefined4 *` | Ponteiro para a base de um array de ponteiros para linhas de destino; é desreferenciado uma vez antes do loop |

## O que a função faz
1. Lê a base do array de ponteiros de destino a partir de `*param_4`.
2. Zera um contador local (`param_4` reutilizado como contador).
3. Se `*(param_1 + 0x114)` for maior que zero:
   - Ajusta `param_3` subtraindo a base do array de destino, permitindo indexar o array de origem em paralelo.
   - Para cada linha, de `0` até `*(param_1 + 0x114) - 1`:
     - Obtém o ponteiro de destino da linha atual: `*puVar4`.
     - Obtém o ponteiro de origem da linha atual a partir do array paralelo.
     - Calcula o fim da linha de destino como `destino + *(param_1 + 0x5c)`.
     - Percorre a linha de destino de 2 em 2 bytes.
     - Lê um byte da origem, avança a origem em 1 byte.
     - Escreve esse mesmo byte duas vezes na destino.
   - Avança para a próxima entrada dos arrays de ponteiros.
4. Retorna sem valor.

## Estruturas / offsets
| Offset | Tipo provável | Uso |
|---:|---|---|
| `param_1 + 0x5c` | `int` | Quantidade de bytes por linha de destino; limite do loop interno |
| `param_1 + 0x114` | `int` | Quantidade de linhas/iterações do loop externo |
| `param_3` (base) | array de `unsigned char *` | Ponteiros para linhas de origem |
| `*param_4` (base) | array de `unsigned char *` | Ponteiros para linhas de destino |

## Chamadas importantes
- Nenhuma chamada de função é feita.
- Apenas acessos de memória, aritmética de ponteiros e cópia de bytes.

## Pseudocódigo limpo
```c
typedef struct {
    /* ... */
    int row_byte_count;   /* +0x5c */
    /* ... */
    int row_count;        /* +0x114 */
} Obj;

void FUN_100c0c8e(Obj *obj,
                  void *unused_param2,
                  const unsigned char **src_rows,
                  unsigned char ***dst_rows_handle)
{
    unsigned char **dst_rows = *dst_rows_handle;
    int n = obj->row_count; /* +0x114 */

    if (n <= 0) {
        return;
    }

    /* Ajuste usado para indexar src_rows em paralelo a dst_rows */
    ptrdiff_t base_delta = (const char *)src_rows - (const char *)dst_rows;

    for (int i = 0; i < n; i++) {
        unsigned char *dst = dst_rows[i];
        unsigned char *src = *(const unsigned char **)((const char *)dst_rows + base_delta + i * sizeof(void *));
        unsigned char *end = dst + obj->row_byte_count; /* +0x5c */

        for (; dst < end; dst += 2) {
            unsigned char v = *src++;
            dst[0] = v;
            dst[1] = v;
        }
    }
}
```

## Observações
- A função parece duplicar cada byte da origem em dois bytes consecutivos da destino, sugerindo expansão horizontal por fator 2 (inferência).
- `param_2` não participa da lógica observada (inferência: pode ser parâmetro mantido por compatibilidade de assinatura).
- Os nomes de campos e a finalidade exata dependem do contexto do jogo/engine; os offsets acima são os únicos diretamente observáveis.