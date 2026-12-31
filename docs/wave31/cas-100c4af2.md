# Relatório de tradução — `FUN_100c4af2`

## Nome provável (inferência)
`CreateTexture` / alocador de recurso gráfico com frames encadeados. A função parece criar/obter um recurso associado a `param_3`, possivelmente textura com múltiplos frames, retornando um handle final. A identificação exata é inferência.

## Assinatura
```c
uint FUN_100c4af2(uint *param_1, int param_2, int param_3, int param_4, undefined4 param_5);
```

## Parâmetros (inferência)
- `param_1`: ponteiro para handle/id base. Entrada e saída; em modo multi-frame, `param_1[1..]` fornece ids dos frames seguintes.
- `param_2`: quantidade de frames/elementos; validado entre `0` e `15`.
- `param_3`: descritor/owner do recurso; contém flags, limite de contagem, formato e tipo.
- `param_4`: contexto/objeto gráfico usado na criação; se `0`, usa o padrão em `global+0x58`.
- `param_5`: valor repassado a `FUN_100c54a6`, provavelmente flags de lock/uso.

## Retorno
- Handle final do recurso em sucesso.
- `0xffffffff` em erro de inicialização, validação ou criação.
- `0` quando `param_4` é fornecido, mas inválido em `FUN_100d29bd`.

## Passo a passo
1. Obtém um identificador via `FUN_100ce919()`; se igual a `global+0x1c`, zera `DAT_101337d8`.
2. Verifica se o subsistema está inicializado (`global+0x20 != 0`) e se existe dispositivo/objeto gráfico (`global+0xaa8 != 0`); caso contrário, define erro `2` e retorna `-1`.
3. Valida `param_3 != 0`, `param_1 != 0`, `0 <= param_2 <= 15`; caso contrário, define erro `0xe` e retorna `-1`.
4. Lê `*param_1`:
   - se for `0xfffffffd`, usa intervalo `[0, global+0xad4)`;
   - caso contrário, usa intervalo `[uVar1, uVar1+1)`.
5. Se `*param_1 >= 0`, preserva os bits altos em `local_10 = *param_1 & 0xfffff000`.
6. Resolve `param_4`:
   - se `0`, usa `global+0x58`;
   - caso contrário, valida com `FUN_100d29bd`; se inválido, erro `0xe` e retorna `0`;
   - configura `param_4+0x10 = FUN_100cedd0` e `param_4+0x1c = param_4`.
7. Loop de candidatos `uVar1`:
   - se `iVar5 <= uVar1`, retorna `uVar8`;
   - se `param_3+0x11c >= 0`, conta recursos já associados a `param_3`; se o limite for atingido, retorna `-1`;
   - se `param_3+0x168 == 0`:
     - cria o primeiro objeto na lista `global+0xac8`;
     - se a flag `param_3+0x127 & 0x04` estiver ativa e `param_2 > 1`, cria cadeia de frames usando `param_1[1..]`, liga os nós em `objeto+0x64` e marca `objeto+0x68 = 1`;
     - desfaz locks temporários da cadeia;
     - se houver falha na cadeia, descarta o objeto principal;
   - caso contrário:
     - escolhe lista `global+0xabc` ou `global+0xab0` conforme `param_3+0x125 & 0x10`;
     - cria um único objeto;
   - se a criação falhar, define `uVar8 = -1` e tenta o próximo candidato;
   - se criar:
     - `uVar8 = objeto+0x10`;
     - `*param_1 = uVar8`;
     - chama `FUN_100c54a6(uVar8, 1)`;
     - chama o método virtual em `objeto+0x18c(param_4, objeto, param_3)`;
     - se retornar falso, define erro `5` e falha;
     - chama `FUN_100c54a6(*param_1, param_5)`;
     - se `local_10 == 0`, retorna mapeado por `FUN_100c4644(*param_1)`; caso contrário, `*param_1 | local_10`.
8. Incrementa `uVar1` e repete.

## Globais e estruturas (offsets)

### Contexto global apontado por `PTR_DAT_1011b8c4`
- `+0x1c`: `int`, comparado com `FUN_100ce919()`.
- `+0x20`: `char`, flag de inicialização.
- `+0x58`: `int`, contexto padrão quando `param_4 == 0`.
- `+0xaa8`: `int`, dispositivo/objeto gráfico obrigatório.
- `+0xab0`: lista usada no caminho B quando `param_3+0x125 & 0x10`.
- `+0xabc`: lista usada no caminho B por padrão.
- `+0xac8`: lista usada no caminho A.
- `+0xad4`: `int`, limite/intervalo usado quando `*param_1 == 0xfffffffd`.

### Erro global
- `DAT_101337d8`: código de status/erro.

### Descritor `param_3`
- `+0x11c`: `int`, limite de contagem; `-1` desativa a verificação.
- `+0x125`: `byte`, flags; bit `0x10` seleciona lista no caminho B.
- `+0x127`: `byte`, flags; bit `0x04` habilita cadeia multi-frame.
- `+0x134`: `int`, repassado a `FUN_100c4716`.
- `+0x168`: `int`; se `0`, usa caminho A, senão caminho B.

### Objeto `param_4`
- `+0x10`: ponteiro de função, configurado para `FUN_100cedd0`.
- `+0x1c`: `int`, configurado para o próprio `param_4`.
- `+0x18c`: método virtual chamado como `objeto+0x18c(param_4, recurso, param_3)`.

### Objeto criado
- `+0x10`: `uint`, handle/id do recurso.
- `+0x64` (`100`): `int`, próximo nó da cadeia de frames.
- `+0x68` (`104`): `int`, marcador de frame, definido como `1`.
- `+0x18c`: ponteiro de método virtual.

## Chamadas importantes
- `FUN_100ce919()`: obtém contexto/thread atual.
- `FUN_100d29bd(param_4)`: valida `param_4`.
- `FUN_100c3b19()`: quantidade de itens globais.
- `FUN_100c57d9(i)`: verifica disponibilidade/validade do item `i`.
- `FUN_100c5798(i)`: obtém owner associado ao item `i`.
- `FUN_100c4716(...)`: cria/aloca o recurso em uma lista.
- `FUN_100c558b(handle, 0/1)`: lock/unlock ou ativação temporária de frame.
- `FUN_100c54a6(handle, valor)`: ativação/lock do handle.
- `FUN_100c4644(handle)`: mapeia handle quando não há bits altos preservados.
- `FUN_100cedd0`: callback instalado em `param_4+0x10`.

## Pseudocódigo limpo
```c
uint FUN_100c4af2(uint *param_1, int param_2, int param_3, int param_4, undefined4 param_5)
{
    uint uVar8 = 0xffffffff;
    uint local_10 = 0;
    int ctx = FUN_100ce919();

    if (g_ctx->field_1c == ctx)
        g_error = 0;

    if (!g_ctx->initialized || g_ctx->device == 0) {
        g_error = 2;
        return 0xffffffff;
    }

    if (param_3 == 0 || param_1 == 0 || param_2 < 0 || param_2 > 15) {
        g_error = 0xe;
        return 0xffffffff;
    }

    uint base = *param_1;
    int lo, hi;

    if (base == 0xfffffffd) {
        hi = g_ctx->field_ad4;
        lo = 0;
    } else {
        hi = base + 1;
        lo = base;
    }

    if ((int)base >= 0)
        local_10 = base & 0xfffff000;

    uint uVar1 = lo;

    if (param_4 == 0)
        param_4 = g_ctx->default_context;
    else {
        if (!FUN_100d29bd(param_4)) {
            g_error = 0xe;
            return 0;
        }
        *(code **)(param_4 + 0x10) = FUN_100cedd0;
        *(int *)(param_4 + 0x1c) = param_4;
    }

    while (true) {
        if (hi <= (int)uVar1)
            return uVar8;

        int count = 0;
        if (*(int *)(param_3 + 0x11c) >= 0) {
            /* conta recursos já associados a param_3 */
            if (*(int *)(param_3 + 0x11c) <= count)
                return 0xffffffff;
        }

        int obj = 0;

        if (*(int *)(param_3 + 0x168) == 0) {
            obj = FUN_100c4716(uVar1, &g_ctx->list_ac8, param_3,
                                *(int *)(param_3 + 0x134), -1, 1);

            if (obj != 0 && (*(byte *)(param_3 + 0x127) & 0x04) && param_2 > 1) {
                int ok = 1;
                uint frameIndex = 1;
                int prev = obj;
                uint *p = param_1;

                while ((int)frameIndex < param_2) {
                    int next = FUN_100c4716(p[1], &g_ctx->list_ac8, param_3,
                                            *(int *)(param_3 + 0x134),
                                            *(int *)(prev + 0x10), 0);
                    if (next == 0) {
                        ok = 0;
                        break;
                    }
                    FUN_100c558b(*(int *)(next + 0x10), 1);
                    frameIndex++;
                    *(int *)(prev + 0x64) = next;
                    *(uint *)(next + 0x68) = 1;
                    prev = next;
                    p++;
                }

                for (int node = *(int *)(obj + 0x64); node != 0; node = *(int *)(node + 0x64))
                    FUN_100c558b(*(int *)(node + 0x10), 0);

                if (!ok)
                    obj = 0;
            }
        } else {
            void *list = (*(byte *)(param_3 + 0x125) & 0x10)
                             ? &g_ctx->list_ab0
                             : &g_ctx->list_abc;

            obj = FUN_100c4716(uVar1, list, param_3,
                                *(int *)(param_3 + 0x134), -1, 1);
        }

        if (obj == 0) {
            uVar8 = 0xffffffff;
        } else {
            uVar8 = *(uint *)(obj + 0x10);
            *param_1 = uVar8;

            FUN_100c54a6(uVar8, 1);

            char ok = (*(code **)(obj + 0x18c))(param_4, obj, param_3);
            if (!ok) {
                g_error = 5;
                uVar8 = 0xffffffff;
            } else {
                if (!FUN_100c54a6(*param_1, param_5))
                    uVar8 = 0xffffffff;
                else if (local_10 == 0)
                    uVar8 = FUN_100c4644(*param_1);
                else
                    uVar8 = *param_1 | local_10;
            }
        }

        uVar1++;
    }
}
```