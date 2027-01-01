# Relatório de tradução — `FUN_1006e2af`

## Nome provável
`FUN_1006e2af` — rotina interna de transformação/projeção com sinalização de estado/visibilidade (inferência). Não há nome original recuperável do trecho fornecido.

## Assinatura provável (inferência)
```c
undefined4 *FUN_1006e2af(
    undefined4 **out_vec2,   // EBP+0x08
    undefined4  in_x,        // EBP+0x0C
    undefined4  in_y,        // EBP+0x10
    void       *arg_ptr,     // EBP+0x14
    undefined4  val_a,       // EBP+0x1C
    undefined4  val_b,       // EBP+0x20
    uint       *flags        // EBP+0x24
);
```
Observação: o offset `EBP+0x18` não é referenciado diretamente neste trecho; pode ser argumento não usado, parte de estrutura passada por valor ou alinhamento (inferência).

## Parâmetros e papéis inferidos
- `out_vec2` (`EBP+0x08`): ponteiro para estrutura de saída com pelo menos 2 campos `undefined4`.
- `in_x` (`EBP+0x0C`): valor escalar copiado para `out_vec2[0]`.
- `in_y` (`EBP+0x10`): valor escalar copiado para `out_vec2[1]`.
- `arg_ptr` (`EBP+0x14`): ponteiro/objeto testado por `FUN_10071fb3`; se válido, ativa bit 0 de `*flags`.
- `val_a` (`EBP+0x1C`): valor passado a `FUN_1006f969`.
- `val_b` (`EBP+0x20`): valor passado a `FUN_1006f969`.
- `flags` (`EBP+0x24`): ponteiro para `uint` de flags de saída.

## Passo a passo
1. Chama `FUN_1007622c()` — provável inicialização/auxílio de contexto (inferência).
2. Chama `FUN_1006f969(EBP-0x1C, EBP+0x0C, EBP+0x14, val_a, val_b)` para preencher uma estrutura local de 4 dwords em `EBP-0x1C`.
3. Define estado de exceção local `EBP-0x04 = 0`.
4. Chama `FUN_10071fb3(EBP+0x14)`; se retornar não zero, executa `*flags |= 1`.
5. Se o terceiro campo da estrutura local (`EBP-0x14`) for `0`, executa `*flags |= 2`.
6. Caso contrário, chama `FUN_10070b77(EBP-0x1C, 0, DAT_100d2148)` — provável aplicação de matriz/global à estrutura local (inferência).
7. Obtém `out_vec2 = *(EBP+0x08)`.
8. Define estado de exceção local `EBP-0x04 = -1`.
9. Copia `in_x` para `out_vec2[0]` e `in_y` para `out_vec2[1]`.
10. Chama `FUN_10070eea(1)` — provável finalização/liberação associada a SEH (inferência).
11. Restaura `ExceptionList` a partir de `EBP-0x0C`.
12. Retorna `out_vec2`.

## Globais e estruturas
- `DAT_100d2148`: global passada como terceiro argumento a `FUN_10070b77`; provável matriz, vetor ou tabela de transformação (inferência).
- `ExceptionList`: cadeia de tratamento de exceções (SEH), restaurada no epílogo.
- Estrutura local em `EBP-0x1C`: ao menos 4 campos de 4 bytes:
  - `EBP-0x1C`: campo 0
  - `EBP-0x18`: campo 1
  - `EBP-0x14`: campo 2, usado como condição de zero
  - `EBP-0x10`: campo 3
- Estrutura de saída apontada por `EBP+0x08`: ao menos 2 campos `undefined4`.
- `flags` (`EBP+0x24`): `uint *`, com bits:
  - bit 0: `arg_ptr` considerado válido/não nulo pela `FUN_10071fb3` (inferência)
  - bit 1: terceiro campo local igual a zero (inferência)

## Chamadas importantes
- `FUN_1007622c()`: chamada inicial, função auxiliar não identificada (inferência).
- `FUN_1006f969(dest, src, arg_ptr, val_a, val_b)`: preenche estrutura local; provável transformação/cálculo intermediário (inferência).
- `FUN_10071fb3(arg_ptr)`: teste de validade/estado do objeto apontado (inferência).
- `FUN_10070b77(dest_local, 0, DAT_100d2148)`: aplicação de global/matrix à estrutura local quando o campo 2 não é zero (inferência).
- `FUN_10070eea(1)`: finalização associada ao mecanismo de exceção (inferência).

## Pseudocódigo limpo
```c
undefined4 *FUN_1006e2af(
    undefined4 **out_vec2,
    undefined4 in_x,
    undefined4 in_y,
    void *arg_ptr,
    undefined4 val_a,
    undefined4 val_b,
    uint *flags)
{
    undefined4 local_struct[4]; // EBP-0x1C .. EBP-0x10

    FUN_1007622c();

    FUN_1006f969(local_struct, &in_x, arg_ptr, val_a, val_b);

    // estado de exceção = 0
    if (FUN_10071fb3(arg_ptr) != 0) {
        *flags |= 1;
    }

    if (local_struct[2] == 0) {
        *flags |= 2;
    } else {
        FUN_10070b77(local_struct, 0, DAT_100d2148);
    }

    undefined4 *result = *out_vec2;

    // estado de exceção = -1
    result[0] = in_x;
    result[1] = in_y;

    FUN_10070eea(1);
    // restauração de ExceptionList

    return result;
}
```