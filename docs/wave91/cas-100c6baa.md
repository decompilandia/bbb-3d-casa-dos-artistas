# Relatório de tradução

## Nome provável
`MeshSurface` / acesso a superfície de mesh por índice (inferência).

## Assinatura provável
```c
uint FUN_100c6baa(void *obj, int index, undefined4 arg3,
                   undefined4 *out0, undefined4 *out1,
                   undefined4 *out2, undefined4 *out3)
```

## Parâmetros
- `param_1` (`obj`): ponteiro para objeto/mesh; pode ser nulo (inferência).
- `param_2` (`index`): índice solicitado.
- `param_3` (`arg3`): argumento auxiliar desconhecido, repassado à chamada interna.
- `param_4..param_7` (`out0..out3`): ponteiros de saída; zerados em caso de falha.

## Passo a passo
1. Chama `FUN_100ce919()`.
2. Se o resultado for igual a `*(PTR_DAT_1011b8c4 + 0x1c)`, zera `DAT_101337d8` (inferência: limpeza de erro global).
3. Se `obj != 0`:
   - lê `flags = *(uint *)(obj + 0x124)`;
   - lê `limit = *(int *)(obj + 0x10c)`;
   - se `flags & 0x10`, faz `limit <<= 1`;
   - se `flags & 0x40`, faz `limit <<= 1`;
   - senão, se `flags & 0x4000000`, faz `limit *= *(int *)(obj + 0x120)`;
   - se `index >= 0` e `index <= limit`, chama a função ponteiro em `obj + 400` (`0x190`) com todos os parâmetros e retorna seu resultado.
4. Em caso de objeto nulo ou índice inválido:
   - zera `*out0`, `*out1`, `*out2`, `*out3`;
   - define `DAT_101337d8 = 0x0e`;
   - retorna `(uint)param_7 & 0xffffff00` (inferência: normalmente `0` para ponteiro alinhado).

## Globais / estrutura
- `PTR_DAT_1011b8c4`: ponteiro para estrutura/contexto global; campo `+0x1c` comparado com retorno de `FUN_100ce919()` (inferência).
- `DAT_101337d8`: código de erro/status global.
- Objeto em `param_1`:
  - `+0x10c`: `int` contagem base (inferência).
  - `+0x120`: `int` multiplicador (inferência).
  - `+0x124`: `uint` flags.
  - `+0x190` (`400` decimal): ponteiro de função/método chamado.
- Bits de flag observados: `0x10`, `0x40`, `0x4000000` (significados específicos não determinados; inferência).

## Chamadas importantes
- `FUN_100ce919()`
- função ponteiro em `param_1 + 0x190`

## Pseudocódigo limpo
```c
uint MeshSurface_like(void *obj, int index, undefined4 arg3,
                      undefined4 *out0, undefined4 *out1,
                      undefined4 *out2, undefined4 *out3)
{
    if (FUN_100ce919() == g_context->field_1c) {
        g_error = 0;
    }

    if (obj != 0) {
        uint flags = obj->flags_124;
        int limit = obj->base_10c;

        if (flags & 0x10) {
            limit <<= 1;
        }
        if (flags & 0x40) {
            limit <<= 1;
        } else if (flags & 0x4000000) {
            limit *= obj->mult_120;
        }

        if (index >= 0 && index <= limit) {
            return obj->method_190(obj, index, arg3, out0, out1, out2, out3);
        }
    }

    *out0 = 0;
    *out1 = 0;
    *out2 = 0;
    *out3 = 0;
    g_error = 0x0e;
    return (uint)out3 & 0xffffff00; // inferência: tipicamente 0
}
```