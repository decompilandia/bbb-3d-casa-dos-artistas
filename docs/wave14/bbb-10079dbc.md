# Relatório de `FUN_10079dbc`

## Nome provável
`_setlocale` / `setlocale` (wrapper da CRT para categorias `LC_*`) — **inferência**.

## Assinatura inferida
```c
char *setlocale(int category, const char *locale);
```
No binário retorna `int`, mas semanticamente é ponteiro para string de locale.

## Parâmetros
- `param_1` (`int`): categoria de locale. **Inferência** (constantes C padrão):
  - `0` = `LC_ALL`
  - `1` = `LC_COLLATE`
  - `2` = `LC_CTYPE`
  - `3` = `LC_MONETARY`
  - `4` = `LC_NUMERIC`
  - `5` = `LC_TIME`
- `param_2` (`char *`): nome do locale a aplicar, ou `NULL` para consultar o locale atual.

## Comportamento resumido
Valida a categoria, entra em seção crítica, aguarda flag de espera, depois:
- se `category == LC_ALL`:
  - `locale == NULL`: retorna string combinada atual;
  - string começando com `LC_`: interpreta formato composto `LC_COLLATE=...;LC_CTYPE=...`;
  - outro valor: normaliza e tenta aplicar a todas as categorias individuais;
- se `category != LC_ALL`:
  - `locale == NULL`: retorna string atual daquela categoria;
  - caso contrário: aplica o locale informado à categoria.

Ao final libera o lock, decrementa contador e retorna ponteiro para string resultante ou `0`.

## Passo a passo
1. Retorna `0` se `param_1 < 0` ou `param_1 > 5`.
2. Chama `FUN_1007ac83(0x13)` (entrada em lock/seção crítica).
3. Incrementa `DAT_1012f934`.
4. Enquanto `DAT_1012f938 != 0`, chama `(*DAT_100d10c4)(1)` (provável `Sleep(1)` — **inferência**).
5. Se `param_1 == 0` (`LC_ALL`):
   - define `local_8 = 1` e `param_1 = 0` (contador de sucessos).
   - Se `param_2 == NULL`: vai para retorno da string combinada.
   - Se `param_2` começa com `LC_`:
     - tokeniza por `=` e `;` (**inferência** dos separadores);
     - para cada token `NOME=valor`, procura o nome na tabela `LC_COLLATE`, `LC_CTYPE`, etc.;
     - chama `FUN_1007a002(categoria, valor)`;
     - incrementa `param_1` se a aplicação for bem-sucedida;
     - se o formato estiver malformado, libera lock e retorna `0`;
     - ao terminar, se houve ao menos um sucesso, retorna string combinada; senão retorna `0`.
   - Caso contrário:
     - chama `FUN_1007a1d6(param_2, local_8c, 0, 0, 0)` para normalizar/validar o locale;
     - se válido, percorre as categorias individuais:
       - ignora a primeira entrada da tabela;
       - se o valor já for igual ao atual ou `FUN_1007a002` tiver sucesso, incrementa `param_1`;
       - se falhar, marca `local_8 = 0`;
     - se houve falha: se houve ao menos um sucesso, retorna string combinada; senão retorna `0`;
     - se não houve falha: retorna string combinada, libera `DAT_100e51dc` com `FUN_10079cd3` e zera `DAT_100e51dc`.
6. Se `param_1 != 0`:
   - Se `param_2 == NULL`: retorna `(&DAT_100e51dc)[param_1 * 3]` (string atual da categoria);
   - Caso contrário: retorna `FUN_1007a002(param_1, param_2)`.
7. Chama `FUN_1007ace4(0x13)` (saída do lock).
8. Decrementa `DAT_1012f934`.
9. Retorna `iVar1`.

## Globais / estruturas (offsets)

| Offset / Símbodo | Uso inferido |
|---|---|
| `DAT_1012f934` | contador de reentrância/bloqueio da rotina |
| `DAT_1012f938` | flag/contador de espera; enquanto diferente de 0, a rotina dorme |
| `DAT_100d10c4` | ponteiro de função chamado com `1` (provável `Sleep`) |
| `DAT_100d25ec` | conjunto/separador usado na busca; provável `"="` (**inferência**) |
| `DAT_100d25e8` | conjunto/separador usado na medição; provável `";"` (**inferência**) |
| `DAT_100e51dc` | base da tabela/estado de locales; entradas de 12 bytes; primeira entrada é pulada no loop de aplicação global |
| `PTR_s_LC_COLLATE_100e51e4` | tabela de nomes de categoria `LC_*` usada no parse composto |
| `local_8c[132]` | buffer local para nome de locale normalizado |
| `local_8` | status/comprimento temporário; em falhas recebe `0` |

Estrutura inferida, stride `12 bytes` (`3 x 4 bytes`):

```c
struct LocaleEntry {
    char *current;   // +0x00: string atual da categoria
    int   reserved;  // +0x04: uso não determinado nesta função
    char *envName;   // +0x08: nome da categoria, ex.: "LC_COLLATE"
};
```

Observação: a função percorre a tabela com `puVar6 += 3` e pula a primeira entrada (`puVar6 == &DAT_100e51dc`).

## Chamadas importantes
- `FUN_1007ac83(0x13)` / `FUN_1007ace4(0x13)`: entrada/saída de seção crítica.
- `(*DAT_100d10c4)(1)`: provável espera/sleep.
- `FUN_1007a11d()`: obtém string combinada de locale atual.
- `FUN_1007a002(cat, name)`: aplica locale a uma categoria.
- `FUN_1007a1d6(input, buf, 0, 0, 0)`: valida/normaliza nome de locale.
- `FUN_10079cd3(ptr)`: libera string anterior (`DAT_100e5