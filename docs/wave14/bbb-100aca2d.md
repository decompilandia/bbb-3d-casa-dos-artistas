# Relatório de tradução — `FUN_100aca2d`

## Nome provável
**Criar textura/superfície via driver gráfico** (inferência: cria um objeto gráfico e armazena em global; retorna sucesso/falha).

## Assinatura inferida
```c
int CriarTextura(int param_1, uint flags, int param_3);
```
Retorno: `1` em sucesso, `0` em falha (com `DAT_100feaf4 = 0x11`).

## Parâmetros
- `param_1` — usado em `DAT_1011e788 = bytesPerPixel * param_1`; provavelmente altura ou dimensão secundária (inferência).
- `param_2 (flags)` — bits relevantes:
  - `0x40`: define `local_16 = 2`, senão `1` (inferência: canais/componentes).
  - `0x10`: define `local_a = 16`, senão `8` (inferência: bits por canal).
- `param_3` — usado como largura do formato interno: `local_14 = param_3`, `local_10 = bytesPerPixel * param_3` (inferência: largura).

## Passo a passo
1. Verifica se `DAT_1011e78c != NULL` (dispositivo/driver disponível).
2. Monta descritor de formato interno em `&local_18`:
   - `local_18 = 1`;
   - `local_16 = (flags & 0x40) ? 2 : 1`;
   - `local_a = (flags & 0x10) ? 16 : 8`;
   - `local_14 = param_3`;
   - `local_8 = 0`;
   - `bytesPerPixel = (local_a * local_16) / 8` (resulta em 1, 2, 2 ou 4).
3. Armazena `DAT_1011e784 = bytesPerPixel`.
4. Monta descritor externo em `local_34` (tamanho `0x1c`, ou `0x14` se `DAT_100eef54 < 8`).
5. Preenche campos:
   - `local_34 = 0x1c` ou `0x14`;
   - `local_30 = 0`;
   - `local_2c = DAT_1011e788 = bytesPerPixel * param_1`;
   - `local_28 = 0`;
   - `local_24 = &local_18`;
   - `local_20 = 0`;
   - `local_1c = 0`.
6. Define `DAT_1011e790 = NULL`.
7. Chama método virtual do dispositivo no offset `+0x0C`:
   ```c
   hr = device->vtbl[3](device, &local_34, &DAT_1011e790, 0);
   ```
8. Se `hr == 0`:
   - Chama método virtual do objeto criado no offset `+0x24` com argumento `1`:
     ```c
     hr2 = obj->vtbl[9](obj, 1);
     ```
   - Retorna `1` se `hr2 == 0`, senão `0`.
9. Se dispositivo ausente ou criação falhou:
   - `DAT_100feaf4 = 0x11`;
   - retorna `0`.

## Globais e estruturas

### Globais
- `DAT_1011e78c` — ponteiro para dispositivo/driver gráfico (`int *`), vtable em `*DAT_1011e78c`.
- `DAT_1011e784` — bytes por pixel calculados.
- `DAT_1011e788` — `bytesPerPixel * param_1`.
- `DAT_1011e790` — objeto criado (textura/superfície), saída da criação.
- `DAT_100eef54` — versão/capacidade gráfica; se `< 8`, descritor menor.
- `DAT_100feaf4` — código de erro; recebe `0x11` em falha.

### Estrutura externa (`local_34`, 28/20 bytes)
| Offset | Campo | Valor |
|---|---:|---|
| +0x00 | tamanho | `0x1c` ou `0x14` |
| +0x04 | reservado | `0` |
| +0x08 | tamanho em bytes | `DAT_1011e788` |
| +0x0C | reservado | `0` |
| +0x10 | ponteiro formato | `&local_18` |
| +0x14 | reservado | `0` |
| +0x18 | reservado | `0` |

### Estrutura interna de formato (`&local_18`)
| Offset | Campo | Valor |
|---|---:|---|
| +0x00 | tag/tipo | `1` |
| +0x02 | canais/componentes | `1` ou `2` |
| +0x04 | largura inferida | `param_3` |
| +0x08 | pitch/largura em bytes | `bytesPerPixel * param_3` |
| +0x0C | bytes por pixel | `bytesPerPixel` |
| +0x0E | bits | `8` ou `16` |
| +0x10 | reservado | `0` |

## Chamadas importantes
- `device->vtbl[3]` em `+0x0C`: criação do objeto gráfico (inferência: `CreateSurface`/`CreateTexture` do driver).
- `obj->vtbl[9]` em `+0x24`: operação pós-criação com argumento `1` (inferência: lock/preload/validação).

## Pseudocódigo limpo
```c
int CriarTextura(int param_1, uint flags, int param_3)
{
    if (g_pDevice != NULL) {
        int bytesPerPixel = (((flags & 0x10) ? 16 : 8) *
                             ((flags & 0x40) ? 2 : 1)) / 8;

        g_bytesPerPixel = bytesPerPixel;

        /* formato interno */
        Fmt fmt;
        fmt.tag         = 1;
        fmt.channels    = (flags & 0x40) ? 2 : 1;
        fmt.width       = param_3;                 /* inferência */
        fmt.pitch       = bytesPerPixel * param_3; /* inferência */
        fmt.bytesPerPx  = bytesPerPixel;
        fmt.bits        = (flags & 0x10) ? 16 : 8;
        fmt.reserved    = 0;

        /* descritor externo */
        Desc desc;
        desc.size       = (g_d3dVersion < 8) ? 0x14 : 0x1c;
        desc.reserved0  = 0;
        desc.sizeBytes  = bytesPerPixel * param_1;
        desc.reserved1  = 0;
        desc.pFormat    = &fmt;
        desc.reserved2  = 0;
        desc.reserved3  = 0;

        g_pCreated = NULL;
        HRESULT hr = g_pDevice->Create(desc, &g_pCreated, 0); /* vt +0x0C */

        if (hr == 0) {
            HRESULT hr2 = g_pCreated->PostCreate(g_pCreated, 1); /* vt +0x24 */
            return (hr2 == 0) ? 1 : 0;
        }
    }

    g_lastError = 0x11;
    return 0;
}
```