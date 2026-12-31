# Relatório de tradução — `FUN_100c4dae`

## Nome provável
`RenderEntity` / `DrawEntity` — **inferência**, com base no padrão de receber uma entidade (`param_2`), consultar flags em `+0x124`, obter um recurso/brush em `+0x120` e delegar para outra rotina de desenho.

## Assinatura observada
```c
void FUN_100c4dae(undefined4 param_1, int param_2, undefined4 param_3, undefined4 param_4)
```

## Parâmetros
- `param_1` (`undefined4`): contexto/objeto inicial; armazenado em `local_44`. Tipo exato não determinável pelo decompilado — **inferência**.
- `param_2` (`int`): ponteiro para estrutura de entidade/objeto renderizável. Se for `0`, ativa caminho especial.
- `param_3` (`undefined4`): parâmetro repassado para `FUN_100c4af2`; significado não determinável — **inferência**.
- `param_4` (`undefined4`): parâmetro repassado para `FUN_100c4af2`; significado não determinável — **inferência**.

## Comportamento passo a passo
1. Inicializa `uVar1 = 1`.
2. Inicializa um bloco de 16 variáveis locais (`local_44` até `local_8`) com `-1` (`0xffffffff`), exceto `local_44`, que será sobrescrita no caminho com entidade.
3. Se `param_2 == 0`:
   - Define a global `DAT_101337d8 = 0xe` (`14`).
   - Retorna sem chamar a rotina de desenho.
4. Caso contrário:
   - Define `local_44 = param_1`.
   - Lê flags em `*(uint *)(param_2 + 0x124)`.
   - Se `(flags & 0x81000) == 0` **e** `(flags & 0x4000000) != 0`:
     - Define `uVar1 = *(undefined4 *)(param_2 + 0x120)`.
   - Chama `FUN_100c4af2(&local_44, uVar1, param_2, param_3, param_4)`.
5. Retorna.

## Globais e estruturas (offsets)
- `DAT_101337d8`: global definida como `0xe` quando `param_2 == 0` — **inferência**: pode ser modo de renderização/estado global.
- `param_2 + 0x120`: campo lido como ponteiro/identificador de recurso, possivelmente brush/material da entidade — **inferência**.
- `param_2 + 0x124`: campo de flags da entidade — **inferência**.
  - Máscara `0x81000`: condição de bloqueio/estado que impede uso do recurso em `+0x120` — **inferência**.
  - Máscara `0x4000000`: indica presença/validade do recurso em `+0x120` — **inferência**.

## Chamadas importantes
- `FUN_100c4af2(&local_44, uVar1, param_2, param_3, param_4)`: rotina principal de desenho/processamento, recebendo o bloco local inicializado, o recurso/brush ou valor padrão `1`, a entidade e dois parâmetros adicionais.

## Pseudocódigo limpo
```c
void FUN_100c4dae(undefined4 param_1, int param_2, undefined4 param_3, undefined4 param_4)
{
    undefined4 recurso = 1;
    undefined4 bloco[16];

    for (int i = 0; i < 16; i++) {
        bloco[i] = 0xffffffff;
    }

    if (param_2 == 0) {
        DAT_101337d8 = 0xe;
        return;
    }

    bloco[0] = param_1;

    uint flags = *(uint *)(param_2 + 0x124);

    if ((flags & 0x81000) == 0 && (flags & 0x4000000) != 0) {
        recurso = *(undefined4 *)(param_2 + 0x120);
    }

    FUN_100c4af2(bloco, recurso, param_2, param_3, param_4);
}
```