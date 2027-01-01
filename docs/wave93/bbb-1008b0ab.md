# Relatório de Função Decompilada

## Nome provável
`Draw` / `RenderObject` (inferência) — função de desenho/renderização de um objeto (mesh/surface) no engine Blitz3D, com tratamento de flags e erro global.

## Assinatura
```c
uint Draw(int obj, undefined4 dest, uint flags);
```
- `obj` (`param_1`): ponteiro para objeto a desenhar; `NULL` é caso de erro.
- `dest` (`param_2`): handle/destino/contexto (inferência).
- `flags` (`param_3`): flags de renderização.
- Retorno: `uint` — status/handle (inferência).

## Passo a passo
1. Obtém `uVar1 = FUN_1008f084()` (contexto/handle atual do engine).
2. Se `*(uint*)(PTR_DAT_100e885c + 0x1c) == uVar1`, zera `DAT_100feaf4` (limpa erro anterior quando contexto coincide).
3. Normaliza `flags`: remove bits conflitantes:
   - se `flags & 0x2000`: limpa `0x1000`;
   - se `flags & 0x10`: limpa `0x8`;
   - se `flags & 0x40`: limpa `0x20`.
4. Se `obj == NULL`: seta `DAT_100feaf4 = 0xe` (erro "objeto inválido", inferência), retorna `uVar1 & 0xffffff00`.
5. Senão:
   - `uVar1 = obj->field_0x10c` (inferência: contagem/stride/tamanho base).
   - Se `!(flags & 0x800000)`:
     - se `!(flags & 0x400c00)` e `flags & 0x10`: `uVar1 <<= 1`.
   - Senão (`flags & 0x800000`): `uVar1 = (uVar1 << 4) / 0x1c` (i.e. `*16/28`).
   - Se `flags & 0x40`: `uVar1 <<= 1`.
   - Chama método virtual `obj->vtable_0x171(obj, dest, 0, uVar1, flags)` e retorna seu resultado.

## Globais / Estruturas
- `PTR_DAT_100e885c`: ponteiro para estrutura global do engine (inferência: graphics/engine state); campo `+0x1c` comparado com contexto atual.
- `DAT_100feaf4`: código de erro global (`0` = ok, `0xe` = objeto inválido, inferência).
- `obj + 0x10c`: campo inteiro usado como base de cálculo (inferência: contagem de vértices/triângulos ou stride).
- `obj + 0x171`: ponteiro de função (método virtual) de desenho efetivo.

## Chamadas importantes
- `FUN_1008f084()`: obtém contexto/handle atual do engine.
- Método virtual em `obj + 0x171`: desenho efetivo com args `(obj, dest, 0, uVar1, flags)`.

## Pseudocódigo limpo
```c
uint Draw(int obj, undefined4 dest, uint flags)
{
    uint ctx = FUN_1008f084();

    if (*(uint*)(PTR_DAT_100e885c + 0x1c) == ctx)
        DAT_100feaf4 = 0;

    // normalização de flags conflitantes
    if (flags & 0x2000) flags &= ~0x1000;
    if (flags & 0x10)    flags &= ~0x8;
    if (flags & 0x40)    flags &= ~0x20;

    if (obj == NULL) {
        DAT_100feaf4 = 0xe;
        return ctx & 0xffffff00;
    }

    uint val = *(uint*)(obj + 0x10c);

    if (!(flags & 0x800000)) {
        if (!(flags & 0x400c00) && (flags & 0x10))
            val <<= 1;
    } else {
        val = (val << 4) / 0x1c; // *16/28
    }

    if (flags & 0x40)
        val <<= 1;

    return ((uint(*)(int,undefined4,int,uint,uint))(obj + 0x171))(obj, dest, 0, val, flags);
}
```