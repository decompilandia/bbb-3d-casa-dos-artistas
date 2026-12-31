# Relatório de decompilação — `FUN_1007b9cd`

## Nome provável (inferência)
`AtualizarVérticesAnimadosDeMesh` / rotina de atualização de vértices afetados por animação de malha.

## Assinatura
```c
void FUN_1007b9cd(
    int *param_1,      // objeto/malha alvo
    int param_2,       // estrutura com índice/frame em +8
    undefined4 param_3,// parâmetro repassado/ajustado
    undefined4 param_4,// parâmetro repassado
    int param_5,       // estrutura com limite em +4
    char param_6,      // flag de finalização/alternativa
    undefined4 param_7,// parâmetro repassado para FUN_100760bf
    undefined4 param_8 // parâmetro repassado
);
```

## Parâmetros (inferência)
- `param_1`: objeto principal; deve ter tipo/magic `-0x1f928c9d` e classe `0x19930520` para entrar no caminho especial.
- `param_2`: estrutura cujo campo `+8` fornece `local_14`, usado como índice/frame atual.
- `param_3`: valor contextual; pode ser substituído por `contexto+0x70` no caminho de reatribuição.
- `param_4`: valor repassado para chamadas internas.
- `param_5`: estrutura cujo campo `+4` é o limite superior de `local_14`.
- `param_6`: controla se, ao não haver vértices afetados, chama finalização `FUN_1007c0bf` ou caminho genérico `FUN_1007bb80`.
- `param_7`: usado para obter a lista de blocos/intervalos via `FUN_100760bf`.
- `param_8`: repassado para a atualização recursiva.

## Variáveis locais
- `local_14`: índice/frame obtido de `param_2 + 8`.
- `local_8`: índice inicial/contador retornado por `FUN_100760bf`.
- `local_1c`: limite/quantidade retornado por `FUN_100760bf`.
- `local_10`: contador interno de blocos.
- `local_c`: contador de elementos do array em `param_1[7] + 0xc`.
- `local_18`: flag de byte baixo; inicia com byte baixo zerado e pode virar `1` no caminho de reatribuição.

## Passo a passo
1. Zera o byte baixo de `local_18`, preservando os demais bytes.
2. Lê `local_14 = *(int *)(param_2 + 8)`.
3. Valida `local_14`: deve ser `>= -1` e `< *(int *)(param_5 + 4)`; caso contrário chama `FUN_1007b8dc()`.
4. Se `*param_1 == -0x1f928c9d`:
   - Se `param_1[4] == 3`, `param_1[5] == 0x19930520` e `param_1[7] == 0`:
     - Obtém contexto via `FUN_1007b774()`.
     - Se `contexto + 0x6c == 0`, retorna.
     - Reatribui `param_1 = *(contexto + 0x6c)`.
     - Reatribui `param_3 = *(contexto + 0x70)`.
     - Define `local_18` com byte baixo `1`.
     - Valida `param_1` com `FUN_10084488(param_1, 1)`; se zero, chama `FUN_1007b8dc()`.
     - Se `*param_1 != -0x1f928c9d`, vai para o caminho genérico.
     - Se ainda for o caso especial vazio, chama `FUN_1007b8dc()`.
   - Se `*param_1 == -0x1f928c9d`, `param_1[4] == 3` e `param_1[5] == 0x19930520`:
     - Obtém lista de blocos via `FUN_100760bf(param_5, param_7, local_14, &local_8, &local_1c)`.
     - Itera enquanto `local_8 < local_1c`.
     - Para cada bloco `piVar3` de 5 inteiros:
       - Se `*piVar3 <= local_14 <= piVar3[1]`:
         - `iVar1 = piVar3[4]`.
         - Repete `piVar3[3]` vezes:
           - Obtém array em `*(int **)(param_1[7] + 0xc)`.
           - Para cada elemento desse array:
             - Avança o ponteiro do array.
             - Testa com `FUN_1007bc2a(iVar1, *piVar4, param_1[7])`.
             - Se diferente de zero, chama `FUN_1007bd3b(...)` com os parâmetros e `local_18`, então interrompe para o próximo bloco.
           - Incrementa `iVar1 += 0x10`.
       - Incrementa `local_8` e avança `piVar3 += 5`.
5. Se não entrou no caminho especial ou saiu para `LAB_1007bb55`:
   - Se `param_6 == '\0'`, chama `FUN_1007bb80(param_1, param_2, param_3, param_4, param_5, local_14, param_7, param_8)`.
   - Caso contrário, chama `FUN_1007b87b()`.

## Globais/estruturas e offsets
- `param_2 + 8`: índice/frame atual (`local_14`).
- `param_5 + 4`: limite superior do índice.
- `param_1[0]`: magic/tipo do objeto (`-0x1f928c9d`).
- `param_1[4]`: campo comparado com `3`.
- `param_1[5]`: magic/classe comparada com `0x19930520`.
- `param_1[7]`: ponteiro para estrutura usada em atualização; seu campo `+0xc` aponta para array de inteiros cujo primeiro elemento é a quantidade.
- Contexto de `FUN_1007b774()`:
  - `+0x6c`: ponteiro para objeto substituto.
  - `+0x70`: valor usado para substituir `param_3`.
- Blocos retornados por `FUN_100760bf`: registros de 5 inteiros:
  - `[0]`: limite inferior de frame.
  - `[1]`: limite superior de frame.
  - `[3]`: quantidade de iterações.
  - `[4]`: valor base incrementado de `0x10`.
- `iVar1 += 0x10`: passo de 16 bytes/unidades entre iterações.

## Chamadas importantes
- `FUN_1007b8dc()`: erro/validação.
- `FUN_1007b774()`: obtém contexto global/atual.
- `FUN_10084488(param_1, 1)`: valida/obtém objeto.
- `FUN_100760bf(...)`: obtém blocos/intervalos de atualização.
- `FUN_1007bc2a(...)`: testa se o elemento deve ser atualizado.
- `FUN_1007bd3b(...)`: atualização recursiva/efetiva.
- `FUN_1007c0bf(param_1, 1)`: finalização quando não há elementos afetados e `param_6 != 0`.
- `FUN_1007bb80(...)`: caminho genérico de atualização.
- `FUN_1007b87b()`: caminho alternativo/final.

## Pseudocódigo limpo
```c
void FUN_1007b9cd(int *obj, int p2, u32 p3, u32 p4, int p5,
                  char p6, u32 p7, u32 p8)
{
    u32 flag = 0;                 // byte baixo zerado
    int frame = *(int *)(p2 + 8);

    if (frame < -1 || *(int *)(p5 + 4) <= frame)
        erro();

    if (*obj == -0x1f928c9d) {
        if (obj[4] == 3 && obj[5] == 0x19930520 && obj[7] == 0) {
            ctx = contexto();
            if (*(int *)(ctx + 0x6c) == 0)
                return;

            obj = *(int **)(ctx + 0x6c);
            p3 = *(u32 *)(ctx + 0x70);
            flag = 1;

            if (!validar(obj, 1))
                erro();

            if (*obj != -0x1f928c9d)
                goto caminho_generico;

            if (obj[4] == 3 && obj[5] == 0x19930520 && obj[7] == 0)
                erro();
        }

        if (*obj == -0x1f928c9d && obj[4] == 3 && obj[5] == 0x19930520) {
            int *bloco = obter_blocos(p5, p7, frame, &idx, &limite);

            while (idx < limite) {
                if (bloco[0] <= frame && frame <= bloco[1]) {
                    int base = bloco[4];

                    for (int q = bloco[3]; q > 0; q--) {
                        int **arr = *(int **)(obj[7] + 0xc);

                        for (int n = *arr; n > 0; n--) {
                            arr++;
                            if (testar(base, *arr, obj[7]) != 0) {
                                atualizar(obj, p2, p3, p4, p5, base, *arr,
                                          bloco, p7, p8, flag);
                                goto proximo_bloco;
                            }
                        }
                        base += 0x10;
                    }
                }

            proximo_bloco:
                idx++;
                bloco += 5;
            }

            if (p6 != 0) {
                finalizar(obj, 1);
                return;
            }
            return;
        }
    }

caminho_generico:
    if (p6 == 0) {
        atualizar_generico(obj, p2, p3, p4, p5, frame, p7, p8);
    } else {
        alternativo();
    }
}
```