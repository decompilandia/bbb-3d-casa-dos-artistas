# Relatório de `FUN_1001d6dc`

## Nome provável
`Coleção::ApagarFaixa` / `EraseRange` (inferência).  
A função valida um índice inicial 1-based, limita esse índice ao tamanho da coleção e executa uma operação usando um índice inicial e uma quantidade; o padrão é compatível com remoção/apagamento de uma faixa de elementos, mas a operação exata depende de `FUN_10004069` (inferência).

## Assinatura inferida
```c
int FUN_1001d6dc(void* colecao, int inicio1Based, int quantidade);
```
- `colecao`: ponteiro para objeto/coleção recebido como primeiro parâmetro em `[EBP+8]`.
- `inicio1Based`: inteiro em `[EBP+0xC]`; deve ser maior que 0.
- `quantidade`: inteiro em `[EBP+0x10]`; se negativo, usa valor padrão global.

Observação: pode ser método `__thiscall` com `this` implícito; a decompilação mostra `unaff_EBP`, então a convenção exata é incerta (inferência).

## Passo a passo
1. Chama `FUN_1007622c()`, provável prólogo de tratamento de exceções SEH (inferência).
2. Verifica se `inicio1Based > 0`.
   - Se não, chama `FUN_1001fe83` com a mensagem `"parameter must be greater than 0"` e lança exceção C++ via `__CxxThrowException_8`.
3. Obtém `colecao = *(EBP+8)`.
4. Calcula `indice0 = inicio1Based - 1`.
5. Obtém `tamanho = *(uint*)(colecao + 8)`.
6. Se `tamanho < indice0`, define `indice0 = tamanho`.
7. Se `quantidade < 0`, usa `DAT_100d1420` como quantidade padrão; caso contrário usa `quantidade`.
8. Constrói um objeto temporário no stack:
   - em `EBP-0x2C`, se quantidade veio do padrão global;
   - em `EBP-0x1C`, se quantidade foi informada.
   A chamada é `FUN_10001b2f(buffer, indice0, quantidade)`.
9. Marca estado de exceção `EBP-4 = 1` ou `0`, conforme o ramo.
10. Chama `FUN_10004069(temporario)`, provável execução da operação sobre a coleção (inferência).
11. Restaura estado `EBP-4 = -1`, destruindo o temporário.
12. Chama `FUN_10001fd7(1)`, provável epílogo SEH (inferência).
13. Restaura `ExceptionList` de `EBP-0xC`.
14. Retorna `colecao`.

## Globais e estruturas (offsets)
- `[EBP+8]`: ponteiro para coleção/objeto.
- `[EBP+0xC]`: parâmetro inteiro de início, 1-based; deve ser > 0.
- `[EBP+0x10]`: parâmetro inteiro de quantidade; `< 0` seleciona padrão global.
- `[colecao + 8]`: campo usado como tamanho/contagem da coleção (inferência: `uint`).
- `EBP-0x2C`: buffer local para temporário no ramo padrão.
- `EBP-0x1C`: buffer local para temporário no ramo com quantidade explícita.
- `EBP-4`: estado de destruição/tratamento de exceção.
- `EBP-0xC`: ponteiro salvo de `ExceptionList`.
- `DAT_100d1420`: valor padrão usado quando `quantidade < 0` (inferência: pode ser `npos`/`-1`).
- `0x100e2450`: string `"parameter must be greater than 0"`.
- `DAT_100d5be0`: informação de throw C++ usada por `__CxxThrowException_8`.

## Chamadas importantes
- `FUN_1007622c`: provável prólogo SEH (inferência).
- `FUN_1001fe83`: provável registro/formatação da mensagem de erro (inferência).
- `__CxxThrowException_8`: lança exceção C++.
- `FUN_10001b2f`: constrói temporário em buffer local, recebendo índice e quantidade (inferência).
- `FUN_10004069`: consome o temporário e executa a operação principal (inferência).
- `FUN_10001fd7`: provável epílogo SEH (inferência).

## Pseudocódigo limpo
```c
int FUN_1001d6dc(void* colecao, int inicio1Based, int quantidade)
{
    SEH_Prolog(); // inferência

    if (inicio1Based <= 0) {
        ReportError("parameter must be greater than 0"); // inferência
        throw_cpp_exception(); // inferência
    }

    uint indice0 = (uint)(inicio1Based - 1);
    uint tamanho = ((Colecao*)colecao)->campo_8; // inferência

    if (tamanho < indice0) {
        indice0 = tamanho;
    }

    if (quantidade < 0) {
        quantidade = (int)DAT_100d1420; // padrão, inferência
    }

    {
        Temporario temp; // buffer em EBP-0x2C ou EBP-0x1C
        ConstruirTemporario(&temp, indice0, quantidade); // FUN_10001b2f
        ExecutarOperacao(&temp); // FUN_10004069, inferência
    }

    SEH_Epilog(); // inferência
    return (int)colecao;
}
```