# Relatório de função decompilada

## Nome provável
`FUN_1006a2be` — provavelmente um **construtor/inicializador de objeto** (inferência), possivelmente relacionado a recurso/textura/entidade do Blitz3D, retornando ponteiro para o objeto criado.

## Assinatura inferida
```c
void *FUN_1006a2be(int param_id /* EBP+0x08 */);
```
- Há leitura de um byte em `EBP+0x0B`, mas sua origem não está confirmada (inferência: pode ser parte de argumento/estado da pilha, não necessariamente parâmetro independente).
- O retorno é `extraout_ECX`, tratado como ponteiro para o objeto alocado/inicializado.

## Parâmetros e variáveis relevantes
- `param_id` (`EBP+0x08`): inteiro usado como identificador para busca de string/recurso.
- Byte em `EBP+0x0B`: usado para preencher o primeiro byte de quatro slots do objeto.
- `EBP-0x14`: ponteiro para o objeto criado.
- `EBP-0x10`: ponteiro para string temporária.
- `EBP-0x0C`: valor salvo de `ExceptionList` (SEH).
- `EBP-0x04`: estado de exceção/trylevel, não deve ser interpretado como variável de negócio.

## Passo a passo
1. Chama `FUN_1007622c()`, obtendo em `ECX` (`extraout_ECX`) o ponteiro do novo objeto.
2. Salva esse ponteiro em `EBP-0x14`.
3. Define o byte no offset `0x00` do objeto com o byte lido de `EBP+0x0B`.
4. Chama `FUN_10001fd7(0)`, provavelmente método/rotina de inicialização do objeto atual (`this` em `ECX`).
5. Atualiza estado SEH para `0`.
6. Define o byte no offset `0x10` do objeto com o mesmo byte.
7. Chama novamente `FUN_10001fd7(0)`.
8. Atualiza estado SEH para `1`.
9. Define o byte no offset `0x20` do objeto com o mesmo byte.
10. Chama novamente `FUN_10001fd7(0)`.
11. Atualiza estado SEH para `2`.
12. Define o byte no offset `0x30` do objeto com o mesmo byte.
13. Chama novamente `FUN_10001fd7(0)`.
14. Atualiza estado SEH para `3`.
15. Obtém uma string via `FUN_10079dbc(0, 0)`.
16. Calcula seu tamanho com `_strlen`.
17. Chama `FUN_10002204(ptr, tamanho)`, provavelmente anexa/processa essa string no objeto atual.
18. Se `param_id != 0`, tenta obter outra string via `FUN_10079dbc(0, param_id)`.
19. Se essa segunda busca retornar ponteiro não nulo, usa essa string.
20. Caso contrário, usa a string global padrão `DAT_100e2b70`.
21. Calcula o tamanho da string escolhida.
22. Chama `FUN_10002204(ptr, tamanho)` novamente.
23. Restaura `ExceptionList` a partir de `EBP-0x0C`.
24. Retorna o ponteiro do objeto.

## Globais e estruturas
- `DAT_100e2b70`: string global padrão usada como fallback.
- `ExceptionList`: lista global de tratamento de exceções (SEH).
- Objeto retornado possui ao menos quatro slots de 16 bytes, com primeiro byte acessado em:
  - offset `0x00`
  - offset `0x10`
  - offset `0x20`
  - offset `0x30`
- `EBP-0x04` é usado como estado de exceção, não como campo de negócio.

## Chamadas importantes
- `FUN_1007622c()`: provável alocador/construtor inicial; retorna ponteiro em `ECX`.
- `FUN_10001fd7(0)`: provável método de inicialização/configuração do objeto atual.
- `FUN_10079dbc(0, id)`: provável busca/obtenção de string ou recurso por identificador.
- `_strlen`: cálculo de comprimento de string C.
- `FUN_10002204(ptr, len)`: provável método do objeto atual para anexar/processar string.
- Atribuições a `ExceptionList`: restauração de frame SEH.

## Pseudocódigo limpo
```c
void *FUN_1006a2be(int param_id)
{
    /* ECX = objeto recém-criado */
    Obj *obj = FUN_1007622c();

    obj->slot0[0] = byte_at_EBP_0B;
    FUN_10001fd7(0);          /* this = obj */

    obj->slot1[0] = byte_at_EBP_0B;
    FUN_10001fd7(0);

    obj->slot2[0] = byte_at_EBP_0B;
    FUN_10001fd7(0);

    obj->slot3[0] = byte_at_EBP_0B;
    FUN_10001fd7(0);

    char *s1 = (char *)FUN_10079dbc(0, 0);
    FUN_10002204(s1, strlen(s1));   /* this = obj */

    char *s2 = NULL;
    if (param_id != 0) {
        s2 = (char *)FUN_10079dbc(0, param_id);
    }
    if (s2 == NULL) {
        s2 = (char *)&DAT_100e2b70;
    }

    FUN_10002204(s2, strlen(s2));   /* this = obj */

    /* restauração SEH omitida no pseudocódigo de negócio */
    return obj;
}
```