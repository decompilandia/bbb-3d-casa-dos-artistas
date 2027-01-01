# Relatório de tradução — `FUN_100c2da7`

## Nome provável (inferência)
`registrar_no_lista_mem` / inserção de nó em lista encadeada do gerenciador de memória (contexto JPEG/libjpeg). A função valida um parâmetro, aloca um nó de 120 bytes e o insere na cabeça de uma lista.

## Parâmetros
| Parâmetro | Tipo | Uso observado |
|---|---|---|
| `param_1` | `int *` | Ponteiro para estrutura de contexto (provável `cinfo` JPEG): `param_1[0]` = gerenciador de erros, `param_1[1]` = objeto base que contém a lista em `+0x48`. |
| `param_2` | `int` | Valor validado: se `!= 1`, dispara erro `0xe` (código de erro libjpeg, inferência). |
| `param_3` | `undefined1` (byte) | Armazenado no nó em offset `+32`. |
| `param_4` | `undefined4` | Armazenado no nó em offset `+8`. |
| `param_5` | `undefined4` | Armazenado no nó em offset `+4`. |
| `param_6` | `undefined4` | Armazenado no nó em offset `+12`. |

## Passo a passo
1. `iVar1 = param_1[1]` (objeto base que hospeda a lista).
2. Se `param_2 != 1`: configura erro no gerenciador de erros (`*param_1`): `msg_code = 0xe` em `*param_1 + 0x14`, `msg_parm = param_2` em `*param_1 + 0x18`, e chama `error_exit(param_1)` via vtable `**(code **)*param_1`. (Não retorna normalmente.)
3. Aloca nó de `0x78` (120) bytes via `FUN_100c2a5f(param_1, param_2, 0x78)`.
4. Inicializa o nó:
   - `+0` = 0
   - `+4` = `param_5`
   - `+8` = `param_4`
   - `+12` = `param_6`
   - `+0x22` (byte) = 0
   - `+32` (byte) = `param_3`
5. `+36` = valor antigo da cabeça da lista (`*(iVar1 + 0x48)`).
6. Atualiza cabeça: `*(iVar1 + 0x48) = puVar2` (inserção no início).

## Globais / estruturas (offsets)
- `param_1 + 0` (int): ponteiro para gerenciador de erros (`err`). Campos usados: `+0x14` (`msg_code`), `+0x18` (`msg_parm`), vtable em `*err` (índice 0 = `error_exit`).
- `param_1 + 4` (int): ponteiro para objeto base (`iVar1`).
- `iVar1 + 0x48`: cabeça da lista encadeada (ponteiro para nó).
- Nó alocado (120 bytes):
  - `+0`: campo inicializado a 0 (inferência: status/contador).
  - `+4`: `param_5`.
  - `+8`: `param_4`.
  - `+12`: `param_6`.
  - `+0x22`: byte, 0.
  - `+32`: byte, `param_3`.
  - `+36`: ponteiro `next` (nó anterior da cabeça).

## Chamadas importantes
- `FUN_100c2a5f(param_1, param_2, 0x78)`: alocador (retorna bloco de 120 bytes).
- `(**(code **)*param_1)(param_1)`: chamada de erro fatal (`error_exit`) quando `param_2 != 1`.

## Pseudocódigo limpo
```c
void FUN_100c2da7(int *cinfo, int param_2, unsigned char param_3,
                   unsigned int param_4, unsigned int param_5, unsigned int param_6)
{
    void *base = (void *)cinfo[1];          // iVar1

    if (param_2 != 1) {
        // ERREXIT1(cinfo, 0xe, param_2) — inferência
        cinfo[0]->msg_code = 0xe;           // *cinfo + 0x14
        cinfo[0]->msg_parm_i0 = param_2;    // *cinfo + 0x18
        cinfo[0]->error_exit(cinfo);        // não retorna
    }

    Node *node = (Node *)alloc(cinfo, param_2, 0x78); // FUN_100c2a5f

    node->field0   = 0;
    node->field4   = param_5;
    node->field8   = param_4;
    node->field12  = param_6;
    node->byte22   = 0;
    node->byte32   = param_3;
    node->next     = *(Node **)((char *)base + 0x48);

    *(Node **)((char *)base + 0x48) = node; // push front
}
```