# Relatório de tradução — `FUN_100bf40f`

## Nome provável (inferência)
`DecodificarSimbodoHuffman` / equivalente a `jpeg_huff_decode`: decodifica um símbodo Huffman a partir de um fluxo de bits, usando uma tabela derivada.

## Parâmetros
| Parâmetro | Uso inferido |
|---|---|
| `param_1` | Ponteiro para estado do leitor de bits; contém acumulador, bits disponíveis e ponteiro para `cinfo`/gerenciador de erro. |
| `param_2` | Valor inicial do acumulador de bits (`get_buffer`), embora o decompilador o tipifique como `int *`; é usado como inteiro. |
| `param_3` | Quantidade inicial de bits disponíveis no acumulador. |
| `param_4` | Ponteiro para tabela Huffman derivada (`d_derived_tbl`). |
| `param_5` | Comprimento inicial do código a tentar (`min_bits`/comprimento mínimo), usado como ponto de partida. |

## Passo a passo
1. `local_8 = param_5`: comprimento atual do código começa no comprimento inicial.
2. `iVar2 = (int)param_2`: acumulador atual de bits.
3. Se `param_3 < param_5`, chama `FUN_100bf30f` para recarregar o buffer de bits; se falhar, retorna `-1`.
4. Após recarga, lê o novo acumulador de `param_1 + 0x8` e a nova contagem de bits de `param_1 + 0xc`.
5. `param_3 -= param_5`: consome o comprimento inicial.
6. `uVar3 = (iVar2 >> param_3) & ((1 << param_5) - 1)`: lê `param_5` bits como código inicial.
7. `param_2 = param_4 + param_5 * 4`: aponta para a entrada de `maxcode` do comprimento inicial.
8. Se `*param_2 < uVar3` (código maior que o máximo daquele comprimento), entra em loop:
   - Se `param_3 < 1`, recarrega 1 bit com `FUN_100bf30f`; se falhar, retorna `-1`.
   - Avança para o próximo comprimento: `param_2++`.
   - Consome mais um bit: `param_3--`.
   - Acrescenta o bit ao código: `uVar3 = (uVar3 << 1) | ((iVar2 >> param_3) & 1)`.
   - Incrementa o comprimento atual: `local_8++`.
   - Repete enquanto `*param_2 < uVar3`.
9. Salva o estado atualizado:
   - `*(int *)(param_1 + 0xc) = param_3`
   - `*(int *)(param_1 + 0x8) = iVar2`
10. Se `local_8 < 0x11` (17), retorna o símbodo:
    - `uVar3 = *(byte *)(*(int *)(param_4 + 0x48 + local_8 * 4) + *(int *)(param_4 + 0x8c) + 0x11 + uVar3)`
11. Caso contrário, erro de Huffman:
    - `*(int *)(*(int *)(param_1 + 0x10) + 0x14?)`? mais precisamente define `msg_code = 0x76` no gerenciador de erro.
    - Chama a função em `gerenciador + 4` com `cinfo` e `-1`.
    - Retorna `0`.

## Globais / estruturas e offsets
### Estado do leitor de bits (`param_1`)
- `param_1 + 0x8`: acumulador de bits (`get_buffer`).
- `param_1 + 0xc`: quantidade de bits disponíveis (`bits_left`).
- `param_1 + 0x10`: ponteiro para `cinfo`/estrutura comum JPEG.

### Tabela Huffman derivada (`param_4`)
- `param_4 + param_5 * 4`: entrada de `maxcode` para o comprimento inicial.
- `param_4 + 0x48 + local_8 * 4`: entrada correspondente a `valptr`/ajuste para o comprimento atual.
- `param_4 + 0x8c`: ponteiro para a tabela pública (`pub`/`JHUFF_TBL`), cujos símbodos começam em `+ 0x11`.

### Gerenciador de erro (`cinfo->err`)
- `*(int *)(param_1 + 0x10)` fornece `cinfo`.
- `*(int *)cinfo` aponta para o gerenciador de erro.
- `gerenciador + 0x14`: `msg_code`, definido como `0x76`.
- `gerenciador + 4`: função chamada (`emit_message`, inferência), com argumentos `cinfo` e `-1`.

## Chamadas importantes
- `FUN_100bf30f(param_1, ..., ..., ...)`: recarga do buffer de bits; retorna `0` em falha (inferência).
- Função de erro em `gerenciador + 4`: emissão de mensagem de erro com código `0x76` (inferência).

## Pseudocódigo limpo
```c
uint DecodificarSimbodoHuffman(
    BitReaderState *state,
    int initialBuffer,   // decompilador tipifica como int *, mas usado como inteiro
    int bitsAvailable,
    DerivedHuffTable *table,
    int initialLength
) {
    int currentLength = initialLength;
    uint bitBuffer = (uint)initialBuffer;
    uint code;

    if (bitsAvailable < initialLength) {
        if (!RefillBitBuffer(state, bitBuffer, bitsAvailable, initialLength))
            return 0xFFFFFFFF;
        bitBuffer = state->get_buffer;
        bitsAvailable = state->bits_left;
    }

    bitsAvailable -= initialLength;
    code = (bitBuffer >> bitsAvailable) & ((1U << initialLength) - 1U);

    int *maxCodePtr = (int *)((char *)table + initialLength * 4);

    if (*maxCodePtr < (int)code) {
        do {
            if (bitsAvailable < 1) {
                if (!RefillBitBuffer(state, bitBuffer, bitsAvailable, 1))
                    return 0xFFFFFFFF;
                bitBuffer = state->get_buffer;
                bitsAvailable = state->bits_left;
            }

            maxCodePtr++;
            bitsAvailable--;
            code = (code << 1) | ((bitBuffer >> bitsAvailable) & 1U);
            currentLength++;
        } while (*maxCodePtr < (int)code);
    }

    state->bits_left = bitsAvailable;
    state->get_buffer = bitBuffer;

    if (currentLength < 0x11) {
        int adjusted = *(int *)((char *)table + 0x48 + currentLength * 4);
        void *publicTable = *(void **)((char *)table + 0x8c);
        return (uint)*((unsigned char *)publicTable + 0x11 + adjusted + code);
    }

    /* Erro: código Huffman inválido/muito longo */
    JpegCommon *cinfo = state->cinfo;
    cinfo->err->msg_code = 0x76;
    cinfo->err->emit_message(cinfo, -1); // inferência da chamada
    return 0;
}
```