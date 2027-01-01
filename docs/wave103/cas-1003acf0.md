# Relatório de decompilação — `FUN_1003acf0`

## Nome provável
`FUN_1003acf0` — provável rotina de projeção/desenho de marcador ou rótulo 2D associado a uma entidade, condicionada por um modo global (inferência).

## Assinatura / parâmetros
- `void __fastcall FUN_1003acf0(undefined4 *param_1)`
- `param_1`: ponteiro para uma estrutura/variável cujo primeiro `undefined4` (`*param_1`) é usado como identificador/handle de entidade (inferência).

## Comportamento passo a passo
1. Lê o global `DAT_1012ba1c` e só executa se for `1` ou `2`.
2. Zera `local_c` e `local_10`.
3. Chama o ponteiro de função global `DAT_10100284` com `*param_1` e `&local_20`, preenchendo provavelmente um par de valores em `local_20`/`uStack_1c` (inferência).
4. Se o modo for `1`:
   - `local_10 = FUN_10047e50()`;
   - `uStack_1c = FUN_10047e60()`.
5. Caso contrário (modo `2`):
   - `local_10 = local_20`.
6. Atribui `local_c = uStack_1c`.
7. Chama o ponteiro de função global `DAT_10100280` com `*param_1` e um buffer local em `stack0xffffffd0`.
8. Chama `FUN_10047680()`.
9. Obtém `iVar1 = *DAT_1012ba0c`.
10. Calcula `uVar2 = FUN_10052110(&local_20, 0, 0)`.
11. Chama o método no offset `0x14` da vtable do objeto apontado por `DAT_1012ba0c`, passando `DAT_1012ba0c`, o buffer `stack0xffffffd0` e `uVar2`.

## Globais e estruturas (offsets)
- `DAT_1012ba1c`: global inteiro de modo/estado; função só atua para valores `1` ou `2`.
- `DAT_10100284`: ponteiro global para função chamada como `fn(*param_1, &local_20)`.
- `DAT_10100280`: ponteiro global para função chamada como `fn(*param_1, &stack0xffffffd0)`.
- `DAT_1012ba0c`: ponteiro global para objeto com vtable; método usado está no offset `0x14`.
- `stack0xffffffd0`: buffer local não nomeado recuperado pelo compilador, provavelmente em `ebp-0x30` (inferência).
- `local_20` / `uStack_1c`: par de valores adjacentes, provavelmente coordenadas 2D ou componentes de vetor (inferência).
- `local_10` / `local_c`: segundo par de valores derivado do primeiro, usado depois em `FUN_10052110`.

## Chamadas importantes
- `FUN_10047e50()`: retorna valor usado como primeira componente no modo `1`.
- `FUN_10047e60()`: retorna valor usado como segunda componente no modo `1`.
- `FUN_10047680()`: chamada sem argumentos, provável preparação/atualização de estado (inferência).
- `FUN_10052110(&local_20, 0, 0)`: constrói ou converte algo a partir do par `local_20`/`uStack_1c`.
- Método em `*(code **)(iVar1 + 0x14)`: chamada final de renderização/desenho no objeto global (inferência).

## Pseudocódigo limpo
```c
void __fastcall FUN_1003acf0(undefined4 *param_1)
{
    int mode = DAT_1012ba1c;

    if (mode <= 0 || mode >= 3)
        return;

    undefined4 local_20 = 0;   /* inferência: componente 0 */
    undefined4 uStack_1c = 0; /* inferência: componente 1 */
    undefined4 local_10 = 0;
    undefined4 local_c = 0;

    /* Preenche local_20/uStack_1c a partir da entidade */
    DAT_10100284_fn(*param_1, &local_20);

    if (mode == 1) {
        local_10 = FUN_10047e50();
        uStack_1c = FUN_10047e60();
    } else {
        local_10 = local_20;
    }

    local_c = uStack_1c;

    /* Preenche buffer local stack0xffffffd0 a partir da entidade */
    DAT_10100280_fn(*param_1, &stack0xffffffd0);

    FUN_10047680();

    void **obj = (void **)DAT_1012ba0c;
    undefined4 arg = FUN_10052110(&local_20, 0, 0);

    /* Chamada de método virtual no offset 0x14 */
    ((void (*)(void *, void *, undefined4))obj[5])(obj, &stack0xffffffd0, arg);
}
```