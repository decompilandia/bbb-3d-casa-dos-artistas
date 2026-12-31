# Relatório da função `FUN_1002f8aa`

## Nome provável (inferência)
`ProcessarCadeiaDeSuperficiesAnexas` / `ConverterSuperficieAnexa` — percorre superfícies anexas de uma superfície DirectDraw complexa e converte/copia pixels entre buffers.

## Parâmetros
- `param_1: int *` — ponteiro para uma superfície DirectDraw (`IDirectDrawSurface7`), provavelmente a superfície complexa/primária de origem (inferência).

## Estruturas e offsets relevantes

### `DDSCAPS2` (em `local_34`)
- `+0x00` `dwCaps` = `0x401000` (`local_34`)
- `+0x04` `dwCaps2` = `0` (`local_30`)
- `+0x08` `dwCaps3` = `0` (`uStack_2c`)
- `+0x0C` `dwCaps4` = `0` (`uStack_28`)

### `DDSURFACEDESC2` (tamanho `0x7C`)
Primeira superfície (`local_12c`):
- `+0x00` `dwSize` = `0x7C` (`local_12c`)
- `+0x04` `dwFlags` (`local_128[0]`)
- `+0x08` `dwHeight` (`local_128[1]`)
- `+0x0C` `dwWidth` (`local_128[2]`)
- `+0x10` `lPitch` (`local_128[3]`)

Superfície anexa (`local_b0`):
- `+0x00` `dwSize` = `0x7C` (`local_b0`)
- `+0x04` `dwFlags` (`local_ac[0]`)
- `+0x08` `dwHeight` (`local_ac[1]`)
- `+0x0C` `dwWidth` (`local_ac[2]`)
- `+0x10` `lPitch` (`local_ac[3]`)
- `+0x24` `lpSurface` (`local_8c`)

### Vtable da superfície (`IDirectDrawSurface7`, inferência)
- `+0x08` → `Release`
- `+0x30` → `GetAttachedSurface`
- `+0x64` (`100`) → `Lock`
- `+0x80` (`128`) → `Unlock`

## Chamadas importantes
- `FUN_1002ef16(...)` — inicializa buffers/estruturas auxiliares de 52 bytes (`local_e4`, `local_68`); provável configuração de conversão de pixel (inferência).
- `FUN_1007929c()` — chamada em caminhos de erro; provável limpeza/relatório de erro (inferência).
- Funções indiretas `local_1b0` e `local_260` — não aparecem inicializadas explicitamente no trecho; inferência: leitor e escritor/conversor de pixels.
- `local_280` — provável passo/stride de origem usado na conversão (inferência).

## Passo a passo
1. Prepara `DDSCAPS2` com `dwCaps = 0x401000`.
2. Obtém a primeira superfície anexa via `GetAttachedSurface` da superfície inicial.
3. Entra em loop enquanto houver superfície anexa válida.
4. Zera e preenche `DDSURFACEDESC2` da superfície atual (`local_14`).
5. Faz `Lock` na superfície atual.
6. Inicializa estrutura auxiliar `local_e4`.
7. Zera e preenche `DDSURFACEDESC2` da superfície anexa (`local_c`).
8. Faz `Lock` na superfície anexa.
9. Se falhar, chama `FUN_1007929c()` e retorna.
10. Guarda `lpSurface` da anexa em `local_24`.
11. Inicializa estrutura auxiliar `local_68`.
12. Decide o modo de processamento:
    - Se largura da superfície atual for `1`: processa em função da altura da anexa.
    - Senão, se altura da superfície atual for `1`: processa em função da largura da anexa.
    - Senão: percorre altura e largura da anexa, lendo valores via `local_1b0` e escrevendo via `local_260`.
13. Faz `Unlock` nas duas superfícies.
14. Faz `Release` na superfície anexa.
15. Avança para a próxima superfície anexa da anexa atual e repete.

## Pseudocódigo limpo

```c
void ProcessarCadeiaDeSuperficiesAnexas(IDirectDrawSurface7 *superficieInicial)
{
    DDSCAPS2 caps;
    DDSURFACEDESC2 descAtual, descAnexa;
    IDirectDrawSurface7 *atual = superficieInicial;
    IDirectDrawSurface7 *anexa = NULL;

    caps.dwCaps = 0x401000;
    caps.dwCaps2 = caps.dwCaps3 = caps.dwCaps4 = 0;

    HRESULT hr = atual->GetAttachedSurface(&caps, &anexa);

    while (hr >= 0) {
        descAtual.dwSize = 0x7C;
        memset(descAtual + 1, 0, 0x78);
        hr = atual->Lock(NULL, &descAtual, DDLOCK_WAIT, NULL);
        if (hr < 0) break;

        InicializarAuxiliar(&auxAtual);

        descAnexa.dwSize = 0x7C;
        memset(descAnexa + 1, 0, 0x78);
        hr = anexa->Lock(NULL, &descAnexa, DDLOCK_WAIT, NULL);
        if (hr < 0) { TratarErro(); return; }

        void *destinoBase = descAnexa.lpSurface;
        InicializarAuxiliar(&auxAnexa);

        if (descAtual.dwWidth == 1) {
            for (uint y = 0; y < descAnexa.dwHeight; y++) {
                LerPixel();
                LerPixel();
                EscreverPixel();
            }
        } else if (descAtual.dwHeight == 1) {
            for (uint x = 0; x < descAnexa.dwWidth; x++) {
                LerPixel();
                LerPixel();
                EscreverPixel();
            }
        } else {
            void *destinoLinha = destinoBase;
            for (uint y = 0; y < descAnexa.dwHeight; y++) {
                void *origem = origemBase; // inferência
                for (uint x = 0; x < descAnexa.dwWidth; x++) {
                    LerPixel();          // valor descartado
                    valor1 = LerPixel();
                    valor2 = LerPixel();
                    LerPixel();          // valor descartado
                    EscreverPixel();     // usa origem/destino atuais (inferência)
                    origem += passoOrigem; // local_280
                }
                destinoLinha += descAnexa.lPitch;
                destinoBase = destinoLinha;
            }
        }

        atual->Unlock(NULL);
        anexa->Unlock(NULL);
        anexa->Release();

        atual = anexa;
        hr = atual->GetAttachedSurface(&caps, &anexa);
    }
}
```