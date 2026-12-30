# Relatório de tradução — `FUN_1007d3aa`

## Nome provável
**Tratador de erro/exceção de ponto flutuante do runtime Blitz3D** (inferência) — algo como `bbFloatError` / `bbFPUExceptionHandler`. A função não tem parâmetros formais no Ghidra, mas opera sobre o frame do chamador (`unaff_EBP`) e consome `ST0`.

## Parâmetros efetivos (inferidos)
A função parece ser chamada em contexto de exceção FPU, usando dados do frame do chamador:

| Origem | Uso |
|---|---|
| `ST0` | Valor de ponto flutuante envolvido no erro |
| `[EBP+0x08]` | Inteiro copiado para o descritor de erro em `-0x86` |
| `[EBP+0x0C]` | Inteiro copiado para `-0x82` |
| `[EBP+0x10]` | Inteiro copiado para `-0x7E`, se aplicável |
| `[EBP+0x14]` | Inteiro copiado para `-0x7A`, se aplicável |
| `DAT_100fe748` | Flag global; se diferente de zero, aborta |

## Passo a passo
1. Se `DAT_100fe748 != 0`, retorna imediatamente (inferência: já está em tratamento de erro ou modo desabilitado).
2. Salva `ST0` como `double` em `[EBP-0x2D0]`.
3. Lê `cVar1 = *(char *)(EBP-0x90)`.
4. Se `cVar1 != 0`:
   - Se for diferente de `-1` e `-2`, e não for zero: grava `cVar1` em `[EBP-0x8E]` e segue para finalização.
   - Se for `-1` ou `-2` (`0xFF`/`0xFE`): extrai o campo de expoente do `double` em `[EBP-0x2CA]` com máscara `0x7FF0`.
     - Expoente `0`: grava código `4` em `[EBP-0x8E]`, ajusta `ST0` com `fscale` por constante, e aplica fator se `|ST0|` for pequeno.
     - Expoente `0x7FF0`: grava código `3` em `[EBP-0x8E]`, ajusta `ST0` com `fscale`, e aplica fator se `|ST0|` for grande.
     - Segue para finalização.
5. Se o bit `0x20` de `[EBP-0xA4]` estiver ativo, retorna.
6. Se o bit `0x20` de `in_FPUStatusWord` não estiver ativo, retorna.
7. Caso contrário, grava código `8` em `[EBP-0x8E]`.
8. Finalização (`LAB_1007d479`):
   - `[EBP-0x8A] = *(int *)(EBP-0x94) + 1` (inferência: incremento de contador/linha).
   - Se o bit 0 de `[EBP-0x2C8]` for zero:
     - Copia `[EBP+0x08]` para `[EBP-0x86]`.
     - Copia `[EBP+0x0C]` para `[EBP-0x82]`.
     - Se o byte em `*(EBP-0x94)+0x0D` não for `1`:
       - Copia `[EBP+0x10]` para `[EBP-0x7E]`.
       - Copia `[EBP+0x14]` para `[EBP-0x7A]`.
   - Salva `ST0` ajustado como `double` em `[EBP-0x76]`.
   - Chama `FUN_100855b5` com:
     - `(int)*(char *)(*(EBP-0x94)+0x0E)` (inferência: tipo/código de erro),
     - `EBP-0x8E` (ponteiro para descritor de erro),
     - `EBP-0xA4` (ponteiro para status/flags).

## Globais e estruturas (offsets inferidos)
| Símbodo/Offset | Interpretação provável |
|---|---|
| `DAT_100fe748` | Flag global de controle/tratamento de erro |
| `EBP-0x2D0` | `double` valor original de `ST0` |
| `EBP-0x2CA` | Palavra alta do `double`, usada para extrair expoente |
| `EBP-0x2C8` | Byte de flags; bit 0 controla cópia de parâmetros |
| `EBP-0xA4` | Palavra de status FPU/flags; bit `0x20` indica exceção de precisão |
| `EBP-0x94` | Ponteiro para objeto/contexto atual (inferência: frame/função) |
| `EBP-0x90` | Código/estado inicial de erro (`char`) |
| `EBP-0x8E` | Início do descritor de erro (`int` código) |
| `EBP-0x8A` | Contador/linha incrementada |
| `EBP-0x86` | Parâmetro 1 do erro |
| `EBP-0x82` | Parâmetro 2 do erro |
| `EBP-0x7E` | Parâmetro 3 do erro |
| `EBP-0x7A` | Parâmetro 4 do erro |
| `EBP-0x76` | `double` valor final ajustado |
| `*(EBP-0x94)+0x0D` | Byte de controle do contexto |
| `*(EBP-0x94)+0x0E` | Tipo/código passado a `FUN_100855b5` |

## Chamadas importantes
- `fscale` — ajusta expoente de `ST0`.
- `ABS` — compara magnitude de `ST0`.
- `FUN_100855b5` — provável despachante de erro do runtime (inferência), recebe tipo, descritor e status.

## Pseudocódigo limpo
```c
void FUN_1007d3aa(void) // provável tratador de erro FPU
{
    if (g_errorFlag != 0) return; // DAT_100fe748

    double original = (double)ST0;
    *(double*)(EBP - 0x2D0) = original;

    char code = *(char*)(EBP - 0x90);

    if (code != 0) {
        if (code != -1 && code != -2) {
            if (code == 0) return;
            *(int*)(EBP - 0x8E) = code;
            goto finish;
        }

        ushort expo = *(ushort*)(EBP - 0x2CA) & 0x7FF0;

        if (expo == 0) {
            *(int*)(EBP - 0x8E) = 4;
            ST0 = fscale(ST0, C1);
            if (fabs(ST0) < C2) ST0 *= C3;
            goto finish;
        }

        if (expo == 0x7FF0) {
            *(int*)(EBP - 0x8E) = 3;
            ST0 = fscale(ST0, C4);
            if (fabs(ST0) > C5) ST0 *= C6;
            goto finish;
        }
    }

    if ((*(ushort*)(EBP - 0xA4) & 0x20) != 0) return;
    if ((FPUStatusWord & 0x20) == 0) return;

    *(int*)(EBP - 0x8E) = 8;

finish:
    *(int*)(EBP - 0x8A) = *(int*)(EBP - 0x94) + 1;

    if (((*(byte*)(EBP - 0x2C8)) & 1) == 0) {
        *(int*)(EBP - 0x86) = *(int*)(EBP + 0x08);
        *(int*)(EBP - 0x82) = *(int*)(EBP + 0x0C);

        if (*(char*)(*(int*)(EBP - 0x94) + 0x0D) != 1) {
            *(int*)(EBP - 0x7E) = *(int*)(EBP + 0x10);
            *(int*)(EBP - 0x7A) = *(int*)(EBP + 0x14);
        }
    }

    *(double*)(EBP - 0x76) = (double)ST0;

    FUN_100855b5(
        (int)*(char*)(*(int*)(EBP - 0x94) + 0x0E),
        EBP - 0x8E,
        EBP - 0xA4
    );
}
```

*(C1..C6 são constantes de `_DAT_100d2a50`..`_DAT_100d2a78`; valores exatos não inferidos aqui.)*