# Relatório de função decompilada

## Nome provável (inferência)
`adler32` / atualização de checksum Adler-32.

## Assinatura observada
```c
uint FUN_100bcfe3(uint param_1, byte *param_2, uint param_3)
```

## Parâmetros
- `param_1`: valor Adler-32 empacotado em 32 bits:
  - bits 0..15: componente `A`;
  - bits 16..31: componente `B`.
- `param_2`: ponteiro para buffer de bytes a processar.
- `param_3`: quantidade de bytes a processar.

## Retorno
- `uint` com o novo valor Adler-32 empacotado: `(B << 16) | A`.
- Se `param_2 == NULL`, retorna `1` (inferência: comportamento de inicialização/validação estilo zlib).

## Passo a passo
1. Separa `param_1` em:
   - `uVar3 = param_1 & 0xFFFF` (componente A);
   - `param_1 = param_1 >> 16` (componente B).
2. Se `param_2 == NULL`, define `uVar3 = 1` e retorna `1`.
3. Enquanto houver bytes restantes (`param_3 != 0`):
   - Define tamanho do bloco atual:
     - `0x15B0` (5552) se restarem pelo menos esse valor;
     - caso contrário, o restante.
   - Subtrai o tamanho processado de `param_3`.
   - Se o bloco tiver pelo menos 16 bytes:
     - Processa em blocos de 16 bytes de forma otimizada.
     - Para cada bloco, calcula somas cumulativas dos 16 bytes.
     - Atualiza `A` com a soma cumulativa final do bloco.
     - Atualiza `B` com a soma de todas as somas cumulativas intermediárias e finais.
     - Avança o ponteiro em 16 bytes.
   - Processa os bytes restantes do bloco, de 1 em 1:
     - `A += byte`;
     - `B += A`.
   - Aplica módulo `0xFFF1` (65521) em `A` e `B`.
4. Empacota e retorna `(B << 16) | A`.

## Constantes relevantes
- `0xFFF1` = 65521: módulo Adler-32.
- `0x15B0` = 5552: tamanho máximo de bloco antes da redução modular.
- `0x10` = 16: tamanho do bloco otimizado.

## Globais / estruturas / offsets
- Nenhuma global ou estrutura com offset é acessada diretamente nesta função.
- Apenas constantes imediatas e aritmética sobre parâmetros/ponteiro.

## Chamadas importantes
- Nenhuma chamada de função externa é realizada.
- Toda a lógica é aritmética inline.

## Pseudocódigo limpo
```c
uint adler32(uint adler, const byte *buf, uint len)
{
    uint a = adler & 0xFFFF;
    uint b = adler >> 16;

    if (buf == NULL) {
        return 1;
    }

    while (len != 0) {
        uint n = (len < 0x15B0) ? len : 0x15B0;
        len -= n;

        if (n >= 16) {
            uint blocks = n >> 4;
            n &= 0x0F;

            do {
                int s1  = a + buf[0];
                int s2  = s1 + buf[1];
                int s3  = s2 + buf[2];
                int s4  = s3 + buf[3];
                int s5  = s4 + buf[4];
                int s6  = s5 + buf[5];
                int s7  = s6 + buf[6];
                int s8  = s7 + buf[7];
                int s9  = s8 + buf[8];
                int s10 = s9 + buf[9];
                int s11 = s10 + buf[10];
                int s12 = s11 + buf[11];
                int s13 = s12 + buf[12];
                int s14 = s13 + buf[13];
                int s15 = s14 + buf[14];
                int s16 = s15 + buf[15];

                a = s16;
                b += s1 + s2 + s3 + s4 + s5 + s6 + s7 + s8 +
                     s9 + s10 + s11 + s12 + s13 + s14 + s15 + s16;

                buf += 16;
            } while (--blocks != 0);
        }

        while (n != 0) {
            a += *buf++;
            b += a;
            n--;
        }

        a %= 0xFFF1;
        b %= 0xFFF1;
    }

    return (b << 16) | a;
}
```