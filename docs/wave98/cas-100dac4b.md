# Relatório de tradução — `FUN_100dac4b`

## Nome provável
Função interna de verificação/consulta de colisão associada a uma entidade/objeto (inferência). Pode corresponder a uma rotina do tipo `EntityCollided`/`CheckCollision` do runtime Blitz3D, mas o nome exato não é recuperável do código fornecido.

## Assinatura observada
```c
bool FUN_100dac4b(
    int param_1,
    undefined4 param_2,
    undefined4 param_3,
    undefined4 param_4,
    int *param_5
);
```

## Parâmetros
- `param_1`: ponteiro para entidade/objeto principal (inferência).
- `param_2`: parâmetro não utilizado no código visível; pode ser reservado, tipo ou contexto (inferência).
- `param_3`: valor repassado à rotina de colisão `FUN_100de100` (inferência: vetor/parâmetro de consulta).
- `param_4`: valor repassado à rotina de colisão `FUN_100de100` (inferência: vetor/parâmetro de consulta).
- `param_5`: ponteiro de saída para resultado/contador de colisão (inferência).

## Passo a passo
1. Obtém `puVar1` a partir de `param_1 + 0x30`, depois `+ 0x164`. Esse ponteiro representa um estado/estrutura de colisão associada à entidade (inferência).
2. Testa se o bit 4 do byte em `puVar1 + 40` (`puVar1[10]`) está desligado **ou** se `puVar1[0xc] < puVar1[0xb]`.
3. Se a condição acima for verdadeira:
   1. Chama `FUN_100de100(puVar1, 0, param_3, param_4, param_5)`, que executa a verificação principal de colisão e escreve em `*param_5` (inferência).
   2. Lê `uVar2 = *(uint *)*puVar1`, ou seja, flags do objeto apontado por `puVar1[0]`.
   3. Se o bit 2 de `uVar2` estiver desligado (`(uVar2 & 2) == 0`):
      - Chama `FUN_100db820(puVar1[9])`.
      - Se o retorno não for `-1` nem `-0x83` (`-131`), armazena `retorno >> 10` em `param_1 + 0x2e0`.
      - Define `puVar1[0xd] = 3`.
      - Retorna `*param_5 != 0`.
   4. Se o bit 2 estiver ligado, mas os bits `0x44` estiverem desligados:
      - Define `puVar1[0xd] = 2`.
      - Retorna `true`.
   5. Se os bits `0x44` estiverem ligados:
      - Se o bit 4 de `uVar2` estiver ligado, define `puVar1[0xd] = 4`.
      - Define `*param_5 = 0`.
      - Retorna `false`.
4. Se a condição inicial for falsa:
   - Define `puVar1[0xd] = 3`.
   - Define `*param_5 = 0`.
   - Retorna `false`.

## Globais / estruturas e offsets
- `param_1 + 0x30`: ponteiro para estrutura intermediária (inferência).
- Estrutura intermediária `+ 0x164`: ponteiro para `puVar1`, estado/estrutura de colisão (inferência).
- `puVar1 + 0` (`puVar1[0]`): ponteiro para objeto cujo primeiro dword contém flags (inferência).
- `puVar1 + 36` (`puVar1[9]`): argumento passado a `FUN_100db820` (inferência: handle/índice/superfície).
- `puVar1 + 40` (`puVar1[10]`, lido como byte): flags/status; bit 4 é testado.
- `puVar1 + 44` (`puVar1[0xb]`): contador/limite usado na comparação (inferência).
- `puVar1 + 48` (`puVar1[0xc]`): contador/limite usado na comparação (inferência).
- `puVar1 + 52` (`puVar1[0xd]`): estado da colisão; recebe valores `2`, `3` ou `4`.
- `param_1 + 0x2e0`: recebe `iVar3 >> 10` quando a consulta auxiliar é válida (inferência: índice de superfície/colisão).
- Flags lidas em `*puVar1`: bits `2`, `4` e `0x40` (`0x44`) controlam ramos de retorno/estado.

## Chamadas importantes
- `FUN_100de100(puVar1, 0, param_3, param_4, param_5)`: rotina principal de colisão; provavelmente executa o teste e preenche `*param_5` (inferência).
- `FUN_100db820(puVar1[9])`: consulta/resolve um handle ou índice associado à colisão; retorna `-1` ou `-0x83` em casos de falha/ausência (inferência).

## Pseudocódigo limpo
```c
bool FUN_100dac4b(int entity, undefined4 unused, undefined4 arg3, undefined4 arg4, int *outResult)
{
    CollisionState *cs = *(CollisionState **)(*(int *)(entity + 0x30) + 0x164);

    if (((cs->flags_byte_at_40 & 4) == 0) || ((int)cs->field_48 < (int)cs->field_44)) {
        FUN_100de100(cs, 0, arg3, arg4, outResult);

        uint flags = *(uint *)cs->object_ptr;

        if ((flags & 2) == 0) {
            int r = FUN_100db820(cs->field_36);
            if (r != -1 && r != -0x83) {
                *(int *)(entity + 0x2e0) = r >> 10;
            }
            cs->state = 3;
            return *outResult != 0;
        }

        if ((flags & 0x44) == 0) {
            cs->state = 2;
            return true;
        }

        if ((flags & 4) != 0) {
            cs->state = 4;
        }
        *outResult = 0;
        return false;
    } else {
        cs->state = 3;
        *outResult = 0;
        return false;
    }
}
```