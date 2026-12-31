# Relatório de tradução — `FUN_1009fe5e`

## Nome provável
`DecodeVariableWidthDelta` / descompactação de blocos de deltas de largura variável (inferência).

## Assinatura inferida
```c
int DecodeVariableWidthDelta(void *streamState, unsigned char *outBuffer, uint outSize, char outputMode);
```

- `streamState` (`param_1`): estado/ponteiro de leitura do fluxo comprimido. É passado por endereço a `FUN_1009fdd6`, portanto provavelmente é atualizado pela rotina de inicialização de bloco (inferência).
- `outBuffer` (`param_2`): buffer de saída, zerado no início.
- `outSize` (`param_3`): quantidade total de bytes a decodificar.
- `outputMode` (`param_4`): flag de modo de saída. `0` emite o delta acumulado do bloco; valor não zero emite um acumulador secundário (inferência).

## Comportamento passo a passo
1. Valida `streamState` e `outBuffer`; se algum for nulo, retorna `0`.
2. Zera `outSize` bytes do buffer de saída com `memset`.
3. Processa a saída em blocos de até `0x8000` bytes.
4. Para cada bloco:
   - chama `FUN_1009fdd6(&streamState)` para inicializar/preparar o bloco; se falhar, retorna `0`;
   - define o tamanho do bloco como `min(0x8000, restante)`;
   - inicializa o acumulador de delta `cVar1 = 0` e a largura de bits `bVar2 = 9`;
   - decodifica símbolos até produzir o número de bytes do bloco;
   - chama `FUN_1009fe36()` ao final do bloco.
5. Cada símbodo pode ser:
   - um valor normal, convertido em delta com sinal conforme a largura atual;
   - um código de escape que altera a largura de bits atual.
6. O delta é acumulado em `cVar1`.
7. Um acumulador secundário (`base`) recebe `base += cVar1`.
8. O byte gravado é:
   - `cVar1`, se `outputMode == 0`;
   - `base`, se `outputMode != 0`.
9. Ao terminar todos os blocos, retorna `1`.

## Larguras de bits e escapes
- Largura inicial: `9`.
- Se largura `< 7`:
  - escape quando `code == 1 << (largura - 1)`;
  - lê 3 bits e calcula nova largura.
- Se largura é `7` ou `8`:
  - escape em uma faixa calculada por `(0xFF >> (9 - largura)) - 4`;
  - a faixa contém 8 valores.
- Se largura é `9`:
  - escape quando `code & 0x100` é não zero.
- Em escape, a largura é recalculada e nenhum byte é emitido naquela iteração.
- Valores normais com largura `< 8` são estendidos com sinal para byte.

## Globais / estruturas / offsets
- Nenhum offset global explícito aparece neste trecho.
- A operação `(uint)param_2 & 0xffffff` e o uso de `param_2._3_1_` sugerem um artefato do Ghidra: o byte alto do ponteiro está sendo usado como acumulador auxiliar. Na reconstrução limpa, isso foi separado em variável `base` (inferência).
- Constantes relevantes:
  - `0x8000`: tamanho máximo de bloco;
  - `0x00FFFFFF`: máscara usada pelo artefato de ponteiro/acumulador;
  - `0x100`: bit de escape para largura 9.

## Chamadas importantes
- `FUN_1009fdd6(&param_1)`: inicializa/prepara bloco do fluxo; retorna sucesso/falha.
- `FUN_1009fd64(bits)`: lê `bits` bits do fluxo.
- `FUN_1009fe36()`: finaliza o bloco atual.
- `memset`: zera o buffer de saída.

## Pseudocódigo limpo
```c
int DecodeVariableWidthDelta(void *streamState,
                            unsigned char *outBuffer,
                            uint outSize,
                            char outputMode)
{
    if (streamState == NULL || outBuffer == NULL)
        return 0;

    memset(outBuffer, 0, outSize);

    unsigned char *dst = outBuffer;
    uint remaining = outSize;

    while (remaining != 0) {
        if (!BeginBlock(&streamState))   // FUN_1009fdd6
            return 0;

        uint chunk = (remaining < 0x8000) ? remaining : 0x8000;

        signed char delta = 0;          // cVar1
        unsigned char base = 0;         // acumulador secundário
        unsigned char bits = 9;         // bVar2
        uint produced = 0;

        while (produced < chunk) {
            unsigned short code = ReadBits(bits);  // FUN_1009fd64

            if (bits < 7) {
                if (code == (1u << (bits - 1))) {
                    unsigned short n = ReadBits(3) + 1;
                    if (bits <= n)
                        n++;
                    bits = (unsigned char)n;
                    continue; // escape: não emite byte
                }
                if (bits < 8)
                    code = (unsigned char)((signed char)(code << (8 - bits)) >> (8 - bits));
            } else if (bits < 9) {
                unsigned char limit = (unsigned char)((0xFF >> (9 - bits)) - 4);
                if (limit < code && code <= (unsigned short)(limit + 8)) {
                    code -= limit;
                    if (bits <= code)
                        code++;
                    bits = (unsigned char)code;
                    continue; // escape: não emite byte
                }
                if (bits < 8)
                    code = (unsigned char)((signed char)(code << (8 - bits)) >> (8 - bits));
            } else {
                if (bits != 9)
                    return 0; // estado inválido (inferência)

                if (code & 0x100) {
                    bits = (unsigned char)(code + 1);
                    continue; // escape: não emite byte
                }
                // valor normal de 9 bits: sem extensão de sinal
            }

            delta += (signed char)code;
            base = (unsigned char)(base + (unsigned char)delta);

            unsigned char outByte = (outputMode == 0)
                                    ? (unsigned char)delta
                                    : base;

            *dst++ = outByte;
            produced++;
        }

        FinalizeBlock();  // FUN_1009fe36
        remaining -= chunk;
    }

    return 1;
}
```