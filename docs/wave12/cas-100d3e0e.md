# Relatório de tradução — FUN_100d3e0e

## Nome provável
`ASPI_Init` / `InitSCSI` / `InitCDRomAccess` *(inferência)* — inicialização do subsistema de acesso a dispositivos SCSI/ASPI (provavelmente para leitura de CD/DVD no jogo). Trabalha com `wnaspi32.dll` (ASPI clássico) ou com SPTI nativo do Windows.

## Parâmetros
- Nenhum (retorna `uint` = código de status).

## Retorno (códigos inferidos)
| Valor | Significado |
|-------|-------------|
| 0 | Sucesso — pelo menos um dispositivo encontrado, subsistema pronto |
| 1 | Falha ao carregar `wnaspi32.dll` |
| 3 | Erro reportado pelo ASPI (`(status<<8)|3`) |
| 4 | Nenhum dispositivo SCSI encontrado |
| 5 | Exports `GetASPI32SupportInfo`/`SendASPI32Command` não encontrados |

## Passo a passo
1. Se já inicializado (`DAT_1013aa20 != 0`), retorna 0.
2. Zera o array de 8 DWORDs em `DAT_1013aa00` e o contador `DAT_1013aa38`.
3. Tenta usar caminho nativo: chama `FUN_100d405a()` (provavelmente detecção de SPTI). Se disponível, aponta `DAT_1013aa28`/`DAT_1013aa2c` para `FUN_100d43b9`/`LAB_100d43d1`.
4. Caso contrário, tenta carregar `wnaspi32.dll`:
   - Primeiro `LoadLibrary` direto do nome.
   - Se falhar, monta caminho via `DAT_1011ea44` (provável diretório do Windows/Sistema) + `wnaspi32.dll` e tenta novamente.
   - Se ainda falhar, tenta outro diretório base e tenta novamente.
   - Se todas falharem, cleanup e retorna 1.
5. Obtém os exports `GetASPI32SupportInfo` e `SendASPI32Command` via `GetProcAddress`. Se algum for NULL, cleanup e retorna 5.
6. Chama `GetASPI32SupportInfo()`. Se `AH != 1` (ASPI não pronto), cleanup e retorna `(AH<<8)|3`.
7. Varre hosts 0..15, targets 0..11, LUNs 0..7:
   - `FUN_100d46a8(host, target, lun)` retorna tipo de dispositivo (inferência: 4 = CD-ROM, 5 = outro).
   - Se for 4 ou 5, chama `FUN_100d4891(host, target, lun)` (provável inquiry/registro do dispositivo).
8. Se `DAT_1013aa38 > 0` (dispositivos encontrados), marca `DAT_1013aa20 = 1` e retorna 0.
9. Senão cleanup e retorna 4.

## Globais / estruturas (offsets)
Base da estrutura ASPI em `0x1013aa00`:
- `0x1013aa00` (`DAT_1013aa00`): array de 8 DWORDs — provável tabela de host adapters/dispositivos (32 bytes).
- `0x1013aa20` (`DAT_1013aa20`): flag de inicializado (char).
- `0x1013aa24` (`DAT_1013aa24`): handle da DLL `wnaspi32.dll` (HMODULE).
- `0x1013aa28` (`DAT_1013aa28`): ponteiro para `GetASPI32SupportInfo` (ou SPTI equivalente).
- `0x1013aa2c` (`DAT_1013aa2c`): ponteiro para `SendASPI32Command` (ou SPTI equivalente).
- `0x1013aa38` (`DAT_1013aa38`): contador de dispositivos SCSI encontrados (int).
- `0x1011ea44` (`DAT_1011ea44`): string de diretório base (inferência: pasta do Windows/Sistema).
- `0x101000c0` (`DAT_101000c0`): ponteiro para `LoadLibraryA` (inferência).
- `0x101000c4` (`DAT_101000c4`): ponteiro para `GetProcAddress` (inferência).
- `0x101000d4`/`0x101000d8`: funções de manipulação de caminho (inferência: `SearchPathA`/`GetWindowsDirectoryA`).

## Chamadas importantes
- `FUN_100d405a` — detecção de SPTI/disponibilidade de ASPI nativo.
- `FUN_100d1c44(path, "wnaspi32.dll")` — monta caminho (provável `strcpy`/`strcat`).
- `FUN_100d1c86(path, dir)` — concatena diretório.
- `FUN_100d3fe3` — cleanup/unload da DLL.
- `FUN_100d46a8(host, target, lun)` — obtém tipo de dispositivo.
- `FUN_100d4891(host, target, lun)` — registra/inquiry do dispositivo.
- `FUN_100d43b9` / `LAB_100d43d1` — implementação SPTI (nativa) dos exports ASPI.

## Pseudocódigo limpo
```c
uint ASPI_Init(void) {
    if (g_aspi.initialized) return 0;

    memset(g_aspi.devices, 0, 8 * sizeof(uint32_t));
    g_aspi.deviceCount = 0;

    if (!HasNativeSPTI()) {                 // FUN_100d405a
        char path[2048];
        BuildPath(path, "wnaspi32.dll");      // FUN_100d1c44
        g_aspi.hDll = LoadLibraryA(path);    // via DAT_101000c0
        if (!g_aspi.hDll) {
            BuildPath(path, sysDir);         // FUN_100d1c86
            BuildPath(path, "wnaspi32.dll");
            g_aspi.hDll = LoadLibraryA(path);
            if (!g_aspi.hDll) {
                BuildPath(path, altDir);
                BuildPath(path, "wnaspi32.dll");
                g_aspi.hDll = LoadLibraryA(path);
                if (!g_aspi.hDll) {
                    ASPI_Cleanup();
                    return 1;
                }
            }
        }
        g_aspi.GetSupportInfo = (fn)GetProcAddress(g_aspi.hDll, "GetASPI32SupportInfo");
        g_aspi.SendCommand     = (fn)GetProcAddress(g_aspi.hDll, "SendASPI32Command");
        if (!g_aspi.GetSupportInfo || !g_aspi.SendCommand) {
            ASPI_Cleanup();
            return 5;
        }
    } else {
        g_aspi.GetSupportInfo = SPTI_GetSupportInfo;   // FUN_100d43b9
        g_aspi.SendCommand     = SPTI_SendCommand;     // LAB_100d43d1
    }

    // LAB_100d3f65
    uint8_t ah = g_aspi.GetSupportInfo();   // retorna status em AH
    if (ah != 1) {
        ASPI_Cleanup();
        return ((uint)ah << 8) | 3;
    }

    for (int host = 0; host < 16; host++) {
        for (int target = 0; target < 12; target++) {
            for (int lun = 0; lun < 8; lun++) {
                int devType = GetDeviceType(host, target, lun); // FUN_100d46a8
                if (devType == 5 || devType == 4) {
                    RegisterDevice(host, target, lun);           // FUN_100d4891
                }
            }
        }
    }

    if (g_aspi.deviceCount > 0) {
        g_aspi.initialized = 1;
        return 0;
    }
    ASPI_Cleanup();
    return 4;
}
```

*Inferências marcadas: nomes de funções/globais, significado dos códigos de retorno, papel de FUN_100d405a como detecção de SPTI e dos valores 4/5 como tipos de dispositivo (CD-ROM/outro). Os offsets e o fluxo de controle são diretos da decompilação.*