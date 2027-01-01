# Relatório de tradução — `FUN_100c5ee2`

## Nome provável
`CreateSprite` / rotina interna de criação de sprite (inferência), possivelmente `bbCreateSprite` ou equivalente no runtime Blitz3D.

## Assinatura observada
```c
int FUN_100c5ee2(
    undefined4 param_1,
    int param_2,
    undefined4 param_3,
    undefined4 param_4,
    undefined4 param_5,
    undefined4 param_6,
    undefined4 param_7,
    undefined4 param_8
);
```

## Parâmetros (inferência)
- `param_1`: provável entidade/world pai ou contexto base passado para `FUN_100c5c0b`.
- `param_2`: provável modo de visualização/controle do sprite; é clamped para `>= 0`; se for `0`, a função retorna sem executar a etapa virtual de atualização/renderização.
- `param_3`: provável parâmetro auxiliar da criação do objeto base, passado junto com `param_1` para `FUN_100c5c0b`.
- `param_4`: atribuído ao campo `+0x128`.
- `param_5`: atribuído ao campo `+0x12c` (`300`).
- `param_6`: atribuído ao campo `+0x130`.
- `param_7`: atribuído ao campo `+0x134`.
- `param_8`: atribuído ao campo `+0x120`, provável textura/recurso associado ao sprite (inferência).

## Passo a passo
1. Chama `FUN_100ce919()` e armazena o resultado em `iVar3`.
2. Se `*(PTR_DAT_1011b8c4 + 0x1c)` for igual a `iVar3`, zera o global `DAT_101337d8`.
3. Cria o objeto base com `FUN_100c5c0b(param_1, param_3)`.
4. Se a criação falhar (`iVar3 == 0`), retorna `0`.
5. Se `param_2 < 0`, ajusta `param_2 = 0`.
6. Preenche campos do objeto:
   - `+0x128 = param_4`
   - `+0x12c = param_5`
   - `+0x130 = param_6`
   - `+0x134 = param_7`
   - `+0x10c = param_2`
   - `+0x114 = param_2`
   - `+0x138 = 0`
   - `+0x13c = 0`
   - `+0x140 = 0`
   - `+0x164 = 0`
   - `+0x120 = param_8`
7. Se `param_2 == 0`, retorna o objeto criado.
8. Chama o método virtual no offset `+0x184` do objeto.
9. Se esse método retornar valor não nulo, retorna o objeto.
10. Caso contrário, chama `FUN_100c6028(iVar3)` para limpeza/liberação.
11. Restaura `DAT_101337d8` para o valor salvo antes da chamada virtual.
12. Retorna `0`.

## Globais e estruturas relevantes
- `PTR_DAT_1011b8c4`: ponteiro para estrutura global do engine; campo `+0x1c` é comparado com o retorno de `FUN_100ce919()`.
- `DAT_101337d8`: global provavelmente relacionada a estado de textura/brush/recurso; é zerada condicionalmente e restaurada após falha.
- Objeto retornado por `FUN_100c5c0b` possui campos nos offsets:
  - `+0x10c`
  - `+0x114`
  - `+0x120`
  - `+0x128`
  - `+0x12c` (`300` decimal)
  - `+0x130`
  - `+0x134`
  - `+0x138`
  - `+0x13c`
  - `+0x140`
  - `+0x164`
  - vtable/método em `+0x184`

## Chamadas importantes
- `FUN_100ce919()`: obtém valor/estado comparado com `PTR_DAT_1011b8c4 + 0x1c`.
- `FUN_100c5c0b(param_1, param_3)`: cria o objeto base.
- Método virtual em `*(objeto + 0x184)`: provável atualização, validação ou preparação do sprite; se falhar, o objeto é descartado.
- `FUN_100c6028(iVar3)`: limpeza/liberação do objeto em caso de falha.

## Pseudocódigo limpo
```c
int CreateSpriteLike(
    void *parentOrContext,
    int viewOrMode,
    void *baseParam,
    float field_128,
    float field_12c,
    float field_130,
    float field_134,
    void *textureOrResource
) {
    int state = FUN_100ce919();

    if (*(int *)(PTR_DAT_1011b8c4 + 0x1c) == state) {
        DAT_101337d8 = 0;
    }

    int obj = FUN_100c5c0b(parentOrContext, baseParam);
    if (obj == 0) {
        return 0;
    }

    if (viewOrMode < 0) {
        viewOrMode = 0;
    }

    *(float *)(obj + 0x128) = field_128;
    *(float *)(obj + 0x12c) = field_12c;
    *(float *)(obj + 0x130) = field_130;
    *(float *)(obj + 0x134) = field_134;

    *(int *)(obj + 0x10c) = viewOrMode;
    *(int *)(obj + 0x114) = viewOrMode;

    *(int *)(obj + 0x138) = 0;
    *(int *)(obj + 0x13c) = 0;
    *(int *)(obj + 0x140) = 0;
    *(int *)(obj + 0x164) = 0;

    *(void **)(obj + 0x120) = textureOrResource;

    if (viewOrMode == 0) {
        return obj;
    }

    int savedGlobal = DAT_101337d8;
    char ok = ((char (*)(int))(*(void **)(obj + 0x184)))(obj);

    if (ok != 0) {
        return obj;
    }

    FUN_100c6028(obj);
    DAT_101337d8 = savedGlobal;
    return 0;
}
```