# Relatório de `FUN_100daf3f`

## Nome provável
Rotina de leitura/processamento de blocos (chunks) de um recurso/arquivo associado a um contexto, com tentativas de recuperação/reposicionamento.  
*(inferência: o nome exato não aparece no decompilado; a função parece orquestrar leitura em blocos, estado do contexto e limpeza em erro.)*

## Assinatura observada
```c
int FUN_100daf3f(
    int param_1,              // contexto/objeto principal
    undefined4 param_2,       // provável handle/destino de saída
    undefined4 param_3,       // provável handle/origem de entrada
    undefined4 *param_4,      // saída opcional de valor do contexto
    undefined1 *param_5       // buffer/ponteiro opcional; se NULL, usa buffer local
);
```

## Parâmetros
- `param_1`: ponteiro para estrutura/contexto principal.
- `param_2`: handle ou objeto de saída usado nas chamadas de inicialização/processamento.
- `param_3`: handle ou objeto de entrada usado nas chamadas de inicialização/processamento.
- `param_4`: ponteiro opcional para receber `*(param_1 + 0x1c0)`.
- `param_5`: buffer/ponteiro opcional; se for `NULL`, a função cria/usu um buffer local de 16 bytes.

## Passo a passo
1. Salva `param_1` em `iVar1`.
2. Se `param_5 == NULL`:
   - chama `FUN_100db063(param_1, local_14, 0x2134, 0)`;
   - se o resultado for `-0x80`, retorna `-0x80`;
   - se o resultado for negativo e couber em 32 bits, retorna `-0x84`;
   - define `param_5 = local_14`.
3. Calcula `uVar2 = FUN_100ef795(param_5)`.
4. Chama `FUN_100efeb7(param_1 + 0x70, uVar2)`.
5. Se `param_4 != NULL`, copia `*(param_1 + 0x1c0)` para `*param_4`.
6. Define `*(param_1 + 0x58) = 3`.
7. Inicializa `param_2` com `FUN_100f00ba(param_2)`.
8. Inicializa `param_3` com `FUN_100f0004(param_3)`.
9. Zera contador `param_1 = 0`.
10. Rótulo externo `LAB_100dafcd`:
    - chama `FUN_100efb78(iVar1 + 0x70, param_5)`;
    - se contador `< 3`, entra em laço:
      - lê próximo bloco em `local_34` via `FUN_100efed1(iVar1 + 0x70, local_34)`;
      - se resultado `0`, interrompe o laço;
      - se resultado `-1`, vai para tratamento de erro `-0x85`;
      - processa o bloco com `FUN_100f0251(param_2, param_3, local_34)`;
      - se esse processamento retornar diferente de `0`, vai para limpeza/erro retornando esse valor;
      - incrementa contador;
      - repete enquanto contador `< 3`.
    - se, após o laço, contador `< 3`, vai para rotina de reposicionamento/releitura.
11. Se contador chegou a `3`, retorna `0`.
12. Rotina de reposicionamento:
    - chama `FUN_100db063(iVar1, param_5, 0x2134, 0)`;
    - se `extraout_EDX < 0`, trata erro `-0x85`, limpa `param_2` e `param_3`, define estado `2` e retorna `-0x85`;
    - caso contrário, volta para `LAB_100dafcd`.

## Globais/estruturas e offsets observados
- `param_1 + 0x58`: campo de estado; recebe `3` no início e `2` em erro.
- `param_1 + 0x70`: subestrutura/contexto auxiliar passado para várias rotinas de leitura/processamento.
- `param_1 + 0x1c0`: valor copiado para `*param_4`, se `param_4` for válido.
- `local_14[16]`: buffer temporário usado quando `param_5 == NULL`.
- `local_34[32]`: buffer de bloco/chunk lido por `FUN_100efed1`.
- Constante `0x2134`: parâmetro fixo passado a `FUN_100db063`.
- Limite de tentativas: `3`.
- Códigos de erro observados: `-0x80`, `-0x84`, `-0x85`.

## Chamadas importantes
- `FUN_100db063`: provável abertura/posicionamento/releitura associada ao contexto e ao buffer; seu resultado/`EDX` controla erros e repetição. *(inferência)*
- `FUN_100ef795`: provável cálculo de hash/tamanho/identificador a partir de `param_5`.
- `FUN_100efeb7`: associa o valor calculado ao contexto em `param_1 + 0x70`.
- `FUN_100f00ba`: inicialização de `param_2`.
- `FUN_100f0004`: inicialização de `param_3`.
- `FUN_100efb78`: provável preparação/reinício do processamento de blocos.
- `FUN_100efed1`: leitura do próximo bloco em buffer de 32 bytes; retorna `0`, `-1` ou outro valor.
- `FUN_100f0251`: processamento de um bloco lido; retorno diferente de zero indica erro.
- `FUN_100f00e7`: limpeza de `param_2` em erro.
- `FUN_100f0015`: limpeza de `param_3` em erro.

## Pseudocódigo limpo
```c
int FUN_100daf3f(ctx, out_handle, in_handle, out_value, buffer)
{
    ctx_saved = ctx;

    if (buffer == NULL) {
        result = FUN_100db063(ctx, local_14, 0x2134, 0);
        if (result == -0x80)
            return -0x80;
        if (result < 0x100000000LL && result < 0)
            return -0x84;
        buffer = local_14;
    }

    id = FUN_100ef795(buffer);
    FUN_100efeb7(ctx + 0x70, id);

    if (out_value != NULL)
        *out_value = ctx[0x1c0];

    ctx[0x58] = 3;

    FUN_100f00ba(out_handle);
    FUN_100f0004(in_handle);

    retry_count = 0;

outer:
    FUN_100efb78(ctx_saved + 0x70, buffer);

    if (retry_count < 3) {
        do {
            r = FUN_100efed1(ctx_saved + 0x70, local_34);
            if (r == 0)
                break;
            if (r == -1)
                goto error_85;

            r = FUN_100f0251(out_handle, in_handle, local_34);
            if (r != 0)
                goto cleanup_error;

            retry_count++;
        } while (retry_count < 3);

        if (retry_count < 3)
            goto reposition;
    }

    return 0;

reposition:
    FUN_100db063(ctx_saved, buffer, 0x2134, 0);
    if (extraout_EDX < 0) {
error_85:
        r = -0x85;
cleanup_error:
        FUN_100f00e7(out_handle);
        FUN_100f0015(in_handle);
        ctx_saved[0x58] = 2;
        return r;
    }
    goto outer;
}
```