# Relatório de função decompilada

## Nome provável (inferência)
`EnumerateGraphicsModes` / `LoadGfxModeList` — função sem parâmetros que preenche a lista global de modos gráficos disponíveis.

## Assinatura
```c
void EnumerateGraphicsModes(void);
```

## Parâmetros
- Nenhum.

## Passo a passo
1. Chama `(*DAT_10100344)()` para obter a quantidade de modos gráficos disponíveis.
2. Armazena o resultado em `PTR_DAT_1011b8c4 + 0xA4`.
3. Se a quantidade for maior que `0x1F` (31), limita para `0x20` (32).
4. Para cada índice `i` de `0` até `quantidade - 1`:
   - Chama `(*DAT_10100340)(i, buffer_temporario, 0x34)` para preencher informações do modo `i` em um buffer temporário de 52 bytes (`0x34`).
   - Chama `FUN_100d1c5b(PTR_DAT_1011b8c4 + i*0x50 + 0xA8, buffer_temporario_local_30, 0x50)` para copiar 80 bytes (`0x50`) para a entrada correspondente do array global.
5. Retorna.

## Globais / estruturas (offsets)
- `PTR_DAT_1011b8c4`: ponteiro para estrutura global de estado gráfico (inferência).
  - `+0xA4`: `int` com a quantidade de modos gráficos, limitada a no máximo 32.
  - `+0xA8`: início de array de modos gráficos; cada entrada tem stride `0x50` (80 bytes).
- `DAT_10100344`: ponteiro de função, provavelmente `CountGfxModes` ou equivalente (inferência).
- `DAT_10100340`: ponteiro de função, provavelmente obtém/preenche informações de um modo gráfico (inferência).
- `FUN_100d1c5b`: helper provável de cópia de memória, com semântica provável `destino, origem, tamanho` (inferência).

## Chamadas importantes
- `(*DAT_10100344)()` — obtém quantidade de modos.
- `(*DAT_10100340)(i, local_38, 0x34)` — preenche buffer temporário com dados do modo `i`.
- `FUN_100d1c5b(destino_global, local_30, 0x50)` — copia 80 bytes para a entrada global do modo.

## Observação sobre buffer temporário (inferência)
A decompilação declara `local_38[8]` e `local_30[44]`, totalizando 52 bytes (`0x34`). O preenchimento usa 52 bytes a partir de `local_38`, enquanto a cópia usa `local_30` como origem e tamanho 80 (`0x50`). Isso pode indicar:
- um buffer temporário maior do que o Ghidra representou; ou
- um artefato de layout de pilha na decompilação.

Portanto, a origem exata da cópia deve ser tratada como `local_30` conforme o código decompilado, sem assumir deslocamento adicional não evidente.

## Pseudocódigo limpo
```c
void EnumerateGraphicsModes(void)
{
    int count = CountGfxModes();          // (*DAT_10100344)()
    g_state->gfxModeCount = count;

    if (g_state->gfxModeCount > 31) {
        g_state->gfxModeCount = 32;
    }

    for (int i = 0; i < g_state->gfxModeCount; i++) {
        unsigned char temp[0x50];        // buffer temporário na pilha

        GetGfxModeInfo(i, temp, 0x34);   // (*DAT_10100340)(i, temp, 0x34)

        // origem conforme decompilação: local_30
        MemCopy(&g_state->gfxModes[i], temp_local_30, 0x50);
        // FUN_100d1c5b(&g_state->gfxModes[i], temp_local_30, 0x50)
    }
}
```