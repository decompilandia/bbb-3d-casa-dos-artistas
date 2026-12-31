# Relatório de decompilação — `FUN_10017bae`

## Nome provável
Registrador de comandos de **Bank** do Blitz3D/BBB3D (inferência). A função não implementa lógica de bank; apenas registra comandos/assinaturas e seus handlers.

## Assinatura observada
```c
void FUN_10017bae(code *param_1)
```

## Parâmetros
- `param_1`: ponteiro para função de registro de comandos (inferência). É chamada repetidamente com dois argumentos: um literal de string de assinatura e um ponteiro para a implementação do comando.

## Passo a passo
1. Registra `CreateBank` com `FUN_1001774c`.
2. Registra `FreeBank` com `FUN_100177cd`.
3. Registra `BankSize` com `FUN_100177fc`.
4. Registra `ResizeBank` com `LAB_10017858`.
5. Registra `CopyBank` com `FUN_100178e0`.
6. Registra `PeekByte` com `FUN_1001797c`.
7. Registra `PeekShort` com `FUN_10017998`.
8. Registra `PeekInt` com `FUN_100179b7`.
9. Registra `PeekFloat` com `FUN_100179d5`.
10. Registra `PokeByte` com `FUN_100179f3`.
11. Registra `PokeShort` com `FUN_10017a12`.
12. Registra `PokeInt` com `FUN_10017a33`.
13. Registra `PokeFloat` com `FUN_10017a52`.
14. Registra `ReadBytes` com `FUN_10017a71`.
15. Registra `WriteBytes` com `FUN_10017ab4`.
16. Registra `CallDLL` com `LAB_10017af7`.
17. Retorna.

## Globais / estruturas / offsets
Nenhum acesso explícito a estrutura ou campo com offset é visível nesta função. Os únicos símbolos relevantes são literais de string e ponteiros de função, conforme labels do Ghidra:

- `s__CreateBank_size_0_100e1e94` → `FUN_1001774c`
- `s_FreeBank_bank_100e1e84` → `FUN_100177cd`
- `s__BankSize_bank_100e1e74` → `FUN_100177fc`
- `s_ResizeBank_bank_size_100e1e5c` → `LAB_10017858`
- `s_CopyBank_src_bank_src_offset_des_100e1e20` → `FUN_100178e0`
- `s__PeekByte_bank_offset_100e1e08` → `FUN_1001797c`
- `s__PeekShort_bank_offset_100e1df0` → `FUN_10017998`
- `s__PeekInt_bank_offset_100e1dd8` → `FUN_100179b7`
- `s__PeekFloat_bank_offset_100e1dc0` → `FUN_100179d5`
- `s_PokeByte_bank_offset_value_100e1da4` → `FUN_100179f3`
- `s_PokeShort_bank_offset_value_100e1d88` → `FUN_10017a12`
- `s_PokeInt_bank_offset_value_100e1d6c` → `FUN_10017a33`
- `s_PokeFloat_bank_offset_value_100e1d50` → `FUN_10017a52`
- `s__ReadBytes_bank_file_offset_coun_100e1d2c` → `FUN_10017a71`
- `s__WriteBytes_bank_file_offset_cou_100e1d08` → `FUN_10017ab4`
- `s__CallDLL_dll_name_func_name_in_b_100e1cd4` → `LAB_10017af7`

## Chamadas importantes
- `param_1`: callback de registro de comando (inferência).
- Handlers registrados: `FUN_1001774c`, `FUN_100177cd`, `FUN_100177fc`, `LAB_10017858`, `FUN_100178e0`, `FUN_1001797c`, `FUN_10017998`, `FUN_100179b7`, `FUN_100179d5`, `FUN_100179f3`, `FUN_10017a12`, `FUN_10017a33`, `FUN_10017a52`, `FUN_10017a71`, `FUN_10017ab4`, `LAB_10017af7`.

## Pseudocódigo limpo
```c
void FUN_10017bae(code *registerCommand)
{
    registerCommand(s__CreateBank_size_0_100e1e94, FUN_1001774c);
    registerCommand(s_FreeBank_bank_100e1e84, FUN_100177cd);
    registerCommand(s__BankSize_bank_100e1e74, FUN_100177fc);
    registerCommand(s_ResizeBank_bank_size_100e1e5c, LAB_10017858);
    registerCommand(s_CopyBank_src_bank_src_offset_des_100e1e20, FUN_100178e0);
    registerCommand(s__PeekByte_bank_offset_100e1e08, FUN_1001797c);
    registerCommand(s__PeekShort_bank_offset_100e1df0, FUN_10017998);
    registerCommand(s__PeekInt_bank_offset_100e1dd8, FUN_100179b7);
    registerCommand(s__PeekFloat_bank_offset_100e1dc0, FUN_100179d5);
    registerCommand(s_PokeByte_bank_offset_value_100e1da4, FUN_100179f3);
    registerCommand(s_PokeShort_bank_offset_value_100e1d88, FUN_10017a12);
    registerCommand(s_PokeInt_bank_offset_value_100e1d6c, FUN_10017a33);
    registerCommand(s_PokeFloat_bank_offset_value_100e1d50, FUN_10017a52);
    registerCommand(s__ReadBytes_bank_file_offset_coun_100e1d2c, FUN_10017a71);
    registerCommand(s__WriteBytes_bank_file_offset_cou_100e1d08, FUN_10017ab4);
    registerCommand(s__CallDLL_dll_name_func_name_in_b_100e1cd4, LAB_10017af7);
}
```