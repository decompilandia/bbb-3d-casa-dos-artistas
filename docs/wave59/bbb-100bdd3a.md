# Relatório de tradução da função `FUN_100bdd3a`

## Nome provável

`InicializarOuResetarEstadoDeObjeto` (inferência). A função altera vários campos de estado de um objeto e retorna sucesso/estado `1`.

## Parâmetros

- `param_1`: `int *` — ponteiro para a estrutura/objeto principal manipulado pela função.
- Retorno: `undefined4`, cujo byte baixo é `1`; os bytes superiores vêm de `iVar1 >> 8` por artefato de decompilação (inferência: provável booleano/estado de sucesso).

## Passo a passo

1. Define o campo no offset `0x14` do objeto apontado por `*param_1` como `0x66` (`102`).
2. Chama a função ponteiro localizada no offset `+4` de `*param_1`, passando `param_1` e `1`.
3. Se o byte no offset `+0xc` do objeto apontado por `param_1[0x65]` for diferente de zero:
   - Define o campo no offset `0x14` de `*param_1` como `0x3d` (`61`);
   - Chama a função ponteiro localizada no offset `+0` de `*param_1`, passando `param_1`.
4. Executa um laço de `16` iterações (`i = 0..15`):
   - zera o byte em `param_1 + 0xca + i`;
   - define o byte em `param_1 + 0xda + i` como `1`;
   - define o byte em `param_1 + 0xea + i` como `5`.
5. Obtém `iVar1 = param_1[0x65]`, ou seja, o ponteiro armazenado no offset `0x194` de `param_1`.
6. Zera `param_1[0x3f]` (offset `0xfc`).
7. Zera `param_1[10]` (offset `0x28`).
8. Zera o byte no offset `0x10a`.
9. Zera o byte no offset `0x100`.
10. Define os bytes nos offsets `0x101` e `0x102` como `1`.
11. Define o byte no offset `0x103` como `0`.
12. Define a word no offset `0x104` como `1`.
13. Define a word no offset `0x106` como `1`.
14. Define o byte no offset `0x108` como `0`.
15. Define o byte no offset `0x109` como `0`.
16. Define o byte no offset `+0xc` de `iVar1` como `1`.
17. Retorna valor com byte baixo `1`.

## Globais / estruturas e offsets

### Objeto principal (`param_1`)

| Offset | Expressão no código | Tipo observado | Operação |
|---|---|---:|---|
| `0x00` | `*param_1` | ponteiro | objeto/subestrutura referenciado |
| `0x28` | `param_1[10]` | `int` | zerado |
| `0xca` a `0xd9` | `param_1 + 0xca + i` | `byte[16]` | zerado |
| `0xda` a `0xe9` | `param_1 + 0xda + i` | `byte[16]` | definido como `1` |
| `0xea` a `0xf9` | `param_1 + 0xea + i` | `byte[16]` | definido como `5` |
| `0xfc` | `param_1[0x3f]` | `int` | zerado |
| `0x100` | `param_1 + 0x40` | `byte` | zerado |
| `0x101` | `param_1 + 0x101` | `byte` | definido como `1` |
| `0x102` | `param_1 + 0x102` | `byte` | definido como `1` |
| `0x103` | `param_1 + 0x103` | `byte` | zerado |
| `0x104` | `param_1 + 0x41` | `word` | definido como `1` |
| `0x106` | `param_1 + 0x106` | `word` | definido como `1` |
| `0x108` | `param_1 + 0x42` | `byte` | zerado |
| `0x109` | `param_1 + 0x109` | `byte` | zerado |
| `0x10a` | `param_1 + 0x10a` | `byte` | zerado |
| `0x194` | `param_1[0x65]` | ponteiro | objeto relacionado `iVar1` |

### Objeto apontado por `*param_1`

| Offset | Expressão no código | Tipo observado | Operação |
|---|---|---:|---|
| `0x00` | `*param_1` | ponteiro de função | chamado como método virtual/índice 0 |
| `0x04` | `*param_1 + 4` | ponteiro de função | chamado como método virtual/índice 1 |
| `0x14` | `*param_1 + 0x14` | `int`/campo | definido como `0x66`, depois possivelmente `0x3d` |

### Objeto relacionado (`iVar1 = param_1[0x65]`)

| Offset | Expressão no código | Tipo observado | Operação |
|---|---|---:|---|
| `0x0c` | `iVar1 + 0xc` | `char`/`byte` | lido na condição e depois definido como `1` |

## Chamadas importantes

- `(**(code **)(*param_1 + 4))(param_1, 1)`  
  Chamada indireta por ponteiro de função no offset `+4` do objeto apontado por `*param_1`, com argumentos `param_1` e `1`.

- `(**(code **)*param_1)(param_1)`  
  Chamada indireta por ponteiro de função no offset `+0` do objeto apontado por `*param_1`, com argumento `param_1`, executada apenas se `*(char *)(param_1[0x65] + 0xc) != 0`.

## Pseudocódigo limpo

```c
int InicializarOuResetarEstadoDeObjeto(Objeto *obj)
{
    SubObjeto *sub = obj->ptr_000;          // *param_1

    sub->campo_014 = 0x66;                  // 102
    sub->metodo_004(obj, 1);                // offset +4

    if (obj->relacionado_194->flag_00c != 0) {
        sub->campo_014 = 0x3d;              // 61
        sub->metodo_000(obj);               // offset +0
    }

    for (int i = 0; i < 16; i++) {
        obj->bytes_0ca[i] = 0;
        obj->bytes_0da[i] = 1;
        obj->bytes_0ea[i] = 5;
    }

    Relacionado *rel = obj->relacionado_194; // param_1[0x65]

    obj->int_0fc = 0;                       // param_1[0x3f]
    obj->int_028 = 0;                       // param_1[10]

    obj->byte_10a = 0;
    obj->byte_100 = 0;
    obj->byte_101 = 1;
    obj->byte_102 = 1;
    obj->byte_103 = 0;
    obj->word_104 = 1;
    obj->word_106 = 1;
    obj->byte_108 = 0;
    obj->byte_109 = 0;

    rel->byte_00c = 1;

    return 1;
}
```