# Relatório de função decompilada

## Nome provável

`InicializarDispositivoGrafico3D` / `CriarDispositivo3D`  
*(inferência: função sem parâmetros, retorna `bool`, monta parâmetros de inicialização, cria/associa um dispositivo gráfico e trata falha com nova tentativa)*

## Assinatura provável

```c
bool InicializarDispositivoGrafico3D(void);
```

## Parâmetros

- Nenhum parâmetro explícito.
- Usa configuração global/estado implícito do engine (inferência).

## Globais e estruturas

### Globais observadas

| Símbodo | Uso provável |
|---|---|
| `DAT_1013a9cc` | Objeto/fábrica principal do subsistema gráfico (inferência: adaptador/factory) |
| `DAT_1013a9d0` | Gerenciador/objeto secundário do engine (inferência: contexto/manager gráfico) |
| `DAT_1013a9d4` | Ponteiro global para o dispositivo criado (inferência: `IDirect3DDevice*` ou equivalente) |
| `DAT_10102808..DAT_10102814` | 16 bytes constantes usados como GUID/ID de adaptador (inferência) |

### Estrutura local de parâmetros (`local_34`, 32 bytes)

| Offset | Campo | Valor inicial |
|---:|---|---:|
| `+0x00` | `size` | `0x20` |
| `+0x04` | `field_04` | `0x22` |
| `+0x08` | `field_08` | `0` |
| `+0x0C` | `field_0C` | `1` |
| `+0x10` | `field_10` | `0` |
| `+0x14` | `field_14` | `0` |
| `+0x18` | `field_18` | `0` |
| `+0x1C` | `field_1C` | `0` |

### GUID/ID local (`local_14`, 16 bytes)

- Inicializado a partir de `DAT_10102808..DAT_10102814`.
- Passado para `FUN_100d32b9(&local_14)` antes do uso (inferência: normalização/validação do identificador).

## Passo a passo

1. Copia 16 bytes de uma constante global para `local_14`, formando um GUID/ID de adaptador.
2. Chama `FUN_100d32b9(&local_14)` para preparar/ajustar esse identificador.
3. Zera uma estrutura de 32 bytes (`local_34`).
4. Preenche a estrutura:
   - tamanho = `0x20`;
   - campo `+0x04` = `0x22`;
   - campo `+0x0C` = `1`;
   - demais campos = `0`.
5. Chama o método da fábrica no offset `+0x14`, passando:
   - fábrica;
   - endereço do GUID/ID;
   - endereço da estrutura de parâmetros;
   - endereço de `DAT_1013a9d4` (destino do dispositivo);
   - `0`.
6. Se a criação falhar (`HRESULT < 0`), retorna `false`.
7. Chama o método do dispositivo no offset `+0x3C`, passando `1`.
8. Se esse método falhar:
   - libera o dispositivo via método `+0x08`, se não for nulo;
   - zera `DAT_1013a9d4`;
   - chama o método da fábrica no offset `+0x28`, passando o GUID/ID;
   - tenta criar o dispositivo novamente pelo método `+0x14`;
   - se falhar, retorna `false`;
   - chama novamente o método do dispositivo `+0x3C` com `1`;
   - se falhar, retorna `false`.
9. Chama o método do gerenciador no offset `+0x60`, passando o dispositivo.
10. Se essa associação for bem-sucedida:
    - chama o método do gerenciador no offset `+0x68`, passando `0`, o dispositivo e `1`;
    - retorna `true` apenas se esse último método for bem-sucedido.
11. Caso contrário, retorna `false`.

## Chamadas importantes

| Chamada | Papel inferido |
|---|---|
| `FUN_100d32b9(&local_14)` | Prepara/normaliza o GUID/ID do adaptador |
| `memset(&local_34, 0, 0x20)` | Limpa estrutura de parâmetros |
| `(*DAT_1013a9cc + 0x14)(...)` | Cria/obtém dispositivo gráfico |
| `(*DAT_1013a9d4 + 0x3C)(..., 1)` | Configura/valida o dispositivo criado |
| `(*DAT_1013a9d4 + 0x08)(...)` | Libera o dispositivo em caso de falha |
| `(*DAT_1013a9cc + 0x28)(...)` | Desassocia/libera recurso do adaptador antes da nova tentativa |
| `(*DAT_1013a9d0 + 0x60)(...)` | Associa o dispositivo ao gerenciador do engine |
| `(*DAT_1013a9d0 + 0x68)(..., 0, dispositivo, 1)` | Finaliza/ativa o dispositivo no engine |

## Pseudocódigo limpo

```c
bool InicializarDispositivoGrafico3D(void)
{
    GUID adapterId = g_constAdapterGuid;   // 16 bytes de DAT_10102808..DAT_10102814
    PrepareAdapterId(&adapterId);

    struct DeviceInitParams params;
    memset(&params, 0, sizeof(params));
    params.size     = 0x20;
    params.field_04 = 0x22;
    params.field_0C = 1;

    HRESULT hr = g_factory->Method_14(
        g_factory,
        &adapterId,
        &params,
        &g_device,
        0
    );

    if (hr < 0)
        return false;

    hr = g_device->Method_3C(g_device, 1);
    if (hr < 0)
    {
        if (g_device != NULL)
        {
            g_device->Method_08(g_device);
            g_device = NULL;
        }

        g_factory->Method_28(g_factory, &adapterId);

        hr = g_factory->Method_14(
            g_factory,
            &adapterId,
            &params,
            &g_device,
            0
        );

        if (hr < 0)
            return false;

        hr = g_device->Method_3C(g_device, 1);
        if (hr < 0)
            return false;
    }

    hr = g_manager->Method_60(g_manager, g_device);
    if (hr >= 0)
    {
        hr = g_manager->Method_68(g_manager, 0, g_device, 1);
        return hr >= 0;
    }

    return false;
}
```