# Relatório de decompilação — `FUN_100fa46b`

## Nome provável
Rotina de transferência de bytes em arquivo/stream (leitura ou escrita de bloco) — **inferência**.  
Não é possível determinar, apenas pelo trecho, se a operação é leitura ou escrita.

## Assinatura observada
```c
int FUN_100fa46b(undefined4 param_1, undefined4 param_2, int param_3)
```

## Parâmetros
- `param_1`: handle/objeto de arquivo ou stream de origem/destino — **inferência**.
- `param_2`: ponteiro para buffer de dados — **inferência**.
- `param_3`: quantidade de bytes a processar.

## Retorno
- `0` se `param_3 == 0`.
- Resultado de `FUN_100fa57a(...) - 2` no caminho principal, quando diferente de `0`.
- `0x7fffffff` em caso de falha no caminho principal.
- Resultado de `FUN_100fa7c5(param_1, param_2, param_3)` no caminho alternativo.

## Passo a passo
1. Se `param_3 == 0`, retorna `0`.
2. Se `DAT_101333a4 != 0`, entra no bloco de sincronização/estado global:
   1. Chama a função indireta `DAT_1010013c` com `&DAT_1016a5b8`.
   2. Salva `DAT_10100138` em `pcVar1`.
   3. Define `bVar4 = (DAT_1016a5b4 == 0)`.
   4. Se `DAT_1016a5b4 != 0`:
      - Chama `DAT_10100138` com `&DAT_1016a5b8`.
      - Chama `FUN_1009de63(0x13)`.
   5. Se `DAT_101333a4` ainda for diferente de `0`:
      - Chama `FUN_100fa57a(DAT_101333a4, 0x1001, param_1, param_3, param_2, param_3, DAT_101333bc)`.
      - Se o retorno for `0`:
        - Restaura o estado conforme `bVar4`.
        - Obtém ponteiro via `FUN_1009dd1d()`.
        - Escreve `0x16` nesse ponteiro.
        - Retorna `0x7fffffff`.
      - Se o retorno for diferente de `0`:
        - Restaura o estado conforme `bVar4`.
        - Retorna `iVar2 - 2`.
   6. Se `DAT_101333a4` for `0` após o ajuste, restaura o estado conforme `bVar4`.
3. Se o caminho principal não for usado, ou após restauração, chama `FUN_100fa7c5(param_1, param_2, param_3)` e retorna seu resultado.

## Globais e estruturas observadas
- `DAT_101333a4`: global que habilita o caminho principal — **inferência**: handle/objeto/instância ativa.
- `DAT_101333bc`: global passada como último argumento para `FUN_100fa57a` — **inferência**: contexto/callback/parâmetro auxiliar.
- `DAT_1010013c`: ponteiro de função usado para entrada em seção crítica/lock — **inferência**.
- `DAT_10100138`: ponteiro de função usado para saída de seção crítica/unlock — **inferência**.
- `DAT_1016a5b8`: estrutura passada às funções de sincronização — **inferência**: seção crítica/mutex.
- `DAT_1016a5b4`: flag/contador associado ao estado de sincronização, localizado 4 bytes antes de `DAT_1016a5b8` — **inferência**.
- `FUN_1009dd1d()`: retorna ponteiro para armazenamento de erro — **inferência**: equivalente a obtenção de `errno`.
- `FUN_1009de63(0x13)` e `FUN_1009dec4(0x13)`: funções de ajuste de estado aninhado, usando código `0x13` — **inferência**.

## Chamadas importantes
- `FUN_100fa57a(DAT_101333a4, 0x1001, param_1, param_3, param_2, param_3, DAT_101333bc)`
- `FUN_100fa7c5(param_1, param_2, param_3)`
- `FUN_1009de63(0x13)`
- `FUN_1009dec4(0x13)`
- `FUN_1009dd1d()`
- Chamadas indiretas via `DAT_1010013c` e `DAT_10100138`

## Pseudocódigo limpo
```c
int FUN_100fa46b(void *param_1, void *param_2, int param_3)
{
    int resultado;
    int estado_aninhado;
    void (*sair_lock)(void *);

    if (param_3 == 0) {
        return 0;
    }

    if (DAT_101333a4 != 0) {
        ((void (*)(void *))DAT_1010013c)(&DAT_1016a5b8);

        sair_lock = (void (*)(void *))DAT_10100138;
        estado_aninhado = (DAT_1016a5b4 == 0);

        if (DAT_1016a5b4 != 0) {
            sair_lock(&DAT_1016a5b8);
            FUN_1009de63(0x13);
        }

        if (DAT_101333a4 != 0) {
            resultado = FUN_100fa57a(
                DAT_101333a4,
                0x1001,
                param_1,
                param_3,
                param_2,
                param_3,
                DAT_101333bc
            );

            if (resultado == 0) {
                if (estado_aninhado) {
                    sair_lock(&DAT_1016a5b8);
                } else {
                    FUN_1009dec4(0x13);
                }

                {
                    undefined4 *erro = (undefined4 *)FUN_1009dd1d();
                    *erro = 0x16;
                }

                return 0x7fffffff;
            }

            if (estado_aninhado) {
                sair_lock(&DAT_1016a5b8);
            } else {
                FUN_1009dec4(0x13);
            }

            return resultado - 2;
        }

        if (estado_aninhado) {
            sair_lock(&DAT_1016a5b8);
        } else {
            FUN_1009dec4(0x13);
        }
    }

    return FUN_100fa7c5(param_1, param_2, param_3);
}
```