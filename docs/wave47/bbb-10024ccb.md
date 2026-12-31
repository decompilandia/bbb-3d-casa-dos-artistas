# Relatório de decompilação — `FUN_10024ccb`

## Nome provável (inferência)

**Atualizar/criar cópia em memória do sistema de uma surface simples do DirectDraw**  
Possivelmente relacionado a captura de backbuffer/surface para leitura (ex.: rotina interna usada por comandos como `BackBufferToTex` ou cache de surface), mas o nome exato não pode ser confirmado apenas pelo decompilado.

## Parâmetros

- `param_1`: ponteiro para uma estrutura/objeto de controle com campos:
  - `+0x04`: ponteiro para ponteiro/objeto DirectDraw (`IDirectDraw7*` indireto), usado em `CreateSurface`;
  - `+0x08`: surface de origem (`IDirectDrawSurface7*`), usada em `GetSurfaceDesc` e `Blt`;
  - `+0x14`: surface de destino/cache (`IDirectDrawSurface7*`), liberada e recriada pela função.

## Passo a passo

1. Se existir surface em `param_1 + 0x14`, chama `Release` (vtable `+0x08`) e zera o campo.
2. Monta uma `DDSURFACEDESC2` (`local_fc`) com `dwSize = 0x7C` e demais campos zerados.
3. Chama `GetSurfaceDesc` (vtable `+0x58`) na surface de origem (`param_1 + 0x08`), preenchendo a descrição.
4. Se a chamada for bem-sucedida e a surface de origem **não** tiver `DDSCAPS_COMPLEX` (`local_93 & 0x08 == 0`):
   - Monta uma segunda `DDSURFACEDESC2` (`local_80`) com `dwSize = 0x7C`.
   - Define flags `DDSD_CAPS | DDSD_HEIGHT | DDSD_WIDTH | DDSD_PIXELFORMAT` (`0x1007`).
   - Copia altura e largura da descrição da origem.
   - Copia o formato de pixel da origem.
   - Define caps como `DDSCAPS_SYSTEMMEMORY | DDSCAPS_OFFSCREENPLAIN` (`0x840`).
   - Chama `CreateSurface` (vtable `+0x18`) no objeto DirectDraw indireto de `param_1 + 0x04`, gravando o resultado em `param_1 + 0x14`.
   - Se a criação for bem-sucedida, chama `Blt` (vtable `+0x14`) na nova surface, copiando toda a surface de origem com `DDBLT_WAIT` (`0x01000000`).
5. Retorna.

## Globais / estruturas / offsets

- Estrutura usada: `DDSURFACEDESC2`, tamanho `0x7C` (124 bytes).
- `param_1 + 0x04`: ponteiro indireto para objeto DirectDraw.
- `param_1 + 0x08`: surface de origem.
- `param_1 + 0x14`: surface de destino/cache.
- Vtable offsets observados:
  - `+0x08`: `Release` na surface.
  - `+0x14`: `Blt` na surface.
  - `+0x18`: `CreateSurface` no objeto DirectDraw.
  - `+0x58`: `GetSurfaceDesc` na surface.
- Constantes padrão do DirectX 7 (inferência):
  - `DDSCAPS_COMPLEX = 0x00000008`
  - `DDSD_CAPS = 0x00000001`
  - `DDSD_HEIGHT = 0x00000002`
  - `DDSD_WIDTH = 0x00000004`
  - `DDSD_PIXELFORMAT = 0x00001000`
  - `DDSCAPS_SYSTEMMEMORY = 0x00000800`
  - `DDSCAPS_OFFSCREENPLAIN = 0x00000040`
  - `DDBLT_WAIT = 0x01000000`

## Chamadas importantes

- `IDirectDrawSurface7::Release`
- `IDirectDrawSurface7::GetSurfaceDesc`
- `IDirectDraw7::CreateSurface`
- `IDirectDrawSurface7::Blt`

## Pseudocódigo limpo

```c
void FUN_10024ccb(ControlObject* obj)
{
    // obj->cachedSurface em obj + 0x14
    if (obj->cachedSurface != NULL) {
        obj->cachedSurface->Release();
        obj->cachedSurface = NULL;
    }

    DDSURFACEDESC2 srcDesc;
    srcDesc.dwSize = sizeof(DDSURFACEDESC2);
    memset(&srcDesc, 0, sizeof(srcDesc) - sizeof(srcDesc.dwSize));

    HRESULT hr = obj->sourceSurface->GetSurfaceDesc(&srcDesc);
    if (SUCCEEDED(hr) && !(srcDesc.ddsCaps.dwCaps & DDSCAPS_COMPLEX)) {
        DDSURFACEDESC2 dstDesc;
        dstDesc.dwSize = sizeof(DDSURFACEDESC2);
        memset(&dstDesc, 0, sizeof(dstDesc) - sizeof(dstDesc.dwSize));

        dstDesc.dwFlags = DDSD_CAPS | DDSD_HEIGHT | DDSD_WIDTH | DDSD_PIXELFORMAT;
        dstDesc.dwHeight = srcDesc.dwHeight;
        dstDesc.dwWidth = srcDesc.dwWidth;
        dstDesc.ddpfPixelFormat = srcDesc.ddpfPixelFormat;
        dstDesc.ddsCaps.dwCaps = DDSCAPS_SYSTEMMEMORY | DDSCAPS_OFFSCREENPLAIN;

        hr = obj->dd->CreateSurface(&dstDesc, &obj->cachedSurface, NULL);
        if (SUCCEEDED(hr)) {
            obj->cachedSurface->Blt(
                NULL,
                obj->sourceSurface,
                NULL,
                DDBLT_WAIT,
                NULL
            );
        }
    }
}
```