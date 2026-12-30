# Decompilações Wave 3 — digest-07

Relatório baseado exclusivamente em `docs/wave3/data/digest-07.txt` (12 funções). Sem strings declaradas no digest; classificações são inferências cautelosas.

## 1. `0x10026f4c` (size 1332)
- **Provável função:** processa flags/bits do parâmetro (EBP+0x10): extrai `(uVar12 >> 2) & 1` e deriva valor 400/700 conforme bit 0; despacha para várias sub-rotinas (`FUN_10026dd0`, `FUN_10026efc`, `FUN_10026f2b`, `FUN_10027e5d`, `FUN_10024db8`, `FUN_10001b2f`, `FUN_10001e5b`, `FUN_10001f29`) e recursão a si mesma.
- **Sistema:** indeterminado pelo digest (sem strings); possivelmente runtime/utilidade (manipulação de flags + dispatch).

## 2. `0x100277d6` (size 730)
- **Provável função:** recebe `param_1` (uint) e `param_2` (int); inicializa `local_c = 0xffffffff`, `local_10 = 0`; lê contador em `param_1 + 0x108` e só prossegue se `< 0x21` (≤32); itera sobre estrutura com múltiplos inteiros locais.
- **Sistema:** indeterminado; possivelmente utilidade/runtime (iteração limitada a 32 elementos).

## 3. `0x1002c256` (size 671)
- **Provável função:** void sem params explícitos; obtém ponteiro `piVar10 = *(EBP+0xc)`; chama `FUN_1002c963`; compara `*piVar10` com sentinela global `DAT_100faf80`; avança `piVar10 + 2`; padrão de handler de nó/item.
- **Sistema:** indeterminado; padrão de tratamento de nó/objeto (possivelmente GUI ou cena).

## 4. `0x100288d2` (size 661)
- **Provável função:** mesmo padrão: `piVar9 = *(EBP+0xc)`; chama `FUN_1002ac1c`; compara `*piVar9` com `DAT_100faefc`; avança +2; booleano de igualdade.
- **Sistema:** indeterminado; tratamento de nó/objeto.

## 5. `0x10028d77` (size 661)
- **Provável função:** padrão idêntico; chama `FUN_100281dd`; sentinela `DAT_100faf04`.
- **Sistema:** indeterminado; tratamento de nó/objeto.

## 6. `0x1002921c` (size 661)
- **Provável função:** padrão idêntico; chama `FUN_10028399`; sentinela `DAT_100faf0c`.
- **Sistema:** indeterminado; tratamento de nó/objeto.

## 7. `0x100296c1` (size 661)
- **Provável função:** padrão idêntico; chama `FUN_1002ad60`; sentinela `DAT_100faf14`.
- **Sistema:** indeterminado; tratamento de nó/objeto.

## 8. `0x10029b66` (size 661)
- **Provável função:** padrão idêntico; chama `FUN_1002adf0`; sentinela `DAT_100faf1c`.
- **Sistema:** indeterminado; tratamento de nó/objeto.

## 9. `0x1002a015` (size 661) — `__fastcall`
- **Provável função:** recebe `param_1` em ECX (salvo em EBP-0x10); `piVar10 = *(EBP+0xc)`; chama `FUN_1002885b`; compara `*piVar10` com `DAT_100faf24`; avança +2.
- **Sistema:** indeterminado; tratamento de nó/objeto (variante fastcall).

## 10. `0x1002bd04` (size 661)
- **Provável função:** padrão idêntico; chama `FUN_1002c8f1`; sentinela `DAT_100faf78`.
- **Sistema:** indeterminado; tratamento de nó/objeto.

## 11. `0x1002a4ca` (size 596) — `__thiscall`
- **Provável função:** método de container (vector-like) sobre `this` (param_1): campos +4/+8/+c; elemento de 0x2c (44) bytes; lógica de crescimento/realloc quando capacidade insuficiente (`param_3` como contagem); itera ponteiros puVar5..puVar8.
- **Sistema:** utilidade (container/alocação dinâmica).

## 12. `0x1002b4d6` (size 455)
- **Provável função:** `int* FUN_1002b4d6(int param_1, int* param_2)`; chama `FUN_1002bc91(&param_1, param_1)`; se `param_1 != DAT_100faf4c`, retorna `*(param_1+0x1c)` após chamar vtable+0x20; caso contrário faz strlen de dados globais (`DAT_100e2a7c`, `DAT_100e2a74`, `DAT_100e2a6c`) e compara hashes via `FUN_10001f29` com `DAT_100d1420` — busca/lookup por nome.
- **Sistema:** utilidade/runtime (lookup de recurso/objeto por string).

## Observação geral
Várias funções (100288d2, 10028d77, 1002921c, 100296c1, 10029b66, 1002a015, 1002bd04, 1002c256) compartilham padrão de handler que compara o primeiro campo de uma estrutura passada via EBP+0xc contra uma sentinela global (DAT_100faefc…DAT_100faf80) e chama uma sub-rotina de preparo; sem strings no digest não é possível atribuir com segurança a rede/GUI/avatar/cena.
