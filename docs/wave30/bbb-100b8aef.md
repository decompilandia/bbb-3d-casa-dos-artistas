# Relatório de tradução — `FUN_100b8aef`

## Nome provável
`LiberarRecursoGrafico` / provável `FreeTexture` ou equivalente de liberação de textura/imagem (inferência). A função libera vários recursos associados a uma estrutura de objeto gráfico e, em seguida, zera/reinicializa a estrutura preservando parte do cabeçalho.

## Assinatura provável
```c
void LiberarRecursoGrafico(void *objeto, int param_2, int param_3);
```

- `objeto` (`param_1`): ponteiro para estrutura de objeto gráfico, tamanho observado `0x238` bytes.
- `param_2`, `param_3`: parâmetros auxiliares opcionais; se não forem nulos, são passados a `FUN_100bd33c` antes da liberação (inferência: desvinculação/contexto).

## Passo a passo
1. Se `param_2 != 0`, chama `FUN_100bd33c(objeto, param_2)`.
2. Se `param_3 != 0`, chama `FUN_100bd33c(objeto, param_3)`.
3. Libera recursos ponteiros simples nos offsets:
   - `+0xac`
   - `+0xec`
   - `+0xe8`
   - `+0x1ec`
   - `+0x1f0`
   - `+0x164`
   - `+0x168`
   - `+0x16c`
4. Se o bit `0x10` de `+0x215` estiver ativo:
   - chama `FUN_100bcef5(objeto, *(+0x114))`;
   - limpa o bit `0x10` de `+0x215`.
5. Se o bit `0x20` de `+0x215` estiver ativo:
   - chama `FUN_100b8d85(objeto, *(+0x188))`;
   - limpa o bit `0x20` de `+0x215`.
6. Se o bit `0x08` de `+0x214` estiver ativo:
   - chama `FUN_100b8d85(objeto, *(+500))`, onde `500 = 0x1F4`;
   - limpa esse bit.
7. Se `+0x170 != 0`:
   - calcula `quantidade = 1 << (8 - byte_baixo(+0x158))`;
   - libera cada ponteiro do array `+0x170[i]`;
   - libera o próprio array `+0x170`.
8. Repete o mesmo processo para `+0x174`.
9. Repete o mesmo processo para `+0x178`.
10. Libera o recurso em `+0x210`.
11. Chama `FUN_100bf2ae(objeto + 0x74)`, provável limpeza de subestrutura.
12. Libera o recurso em `+0x1b0`.
13. Copia os primeiros `0x40` bytes do objeto para `local_44`.
14. Salva os valores de `+0x48`, `+0x40` e `+0x44`.
15. Zera toda a estrutura com `_memset(objeto, 0, 0x238)`.
16. Restaura `+0x48`, `+0x40` e `+0x44`.
17. Restaura os primeiros `0x40` bytes a partir de `local_44`.
18. Retorna.

## Globais / estruturas e offsets observados
| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x40` | `undefined4` | preservado após zeragem |
| `+0x44` | `undefined4` | preservado após zeragem |
| `+0x48` | `undefined4` | preservado após zeragem |
| `+0x74` | subestrutura | passada a `FUN_100bf2ae` |
| `+0xac` | ponteiro/recurso | liberado |
| `+0xe8` | ponteiro/recurso | liberado |
| `+0xec` | ponteiro/recurso | liberado |
| `+0x114` | ponteiro/recurso | liberado condicionalmente via `FUN_100bcef5` |
| `+0x158` | inteiro | byte baixo usado no cálculo da quantidade de itens dos arrays |
| `+0x164` | ponteiro/recurso | liberado |
| `+0x168` | ponteiro/recurso | liberado |
| `+0x16c` | ponteiro/recurso | liberado |
| `+0x170` | ponteiro para array | array de recursos liberados e depois o próprio array |
| `+0x174` | ponteiro para array | idem |
| `+0x178` | ponteiro para array | idem |
| `+0x188` | ponteiro/recurso | liberado condicionalmente |
| `+0x1b0` | ponteiro/recurso | liberado |
| `+0x1ec` | ponteiro/recurso | liberado |
| `+0x1f0` | ponteiro/recurso | liberado |
| `+500` / `+0x1f4` | ponteiro/recurso | liberado condicionalmente |
| `+0x210` | ponteiro/recurso | liberado |
| `+0x214` | `uint` | flags; bit `0x08` controla liberação de `+0x1f4` |
| `+0x215` | `byte` | flags; bits `0x10` e `0x20` controlam liberações condicionais |

Tamanho da estrutura: `0x238` bytes.

## Chamadas importantes
- `FUN_100bd33c(objeto, param)`: chamada opcional para `param_2` e `param_3`; provável desvinculação/remoção de contexto (inferência).
- `FUN_100b8d85(objeto, ponteiro)`: provável liberação de recurso ponteiro (inferência).
- `FUN_100bcef5(objeto, ponteiro)`: provável liberação de recurso especial associado ao bit `0x10` (inferência).
- `FUN_100bf2ae(objeto + 0x74)`: provável limpeza de subestrutura interna (inferência).
- `FUN_10076400(destino, origem, tamanho)`: provável `memcpy`.
- `_memset(objeto, 0, 0x238)`: zera a estrutura.

## Pseudocódigo limpo
```c
void LiberarRecursoGrafico(void *obj, int param2, int param3)
{
    if (param2 != 0)
        FUN_100bd33c(obj, param2);

    if (param3 != 0)
        FUN_100bd33c(obj, param3);

    FUN_100b8d85(obj, obj->ptr_0xac);
    FUN_100b8d85(obj, obj->ptr_0xec);
    FUN_100b8d85(obj, obj->ptr_0xe8);
    FUN_100b8d85(obj, obj->ptr_0x1ec);
    FUN_100b8d85(obj, obj->ptr_0x1f0);
    FUN_100b8d85(obj, obj->ptr_0x164);
    FUN_100b8d85(obj, obj->ptr_0x168);
    FUN_100b8d85(obj, obj->ptr_0x16c);

    if (obj->flags_0x215 & 0x10) {
        FUN_100bcef5(obj, obj->ptr_0x114);
        obj->flags_0x215 &= ~0x10;
    }

    if (obj->flags_0x215 & 0x20) {
        FUN_100b8d85(obj, obj->ptr_0x188);
        obj->flags_0x215 &= ~0x20;
    }

    if (obj->flags_0x214 & 0x08) {
        FUN_100b8d85(obj, obj->ptr_0x1f4);
        obj->flags_0x214 &= ~0x08;
    }

    if (obj->array_0x170 != NULL) {
        int count = 1 << (8 - (unsigned char)obj->value_0x158);
        for (int i = 0; i < count; i++)
            FUN_100b8d85(obj, obj->array_0x170[i]);
        FUN_100b8d85(obj, obj->array_0x170);
    }

    if (obj->array_0x174 != NULL) {
        int count = 1 << (8 - (unsigned char)obj->value_0x158);
        for (int i = 0; i < count; i++)
            FUN_100b8d85(obj, obj->array_0x174[i]);
        FUN_100b8d85(obj, obj->array_0x174);
    }

    if (obj->array_0x178 != NULL) {
        int count = 1 << (8 - (unsigned char)obj->value_0x158);
        for (int i = 0; i < count; i++)
            FUN_100b8d85(obj, obj->array_0x178[i]);
        FUN_100b8d85(obj, obj->array_0x178);
    }

    FUN_100b8d85(obj, obj->ptr_0x210);
    FUN_100bf2ae((char *)obj + 0x74);
    FUN_100b8d85(obj, obj->ptr_0x1b0);

    unsigned char header[0x40];
    memcpy(header, obj, 0x40);

    unsigned int v48 = obj->field_0x48;
    unsigned int v40 = obj->field_0x40;
    unsigned int v44 = obj->field_0x44;

    memset(obj, 0, 0x238);

    obj->field_0x48 = v48;
    obj->field_0x40 = v40;
    obj->field_0x44 = v44;

    memcpy(obj, header, 0x40);
}
```