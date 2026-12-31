# Relatório de tradução — `FUN_100a8d5b`

## Nome provável (inferência)

Rotina interna de conversão de número de ponto flutuante de 80 bits para representação decimal ASCII, semelhante a uma função de formatação de float da CRT (`__fptostr`-like / conversão para string decimal). (inferência)

## Assinatura

```c
undefined4 FUN_100a8d5b(
    int    param_1,   // 32 bits baixos da mantissa (inferência)
    uint   param_2,   // 32 bits altos da mantissa (inferência)
    uint   param_3,   // sinal (bit 15) + expoente (bits 0..14) (inferência)
    int    param_4,   // precisão / quantidade solicitada (inferência)
    byte   param_5,   // flags; bit 0 altera o cálculo da quantidade de dígitos (inferência)
    short *param_6    // saída: estrutura/buffer de conversão decimal
);
```

## Estrutura de saída em `param_6` (offsets)

| Offset | Tipo | Significado |
|---:|---|---|
| `+0` | `short` | Expoente decimal resultante (`sVar7`), ou `0` em casos especiais/zero |
| `+2` | `byte` | Sinal: `' '` (`0x20`) se positivo, `'-'` (`0x2d`) se negativo |
| `+3` | `byte` | Quantidade de dígitos ASCII gerados |
| `+4`... | `char[]` | Dígitos ASCII, seguidos de terminador `'\0'` |

## Passo a passo

1. Inicializa `local_8 = 1` (status de sucesso normal).
2. Define o sinal em `param_6[1]` (offset `+2`) com base no bit 15 de `param_3`.
3. Se o valor for zero (`expoente == 0` e mantissa alta/baixa == 0):
   - grava expoente `0`;
   - sinal espaço;
   - quantidade de dígitos `1`;
   - dígito `'0'`;
   - terminador;
   - retorna `1`.
4. Se o expoente for `0x7fff` (caso especial NaN/Inf):
   - grava expoente `1`;
   - identifica `INF`, `IND`, `QNAN` ou `SNAN`;
   - copia a string correspondente para a área de dígitos (`param_6 + 2`, ou seja offset `+4`);
   - grava quantidade de dígitos `5` ou `6`;
   - retorna `0`.
5. Caso normal:
   - monta um valor de 12 bytes em `local_14...cStack_9` a partir da mantissa e expoente de 80 bits;
   - calcula um expoente decimal aproximado `sVar7`;
   - chama `FUN_100a9cc8(&local_14, -sVar7, 1)` para escalar a mantissa;
   - se o expoente binário ajustado for maior que `0x3ffe`, incrementa `sVar7` e multiplica por `0.1` usando `FUN_100a9aa8(&local_14, &local_20)`;
   - grava `*param_6 = sVar7`;
   - calcula a quantidade de dígitos:
     - se bit 0 de `param_5` for 0: `iVar9 = param_4`;
     - se bit 0 for 1: `iVar9 = param_4 + sVar7`; se `<= 0`, trata como zero;
   - limita `iVar9` a `0x15` (21);
   - zera o campo de expoente local e executa 8 chamadas a `FUN_100a9986`;
   - se `iVar8 < 0`, executa `-iVar8` chamadas a `FUN_100a99b4`;
   - gera `iVar9 + 1` dígitos:
     - salva o valor atual;
     - aplica rotinas de escala/soma (`FUN_100a9986`, `___add_12`);
     - extrai o dígito de `cStack_9`;
     - grava o dígito ASCII em `param_6 + 4 + i`.
6. Arredondamento:
   - se o último dígito for maior que `'4'`, propaga carry para a esquerda;
   - se todos forem `'9'`, incrementa o expoente decimal;
   - grava a quantidade final de dígitos e terminador;
   - retorna `1`.
7. Se, após remoção de zeros à direita, não restar dígito significativo:
   - zera expoente;
   - sinal espaço;
   - quantidade `1`;
   - dígito `'0'`;
   - terminador;
   - retorna `1`.

## Globais / constantes importantes

- `local_20..local_15`: constante local de 12 bytes equivalente a `0.1` em formato de 80 bits (inferência).
- Strings especiais referenciadas:
  - `s_1_INF_10102340` → provável `"1#INF"` (inferência)
  - `s_1_QNAN_10102338` → provável `"1#QNAN"` (inferência)
  - `s_1_IND_10102348` → provável `"1#IND"` (inferência)
  - `s_1_SNAN_10102350` → provável `"1#SNAN"` (inferência)

## Chamadas importantes

- `FUN_100a41f0(dest, src)`: provável cópia de string para a área de dígitos (inferência).
- `FUN_100a9cc8(&local, -sVar7, 1)`: escala inicial da mantissa pelo expoente decimal (inferência).
- `FUN_100a9aa8(&local, &const0.1)`: multiplicação por `0.1` (inferência).
- `FUN_100a9986(&local)`: operação de escala/normalização usada na extração de dígitos (inferência).
- `FUN_100a99b4(&local)`: operação inversa de escala (inferência).
- `___add_12(&local, &salvo)`: soma de valores de 12 bytes (inferência).

## Pseudocódigo limpo

```c
int converter_float80_para_decimal(
    uint32_t mantissa_lo,
    uint32_t mantissa_hi,
    uint32_t sinal_expoente,
    int precisao,
    unsigned char flags,
    SaidaDecimal *saida)
{
    int status = 1;

    // sinal
    saida->sinal = (sinal_expoente & 0x8000) ? '-' : ' ';

    uint32_t expoente = sinal_expoente & 0x7fff;

    // zero
    if (expoente == 0 && mantissa_hi == 0 && mantissa_lo == 0) {
        saida->expoente_decimal = 0;
        saida->sinal = ' ';
        saida->qtd_digitos = 1;
        saida->digitos[0] = '0';
        saida->digitos[1] = '\0';
        return 1;
    }

    // NaN / Inf
    if (expoente == 0x7fff) {
        saida->expoente_decimal = 1;
        const char *texto;

        if (((mantissa_hi == 0x80000000 && mantissa_lo == 0) ||
             (mantissa_hi & 0x40000000)) {
            if ((!(sinal_expoente & 0x8000) || mantissa_hi != 0xc0000000)) {
                if (mantissa_hi != 0x80000000 || mantissa_lo != 0)
                    texto = "1#QNAN";
                else
                    texto = "1#INF";
            } else {
                if (mantissa_lo != 0)
                    texto = "1#QNAN";
                else
                    texto = "1#IND";
            }
            strcpy(saida->digitos, texto);
            saida->qtd_digitos = 5;
        } else {
            texto = "1#SNAN";
            strcpy(saida->digitos, texto);
            saida->qtd_digitos = 6;
        }
        return 0;
    }

    // valor normal
    Float12 local;
    montar_float12(&local, mantissa_lo, mantissa_hi, expoente);

    short expoente_decimal = calcular_expoente_decimal_aproximado(local, expoente);

    escalar_mantissa(&local, -expoente_decimal, 1);

    if (expoente_binario_ajustado(&local) > 0x3ffe) {
        expoente_decimal++;
        multiplicar_por_0_1(&local, CONST_0_1);
    }

    saida->expoente_decimal = expoente_decimal;

    int qtd = precisao;
    if (flags & 1) {
        qtd = precisao + expoente_decimal;
        if (qtd <= 0)
            goto caso_zero;
    }
    if (qtd > 0x15)
        qtd = 0x15;

    preparar_extracao(&local);
    if (expoente_binario_ajustado(&local) < 0)
        dividir_por_potencias_de_10(&local, -expoente_binario_ajustado(&local));

    int total_digitos = qtd + 1;
    char *p = saida->digitos;

    for (int i = 0; i < total_digitos; i++) {
        Float12 salvo = local;
        escalar_para_extracao(&local);
        somar_12(&local, &salvo);
        escalar_para_extracao(&local);
        char digito = local.byte_alto + '0';
        local.byte_alto = 0;
        *p++ = digito;
    }

    // arredondamento
    char *ultimo = p - 1;
    char *primeiro = saida->digitos;

    if (*ultimo > '4') {
        for (char *q = ultimo; primeiro <= q; q--) {
            if (*q != '9') {
                if (primeiro <= q)
                    goto incrementar;
                break;
            }
            *q = '0';
        }
        q = ultimo + 1; // ajuste conforme ponteiro final
        saida->expoente_decimal++;
    incrementar:
        *q += 1;
    } else {
        for (char *q = ultimo; primeiro <= q; q--) {
            if (*q != '0') {
                if (primeiro <= q)
                    goto definir_quantidade;
                break;
            }
        }
        saida->expoente_decimal = 0;
        saida->sinal = ' ';
        saida->qtd_digitos = 1;
        saida->digitos[0] = '0';
        saida->digitos[1] = '\0';
        return 1;
    }

definir_quantidade:
    int qtd_final = (int)(q - (char *)saida) - 3;
    saida->qtd_digitos = (unsigned char)qtd_final;
    saida->digitos[qtd_final] = '\0';
    return 1;

caso_zero:
    saida->expoente_decimal = 0;
    saida->sinal = ' ';
    saida->qtd_digitos = 1;
    saida->digitos[0] = '0';
    saida->digitos[5] = '\0'; // terminador no offset +5, conforme código original
    return 1;
}
```