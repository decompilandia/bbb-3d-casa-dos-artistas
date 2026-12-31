# Relatório de tradução — `FUN_100a5ade`

## Nome provável
`DestroyCompositeObject` / `FreeEntityBundle` (**inferência**) — rotina de limpeza/destruição de uma estrutura composta com 43 campos do tipo handle/pointer.

## Assinatura provável
```c
void FUN_100a5ade(void *param_1);
```
- `param_1`: ponteiro para estrutura/array de 43 words (`undefined4`), provavelmente um objeto composto com sub-recursos (**inferência**).

## Comportamento passo a passo
1. Se `param_1 == NULL`, retorna imediatamente.
2. Chama `FUN_1009a7ab` para liberar/destruir o recurso referenciado por cada campo da estrutura.
3. A ordem observada não é estritamente sequencial: libera índices `1..6`, depois `0`, depois `8..13`, depois `7`, depois `14..42`.
4. Não há, no código mostrado, zeramento dos campos nem liberação do próprio contêiner `param_1` (**inferência**: isso pode ocorrer no chamador ou `FUN_1009a7ab` pode ter efeito colateral não visível aqui).

## Campos / offsets observados
Estrutura com 43 campos de 4 bytes, offsets `0x00` a `0xA8`.

| Índice | Offset |
|---:|---:|
| 0 | `0x00` |
| 1 | `0x04` |
| 2 | `0x08` |
| 3 | `0x0C` |
| 4 | `0x10` |
| 5 | `0x14` |
| 6 | `0x18` |
| 7 | `0x1C` |
| 8 | `0x20` |
| 9 | `0x24` |
| 10 | `0x28` |
| 11 | `0x2C` |
| 12 | `0x30` |
| 13 | `0x34` |
| 14 | `0x38` |
| 15 | `0x3C` |
| 16 | `0x40` |
| 17 | `0x44` |
| 18 | `0x48` |
| 19 | `0x4C` |
| 20 | `0x50` |
| 21 | `0x54` |
| 22 | `0x58` |
| 23 | `0x5C` |
| 24 | `0x60` |
| 25 | `0x64` |
| 26 | `0x68` |
| 27 | `0x6C` |
| 28 | `0x70` |
| 29 | `0x74` |
| 30 | `0x78` |
| 31 | `0x7C` |
| 32 | `0x80` |
| 33 | `0x84` |
| 34 | `0x88` |
| 35 | `0x8C` |
| 36 | `0x90` |
| 37 | `0x94` |
| 38 | `0x98` |
| 39 | `0x9C` |
| 40 | `0xA0` |
| 41 | `0xA4` |
| 42 | `0xA8` |

### Ordem de liberação observada
`1, 2, 3, 4, 5, 6, 0, 8, 9, 10, 11, 12, 13, 7, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42`.

## Chamadas importantes
- `FUN_1009a7ab`: provável rotina de liberação/destruição de recurso/handle (**inferência**); chamada uma vez por campo.
- Nenhuma chamada visível de alocação ou liberação do contêiner principal.

## Pseudocódigo limpo
```c
void DestroyCompositeObject(void *obj)
{
    if (obj == NULL)
        return;

    uint32_t *p = (uint32_t *)obj;

    ReleaseResource(p[1]);
    ReleaseResource(p[2]);
    ReleaseResource(p[3]);
    ReleaseResource(p[4]);
    ReleaseResource(p[5]);
    ReleaseResource(p[6]);
    ReleaseResource(p[0]);
    ReleaseResource(p[8]);
    ReleaseResource(p[9]);
    ReleaseResource(p[10]);
    ReleaseResource(p[11]);
    ReleaseResource(p[12]);
    ReleaseResource(p[13]);
    ReleaseResource(p[7]);
    ReleaseResource(p[14]);
    ReleaseResource(p[15]);
    ReleaseResource(p[16]);
    ReleaseResource(p[17]);
    ReleaseResource(p[18]);
    ReleaseResource(p[19]);
    ReleaseResource(p[20]);
    ReleaseResource(p[21]);
    ReleaseResource(p[22]);
    ReleaseResource(p[23]);
    ReleaseResource(p[24]);
    ReleaseResource(p[25]);
    ReleaseResource(p[26]);
    ReleaseResource(p[27]);
    ReleaseResource(p[28]);
    ReleaseResource(p[29]);
    ReleaseResource(p[30]);
    ReleaseResource(p[31]);
    ReleaseResource(p[32]);
    ReleaseResource(p[33]);
    ReleaseResource(p[34]);
    ReleaseResource(p[35]);
    ReleaseResource(p[36]);
    ReleaseResource(p[37]);
    ReleaseResource(p[38]);
    ReleaseResource(p[39]);
    ReleaseResource(p[40]);
    ReleaseResource(p[41]);
    ReleaseResource(p[42]);
}
```

`ReleaseResource` corresponde a `FUN_1009a7ab` (**inferência**).