# Relatório de decompilação: `FUN_100cae2d`

## Nome provável
`bbSetEnv` / rotina de cadastro ou atualização de variável de ambiente no formato `"NOME=VALOR"` (**inferência**).  
A função recebe uma string única contendo `=`, mantém uma lista interna de entradas e, opcionalmente, aplica a alteração por meio de um ponteiro de função global.

## Assinatura inferida
```c
uint32_t FUN_100cae2d(wchar_t *entry, int apply_flag);
```

- Retorno: `0` em sucesso; `0xFFFFFFFF` em falha/entrada inválida.
- `entry`: ponteiro para string larga (`wchar_t`, 2 bytes por caractere) no formato `CHAVE=VALOR`.
- `apply_flag`: flag booleano/inteiro. Se diferente de zero, a alteração é aplicada externamente e/ou o estado auxiliar é inicializado (**inferência**).

## Passo a passo

1. Valida `entry`: não pode ser nulo.
2. Procura o caractere `=` (`0x3D`) na string via `FUN_100cbcdd`.
3. Falha se `=` não existir ou estiver na primeira posição (`entry == posição_do_igual`).
4. Define `bVar7 = (caractere após '=' == 0)`, ou seja, verdadeiro quando não há valor após o `=`.
5. Calcula `keyLen = (posição_do_igual - entry) / 2` em unidades `wchar_t`.
6. Garante capacidade da lista global `DAT_100fe830`:
   - Se `DAT_100fe830 == DAT_100fe834`, tenta crescer com `FUN_100cb01c`.
   - Se a lista for nula, trata casos de inicialização dependendo de `apply_flag` e `DAT_100fe828`.
7. Faz lookup da chave na lista via `FUN_100cafc0(entry, keyLen)`.
8. Se não encontrada ou lista vazia:
   - Se `bVar7` for falso, insere `entry` ao final da lista, crescendo o buffer.
   - Se `bVar7` for verdadeiro, não insere.
9. Se encontrada:
   - Se `bVar7` for verdadeiro, remove a entrada da lista, deslocando os demais ponteiros e reduzindo o buffer.
   - Se `bVar7` for falso, sobrescreve a entrada encontrada com `entry`.
10. Se `apply_flag != 0`:
    - Calcula o comprimento da string original com `FUN_1007acf9`.
    - Aloca buffer largo de `comprimento*2 + 4`.
    - Copia a string com `FUN_100cbc50`.
    - Insere terminador nulo na posição `keyLen`, isolando a chave.
    - Chama `DAT_100d108c` com a chave e, condicionalmente, o valor:
      - Se `bVar7` for verdadeiro, passa `0` como segundo argumento.
      - Caso contrário, passa ponteiro para o valor, logo após o `=`.
    - Libera o buffer com `FUN_10079cd3`.
11. Retorna `0` no caminho de sucesso.

## Globais e estruturas

| Símbodo | Tipo inferido | Significado |
|---|---|---|
| `DAT_100fe830` | `wchar_t **` / `int *` | Lista null-terminated de ponteiros para strings de entrada. |
| `DAT_100fe834` | ponteiro limite/capacidade da lista (**inferência**) | Quando igual a `DAT_100fe830`, a lista é considerada cheia. |
| `DAT_100fe828` | `uint32_t *` / slot auxiliar (**inferência**) | Estado auxiliar, possivelmente handle/bloco de ambiente ou arquivo. |
| `DAT_100d108c` | ponteiro de função (**inferência**) | Provável `SetEnvironmentVariableW` ou equivalente: recebe chave e valor, aceitando `NULL` para remoção. |

Offsets observados:

- `iVar1 + 2`: próximo caractere largo após `=`.
- `(int)pvVar5 + iVar2 * 2`: posição do terminador da chave no buffer temporário.
- `(int)pvVar5 + iVar2 * 2 + 2`: início do valor no buffer temporário.

## Chamadas importantes

| Chamada | Papel inferido |
|---|---|
| `FUN_100cbcdd(param_1, 0x3D)` | Busca `=` em string larga. |
| `FUN_100cb01c` | Cresce/realloc a lista global quando cheia. |
| `FUN_100cafc0` | Lookup da chave na lista; retorna índice ou posição negativa para inserção. |
| `FUN_100cbc75` | Inicialização auxiliar quando `apply_flag != 0` e `DAT_100fe828` existe (**inferência**). |
| `FUN_1007a56c` | Realloc genérico da lista. |
| `FUN_10079cd3` | Liberação de memória. |
| `FUN_1007acf9` | Comprimento da string larga. |
| `FUN_100cbc50` | Cópia de string larga. |
| `_malloc` | Alocação de memória. |
| `DAT_100d108c` | Aplicação externa da variável: provável `SetEnvironmentVariableW` (**inferência**). |

## Pseudocódigo limpo

```c
uint32_t set_env_entry(wchar_t *entry, int apply_flag)
{
    wchar_t *eq = find_wchar(entry, L'=');

    if (entry == NULL || eq == NULL || entry == eq)
        return 0xFFFFFFFF;

    int has_no_value = (eq[1] == L'\0');   /* bVar7 */
    size_t key_len = (size_t)(eq - entry); /* em wchar_t */

    /* garante lista global */
    if (g_entries == g_entries_end)
        g_entries = grow_entries(g_entries);

    if (g_entries == NULL) {
        if (apply_flag == 0 || g_aux == NULL) {
            if (has_no_value)
                return 0;

            if (g_aux == NULL) {
                g_aux = calloc(1, 4);
                if (g_aux == NULL)
                    return 0xFFFFFFFF;
                *g_aux = 0;
            }

            g_entries = calloc(1, 4);
            if (g_entries == NULL)
                return 0xFFFFFFFF;
            *g_entries = 0;
        } else {
            if (init_aux() != 0)   /* inferência */
                return 0xFFFFFFFF;
        }
    }

    int index = find_key(g_entries, key_len, entry);

    if (index < 0 || *g_entries == 0) {
        if (!has_no_value) {
            if (index < 0)
                index = -index;

            g_entries = realloc_entries(g_entries, index * 4 + 8);
            if (g_entries == NULL)
                return 0xFFFFFFFF;

            g_entries[index]     = (int)entry;
            g_entries[index + 1] = 0;
        }
    } else {
        if (has_no_value) {
            wchar_t **p = &g_entries[index];

            free_string((void *)g_entries[index]);

            for (; *p != 0; p++) {
                index++;
                *p = *(p + 1);
            }

            g_entries = realloc_entries(g_entries, index * 4);
            if (g_entries != NULL)
                g_entries_global = g_entries;
        } else {
            g_entries[index] = (int)entry;
        }

        if (apply_flag != 0) {
            size_t total_len = wcslen(entry);
            void *buffer = malloc(total_len * 2 + 4);

            if (buffer != NULL) {
                wstrcpy(buffer, entry);
                ((wchar_t *)buffer)[key_len] = L'\0';

                void *value_ptr = has_no_value
                    ? NULL
                    : (void *)((char *)buffer + key_len * 2 + 2);

                g_set_env_fn(buffer, value_ptr); /* inferência */

                free_string(buffer);
            }
        }
    }

    return 0;
}
```