# Relatório de tradução — `FUN_1008fed3`

## Nome provável (inferência)
Conversor de um caractere largo (`ushort`) para multibyte/byte de saída, semelhante a `wctomb`/`wcrtomb` ou wrapper de conversão de caractere único.

## Assinatura observada
```c
int FUN_1008fed3(undefined1 *param_1, ushort param_2, undefined4 param_3, int *param_4)
```

- `param_1`: ponteiro de saída para o(s) byte(s) convertido(s).
- `param_2`: caractere de entrada (`ushort`).
- `param_3`: parâmetro não utilizado no corpo visível (inferência: reservado/legado).
- `param_4`: ponteiro opcional para estrutura/estado de conversão; se não nulo, seus campos substituem os valores globais padrão.

## Comportamento passo a passo
1. Carrega valores padrão de globais:
   - `iVar1 = DAT_101333b8`
   - `iVar3 = DAT_101333a8`
2. Se `param_4 != NULL`, sobrescreve:
   - `iVar1 = param_4[1]`
   - `iVar3 = *param_4`
3. Se `iVar3 == 0` (inferência: modo direto/sem conversão complexa):
   - Se `param_2 < 0x100`, copia `(char)param_2` para `*param_1` e retorna `1`.
4. Caso contrário (`iVar3 != 0`):
   - Zera `param_4` localmente.
   - Chama ponteiro de função `DAT_10100140` com:
     - `iVar1`
     - constante `0x220`
     - `&param_2`
     - `1`
     - `param_1`
     - `DAT_10114660`
     - `0`
     - `&param_4`
   - Se o retorno for diferente de `0` e `param_4 == NULL`, retorna esse valor.
5. Em caso de falha/sem caminho válido:
   - Obtém ponteiro via `FUN_1009dd1d()`.
   - Escreve `0x2a` nesse local (inferência: código de erro, possivelmente `EILSEQ`).
   - Retorna `-1`.

## Globais e estruturas (offsets)
- `DAT_101333b8`: valor padrão usado como primeiro argumento da conversão (inferência: codepage/handle/locale).
- `DAT_101333a8`: flag/indicador padrão; se zero, permite caminho direto para caracteres `< 0x100`.
- `DAT_10100140`: ponteiro de função de conversão (inferência: rotina do sistema/runtime de conversão).
- `DAT_10114660`: tamanho/limite de destino ou parâmetro auxiliar passado à rotina de conversão (inferência).
- `param_4` quando não nulo: estrutura de dois inteiros:
  - offset `+0`: `*param_4` → flag/estado de conversão.
  - offset `+4`: `param_4[1]` → valor usado como primeiro argumento da conversão.

## Chamadas importantes
- `DAT_10100140`: rotina de conversão invocada no caminho não direto.
- `FUN_1009dd1d()`: obtém local de erro (inferência: equivalente a `errno`/thread-local error slot), onde é gravado `0x2a`.

## Pseudocódigo limpo
```c
int convert_wchar_to_mb(unsigned char *out, unsigned short in_char,
                        unused_param, int *conv_state)
{
    int conv_arg = DAT_101333b8;
    int mode     = DAT_101333a8;

    if (conv_state != NULL) {
        conv_arg = conv_state[1];
        mode     = conv_state[0];
    }

    if (mode == 0) {
        if (in_char < 0x100) {
            *out = (unsigned char)in_char;
            return 1;
        }
    } else {
        int *used_default = NULL;
        int result = DAT_10100140(conv_arg, 0x220, &in_char, 1,
                                  out, DAT_10114660, 0, &used_default);
        if (result != 0 && used_default == NULL) {
            return result;
        }
    }

    int *err = FUN_1009dd1d();
    *err = 0x2a;   // inferência: EILSEQ ou código de erro equivalente
    return -1;
}
```