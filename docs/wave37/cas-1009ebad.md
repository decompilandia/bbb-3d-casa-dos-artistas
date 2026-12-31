# Relatório de `FUN_1009ebad`

## Nome provável
`AtualizarAnimação` / `ApplyAnimationKeys` (inferência), rotina de aplicação de animação a um objeto animável.

## Parâmetros
- `param_1`: `int *` — objeto/cabeçalho animável; pode ser substituído por um objeto obtido do contexto.
- `param_2`: `int *` — estrutura de estado/frame; campo `+8` é o índice de frame usado (`local_14`).
- `param_3`: `undefined4` — valor auxiliar; pode ser sobrescrito por `contexto+0x70`.
- `param_4`: `undefined4` — valor auxiliar repassado às rotinas de aplicação.
- `param_5`: `int *` — estrutura de animação/sequência; campo `+4` é o limite/quantidade validado.
- `param_6`: `char` — flag de finalização/commit; se não zero, chama finalizador ao terminar.
- `param_7`: `undefined4` — parâmetro de seleção de faixa/canal repassado à obtenção da lista.
- `param_8`: `undefined4` — valor auxiliar repassado às rotinas de aplicação.

## Passo a passo
1. Limpa o byte baixo de `local_18` (flag inicial `0`).
2. Lê `local_14 = *(param_2 + 8)`.
3. Valida `local_14`: deve ser `>= -1` e `< *(param_5 + 4)`; caso contrário chama `FUN_1009eabc` (inferência: erro/validação).
4. Se `*param_1 == 0xE06D7363` (magic de objeto):
   - Se o objeto estiver no estado especial (`param_1[4] == 3`, `param_1[5] == 0x19930520`, `param_1[7] == 0`):
     - Obtém contexto via `FUN_1009e954`.
     - Se `contexto+0x6c == 0`, retorna.
     - Redireciona `param_1 = *(contexto+0x6c)`.
     - Define `param_3 = *(contexto+0x70)`.
     - Marca `local_18` com byte baixo `1`.
     - Chama `FUN_100a76a8(param_1, 1)`; se retornar `0`, chama `FUN_1009eabc`.
     - Se o objeto redirecionado não for do magic esperado, vai para o fallback.
     - Se ainda estiver no estado especial, chama `FUN_1009eabc`.
   - Se o objeto for do tipo animável (`*param_1 == magic`, `param_1[4] == 3`, `param_1[5] == 0x19930520`):
     - Obtém lista de registros via `FUN_100998ff(param_5, param_7, local_14, &local_8, &local_1c)`.
     - Itera registros (stride de 5 `int`s) enquanto `local_8 < local_1c`.
     - Para cada registro, se `local_14` estiver entre `registro[0]` e `registro[1]`:
       - `iVar1 = registro[4]` (base de dados de chaves).
       - Repete `registro[3]` vezes:
         - Obtém lista em `*(param_1[7] + 0xc)`; o primeiro `int` é a contagem.
         - Para cada elemento dessa lista:
           - Testa aplicabilidade com `FUN_1009ee0a(iVar1, elemento, param_1[7])`.
           - Se retornar não zero, chama `FUN_1009ef1b(...)` para aplicar a chave e passa para o próximo registro.
         - Avança `iVar1 += 0x10`.
     - Ao terminar todos os registros:
       - Se `param_6 != 0`, chama `FUN_1009f29f(param_1, 1)` (inferência: finalização).
       - Retorna.
5. Fallback `LAB_1009ed35`:
   - Se `param_6 == 0`, chama `FUN_1009ed60(param_1, param_2, param_3, param_4, param_5, local_14, param_7, param_8)`.
   - Caso contrário, chama `FUN_1009ea5b()`.

## Globais / estruturas (offsets)
- `param_1[0]`: magic/identificador do objeto (`0xE06D7363`).
- `param_1[4]` (offset `+16`): tipo/estado; valor `3` indica caso animável.
- `param_1[5]` (offset `+20`): assinatura/constante `0x19930520`.
- `param_1[7]` (offset `+28`): ponteiro para subestrutura; `+0xc` contém lista de elementos (primeiro `int` = contagem).
- `param_2 + 8`: índice de frame (`local_14`).
- `param_5 + 4`: limite/quantidade validado contra `local_14`.
- Contexto de `FUN_1009e954`:
  - `+0x6c`: ponteiro para objeto redirecionado.
  - `+0x70`: valor usado para sobrescrever `param_3`.
- Registros retornados por `FUN_100998ff`: stride de 5 `int`s:
  - `[0]`: limite inferior de frame.
  - `[1]`: limite superior de frame.
  - `[3]`: quantidade de iterações/chaves.
  - `[4]`: base de dados de chaves.
- Dados de chave: stride de `0x10` bytes a partir de `registro[4]`.
- `local_18`: flag de byte baixo; `0` normal, `1` quando houve redirecionamento por contexto.

## Chamadas importantes
- `FUN_1009eabc`: validação/erro (inferência).
- `FUN_1009e954`: obtém contexto atual (inferência).
- `FUN_100a76a8`: valida/obtém objeto (inferência).
- `FUN_100998ff`: obtém lista de registros de animação para o frame (inferência).
- `FUN_1009ee0a`: testa se a chave se aplica a um elemento (inferência).
- `FUN_1009ef1b`: aplica a chave de animação (inferência).
- `FUN_1009f29f`: finaliza/atualiza após aplicação (inferência).
- `FUN_1009ed60`: caminho alternativo sem animação especial (inferência).
- `FUN_1009ea5b`: caminho de erro/sem operação (inferência).

## Pseudocódigo limpo
```c
void FUN_1009ebad(int *param_1, int param_2, undefined4 param_3, undefined4 param_4,
                  int param_5, char param_6, undefined4 param_7, undefined4 param_8)
{
    uint flag = 0;                 // local_18, byte baixo
    int frame = *(int *)(param_2 + 8); // local_14

    if (frame < -1 || *(int *)(param_5 + 4) <= frame) {
        FUN_1009eabc();
    }

    if (*param_1 == 0xE06D7363) {
        // Estado especial: redireciona via contexto
        if (param_1[4] == 3 && param_1[5] == 0x19930520 && param_1[7] == 0) {
            int *ctx = FUN_1009e954();
            if (*(int *)(ctx + 0x6c) == 0) return;

            ctx = FUN_1009e954();
            param_1 = *(int **)(ctx + 0x6c);

            ctx = FUN_1009e954();
            param_3 = *(undefined4 *)(ctx + 0x70);

            flag = 1;

            if (FUN_100a76a8(param_1, 1) == 0) {
                FUN_1009eabc();
            }
            if (*param_1 != 0xE06D7363) goto fallback;
            if (param_1[4] == 3 && param_1[5] == 0x19930520 && param_1[7] == 0) {
                FUN_1009eabc();
            }
        }

        // Objeto animável
        if (*param_1 == 0xE06D7363 && param_1[4] == 3 && param_1[5] == 0x19930520) {
            uint idx = 0;
            uint limit = 0;
            int *rec = FUN_100998ff(param_5, param_7, frame, &idx, &limit);

            while (idx < limit) {
                if (rec[0] <= frame && frame <= rec[1]) {
                    int base = rec[4];

                    for (int count = rec[3]; count > 0; count--) {
                        int *list = *(int **)(param_1[7] + 0xc);
                        int n = *list;

                        for (; n > 0; n--) {
                            list++;
                            int ok = FUN_1009ee0a(base, *list, param_1[7]);
                            if (ok != 0) {
                                FUN_1009ef1b(param_1, param_2, param_3, param_4,
                                              param_5, base, *list, rec,
                                              param_7, param_8, flag);
                                goto next_record;
                            }
                        }
                        base += 0x10;
                    }
                }

            next_record:
                idx++;
                rec += 5;
            }

            if (param_6 != 0) {
                FUN_1009f29f(param_1, 1);
            }
            return;
        }
    }

fallback:
    if (param_6 == 0) {
        FUN_1009ed60(param_1, param_2, param_3, param_4, param_5, frame, param_7, param_8);
    } else {
        FUN_1009ea5b();
    }
}
```