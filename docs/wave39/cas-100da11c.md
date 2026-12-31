# Relatório de tradução — `FUN_100da11c`

## Nome provável (inferência)
`DecodeAdaptiveDeltaStream` / decodificador de bytes com delta adaptativo por blocos de 32 KiB.

## Assinatura
```c
uint DecodeAdaptiveDeltaStream(void **stream,
                              char *outBuffer,
                              uint length,
                              char mode);
```

## Parâmetros
- `stream` (`param_1`): ponteiro para o estado/posicao do fluxo de entrada; passado por endereco para `FUN_100da092`.
- `outBuffer` (`param_2`): buffer de saida.
- `length` (`param_3`): quantidade total de bytes a decodificar.
- `mode` (`param_4`): flag de saida. Se `0`, grava o delta acumulado do simbodo; caso contrario, grava o acumulador de alto byte do ponteiro empacotado (inferência: modo absoluto vs. delta).

## Visão geral
A função zera o buffer de saida e processa a entrada em blocos de no maximo `0x8000` bytes. Para cada bloco, inicializa/prepara a leitura com `FUN_100da092`, decodifica simbodo a simbodo usando um leitor de bits com largura adaptativa (`FUN_100da01f`), e ao final chama `FUN_100da0f4`. O ponteiro de saida e usado de forma empacotada: 24 bits baixos como endereco e 8 bits altos como acumulador de deltas dentro do bloco.

## Passo a passo
1. Valida `outBuffer` e `stream`; se algum for nulo, retorna `0`.
2. `memset(outBuffer, 0, length)`.
3. Enquanto `length != 0`:
   - Calcula `chunk = min(length, 0x8000)`.
   - Chama `FUN_100da092(&stream)`; se falhar, retorna `0`.
   - Limpa o byte alto de `outBuffer`, zerando o acumulador do bloco.
   - Inicializa `bits = 9`, `delta = 0`, `count = 0`.
   - Enquanto `count < chunk`:
     - Le `code = FUN_100da01f(bits)`.
     - Se `bits < 7`:
       - Se `code != 1 << (bits - 1)`, sign-extende `code` para 8 bits e vai para saida.
       - Caso contrario, le 3 bits, faz `newBits = lido + 1`; se `bits <= newBits`, incrementa `newBits`; atualiza `bits = newBits`; nao produz saida.
     - Se `bits == 8`:
       - Calcula limiar `123`.
       - Se `123 < code <= 131`, converte para `1..8`, aplica o mesmo ajuste de incremento e atualiza `bits`; nao produz saida.
       - Caso contrario, vai para saida com `code`.
     - Se `bits == 9`:
       - Se `code & 0x100`, atualiza `bits = (byte)(code + 1)`; nao produz saida.
       - Caso contrario, vai para saida com `code`.
     - Se `bits` for outro valor, chama `FUN_100da0f4()` e retorna `0`.
     - Saida:
       - `delta += (signed char)code`.
       - Acumulador alto += `delta`.
       - Byte gravado = `delta` se `mode == 0`, senao acumulador alto.
       - Avanca cursor e `count`.
   - Chama `FUN_100da0f4()`.
   - `length -= chunk`.
4. Retorna `1`.

## Globais/estruturas/offsets
- Nao ha offsets de campos de estrutura explicitos no trecho.
- Manipulacao de ponteiro empacotado:
  - mascara `0x00ffffff` para preservar os 24 bits baixos;
  - byte alto usado como acumulador de deltas do bloco.
- Constantes relevantes: bloco `0x8000`, largura inicial `9`, limiar de 8 bits `123`, mascara de bit alto `0x100`.

## Chamadas importantes
- `FUN_100da092(&stream)`: prepara/le cabecalho do bloco; retorna sucesso.
- `FUN_100da01f(bits)`: le `bits` bits do fluxo e retorna `ushort`.
- `FUN_100da0f4()`: finaliza/flush do estado de bits do bloco.
- `memset`: zera o buffer de saida.

## Pseudocodigo limpo
```c
uint DecodeAdaptiveDeltaStream(void **stream,
                              char *outBuffer,
                              uint length,
                              char mode)
{
    char *cursor = outBuffer;
    if (!outBuffer || !stream) return 0;

    memset(outBuffer, 0, length);

    while (length != 0) {
        uint chunk = (length < 0x8000) ? length : 0x8000;

        if (!FUN_100da092(stream))
            return 0;

        uint packed = (uint)outBuffer & 0x00ffffff; /* 24 bits de endereco */
        uint bits = 9;
        signed char delta = 0;
        uint count = 0;

        while (count < (ushort)chunk) {
            ushort code = FUN_100da01f((byte)bits);

            if (bits < 7) {
                if (code != (1u << (bits - 1))) {
                    if (bits < 8)
                        code = (ushort)(signed char)((signed char)code << (8 - bits)) >> (8 - bits);
                    goto output;
                }

                ushort newBits = FUN_100da01f(3) + 1;
                if (bits <= newBits) newBits++;
                bits = newBits;
                continue;
            }
            else if (bits == 8) {
                byte threshold = 123;
                if (code > threshold && code <= (ushort)(threshold + 8)) {
                    ushort newBits = (ushort)(code - threshold);
                    if (bits <= newBits) newBits++;
                    bits = newBits;
                    continue;
                }
                goto output;
            }
            else if (bits == 9) {
                if (code & 0x100) {
                    bits = (byte)(code + 1);
                    continue;
                }
                goto output;
            }
            else {
                FUN_100da0f4();
                return 0;
            }

        output:
            delta += (signed char)code;
            packed = (packed & 0x00ffffff) | ((((packed >> 24) + delta) & 0xff) << 24);
            *cursor++ = (mode == 0) ? delta : (signed char)(packed >> 24);
            count++;
        }

        FUN_100da0f4();
        length -= chunk;
    }

    return 1;
}
```