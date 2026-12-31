# Relatório de tradução — `FUN_100f4aba`

## Nome provável (inferência)
`construir_codigos_huffman_canonicos` / provável rotina de preparação de tabela de decodificação Ogg Vorbis (FMOD 3.72). O nome original não aparece no decompilado.

## Assinatura
```c
uint *FUN_100f4aba(int param_1, int param_2, int param_3)
```

## Parâmetros (inferência)
- `param_1`: ponteiro para array de bytes com os comprimentos de código de cada símbolo (`signed char`).
- `param_2`: quantidade de entradas/símbolos descritos em `param_1`.
- `param_3`: quantidade de códigos efetivamente alocados/retornados. Se for `0`, usa `param_2` e reserva espaço também para entradas de comprimento zero.

## Variáveis locais / estruturas
- `local_94[33]`: array local de 33 `uint32`, zerado com `memset(..., 0, 0x84)`. Usado como tabela auxiliar de códigos canônicos por comprimento.
- `local_c`: índice de iteração sobre `param_1`.
- `local_8`: ponteiro de escrita/leitura na tabela de saída `puVar4`.
- `puVar4`: tabela alocada de `uint32`, retornada ao chamador.
- String literal em `0x10129eb4`: caminho de fonte `"F:\dev\fmodsrc372win\ogg_vorbis\..."`, passado às rotinas de alocação/erro.

## Passo a passo
1. Define `iVar7 = param_3`; se `param_3 == 0`, usa `param_2`.
2. Aloca `iVar7 * 4` bytes via `FUN_100d244c`, com informação de depuração do arquivo-fonte.
3. Zera `local_94[0..32]`.
4. Primeira passagem: para cada byte de comprimento em `param_1`:
   - Se o comprimento for `< 1`:
     - Se `param_3 == 0`, avança o ponteiro de saída, reservando slot.
   - Caso contrário:
     - Lê o código candidato `uVar6 = local_94[comprimento]`.
     - Verifica overflow: se `comprimento < 0x20` e `(uVar6 >> comprimento) != 0`, chama rotina de erro e retorna `NULL`.
     - Grava o código candidato em `*local_8`.
     - Atualiza/propaga a tabela auxiliar de códigos canônicos.
     - Avança para o próximo slot de saída.
     - Propaga ajustes para comprimentos maiores, enquanto a condição de continuidade for válida.
5. Segunda passagem: para cada entrada:
   - Lê o comprimento original.
   - Reconstrói o valor invertendo a ordem dos bits do código armazenado.
   - Se `param_3 == 0` ou o comprimento for diferente de zero, grava o código bit-revertido e avança o ponteiro de saída.
6. Retorna a tabela alocada.

## Chamadas importantes
- `FUN_100d244c`: alocação de memória com metadados de depuração (inferência: alocador do projeto).
- `FUN_100d2588`: chamada de erro/asserção quando um código canônico excede o espaço esperado para seu comprimento (inferência).
- `_memset`: zera a tabela auxiliar local.

## Pseudocódigo limpo
```c
uint *construir_codigos_huffman_canonicos(int comprimentos, int total, int usados)
{
    int n = usados ? usados : total;
    uint *tabela = alocar(n * sizeof(uint), "ogg_vorbis", 0x4c);

    uint proximo_codigo[33] = { 0 };
    int i;
    uint *saida = tabela;

    /* Primeira passagem: códigos canônicos */
    for (i = 0; i < total; i++) {
        int len = (signed char)comprimentos[i];

        if (len < 1) {
            if (usados == 0)
                saida++;
        } else {
            uint codigo = proximo_codigo[len];

            if (len < 0x20 && (codigo >> len) != 0) {
                erro_alocacao_ou_assert(tabela, "ogg_vorbis", 0x5c);
                return NULL;
            }

            *saida = codigo;

            /* Atualização/propagação da tabela auxiliar */
            int k = len;
            uint *p = &proximo_codigo[len];
            do {
                if (*p & 1) {
                    if (k == 1)
                        proximo_codigo[1]++;
                    else
                        proximo_codigo[k] = proximo_codigo[k - 1] << 1;
                    break;
                }
                (*p)++;
                k--;
                p--;
            } while (k > 0);

            len++;
            saida++;

            if (len < 0x21) {
                uint *p2 = &proximo_codigo[len];
                uint anterior = codigo;
                do {
                    uint valor = *p2;
                    if ((valor >> 1) != anterior)
                        break;
                    *p2 = p2[-1] << 1;
                    len++;
                    p2++;
                    anterior = valor;
                } while (len < 0x21);
            }
        }
    }

    /* Segunda passagem: reversão de bits */
    saida = tabela;
    for (i = 0; i < total; i++) {
        signed char len = comprimentos[i];
        uint codigo = 0;
        int b;

        if (len > 0) {
            for (b = 0; b < len; b++) {
                codigo = codigo * 2 | ((*saida >> (b & 0x1f)) & 1);
            }
        }

        if (usados == 0 || len != 0) {
            *saida = codigo;
            saida++;
        }
    }

    return tabela;
}
```