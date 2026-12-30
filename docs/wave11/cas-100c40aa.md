# Relatório de `FUN_100c40aa`

## Nome provável
`CD_Init` / `FSOUND_CD_Init` / `InicializarCDRom` **(inferência)**: inicializa o subsistema de CD-ROM/áudio de CD, seleciona um drive e cria uma janela oculta de notificação.

## Assinatura inferida
```c
int InitCD(int *cdDevice);
```
- Retorno: `1` em sucesso, `0` em falha.
- `cdDevice`: ponteiro para estrutura de dispositivo CD **(inferência)**.

## Parâmetros
- `param_1` (`int *`): estrutura de CD de tamanho inferido `0xa4` ints / 656 bytes.
  - `param_1[0]`: índice/letra desejada do drive; só processa se `> 0`.
  - `param_1[1]`: recebe o ID MCI do drive aberto.
  - byte em `param_1 + 0xa0` (offset 640 bytes): zerado ao final em caso de sucesso **(inferência)**.

## Passo a passo
1. Verifica flag global `PTR_DAT_1011b8c4[0x20]`. Se for `'\0'`, define `DAT_101337d8 = 2` e retorna `0`.
2. Zera `MCI_OPEN_PARMS` na pilha e define o tipo de dispositivo como `0x204` (`MCI_DEVTYPE_CD_AUDIO`, **inferência**).
3. Se `_DAT_10137a8c == 0`, procura um drive CD:
   - Testa letras de `'D'` a `'Z'`.
   - Monta nome de raiz do drive usando sufixo global provavelmente `":\\"` **(inferência)**.
   - Chama `mciSendCommand(0, MCI_OPEN, 0x3200, &parms)`.
   - Se sucesso, salva índice em `_DAT_10137a8c`.
   - Se nenhum drive abrir, define `DAT_101337d8 = 0x13` e retorna `0`.
   - Inicializa a estrutura global do drive encontrado por chamadas internas.
4. Se `*param_1 > 0`:
   - Converte `*param_1` em letra de drive (`'A' + valor`).
   - Tenta abrir esse drive via MCI.
   - Em sucesso: salva ID em `param_1[1]`, inicializa a estrutura `param_1` e zera o byte em `param_1 + 0xa0`.
5. Se `DAT_10137a88 == 0`, cria a infraestrutura de notificação:
   - Registra classe de janela `"FMOD_CDROMNOTIFY"` com `WndProc = FUN_100c3e19`.
   - Cria janela oculta `"FSOUND_CD_Driver"`.
   - Se registro ou criação falhar, retorna `0`.
   - Chama provavelmente `ShowWindow(hwnd, SW_HIDE)` **(inferência)**.
6. Retorna `1`.

## Globais e estruturas
- `PTR_DAT_1011b8c4`: ponteiro para configuração; offset `0x20` é flag de CD habilitado **(inferência)**.
- `DAT_101337d8`: código de status/erro (`2`, `0x13`).
- `_DAT_10137a8c`: índice do drive CD selecionado (`3..25`); `0` significa “ainda não selecionado” **(inferência/ambiguidade)**.
- `DAT_10137a88`: HWND da janela oculta de notificação CD.
- `DAT_1011b934`, `DAT_1011b936`: sufixo da raiz do drive, provavelmente `":\\"` **(inferência)**.
- `DAT_1011b930`: buffer temporário com letra de drive derivada de `param_1`.
- `DAT_101337e8`: base do array de estruturas de drive; stride `0xa4` ints.
- `DAT_101337ec`: campo `+1` int da estrutura; recebe o ID MCI **(inferência)**.
- `DAT_10100338`: ponteiro para `mciSendCommand` **(inferência)**.
- `DAT_10100268`: ponteiro para `RegisterClassA` **(inferência)**.
- `DAT_10100264`: ponteiro para `CreateWindowExA` **(inferência)**.
- `DAT_1010027c`: ponteiro para `ShowWindow` **(inferência)**.
- Strings importantes: `"FMOD_CDROMNOTIFY"`, `"FSOUND_CD_Driver"`.

## Chamadas importantes
- `mciSendCommand(0, MCI_OPEN, 0x3200, &parms)` **(inferência)**
- `RegisterClassA`
- `CreateWindowExA(0x88, "FMOD_CDROMNOTIFY", "FSOUND_CD_Driver", 0x8000000, 0,0,0,0,0,0,0,0)` **(inferência)**
- `ShowWindow(hwnd, 0)` **(inferência)**
- Internas: `FUN_100c4018`, `FUN_100c42a2`, `FUN_100c4061`, `FUN_100c42eb`, `FUN_100c3c92`, `FUN_100c3e19`

## Pseudocódigo limpo
```c
int InitCD(int *cd) {
    if (!g_cdEnabledFlag) {               // PTR_DAT_1011b8c4[0x20]
        g_status = 2;                     // DAT_101337d8
        return 0;
    }

    MCI_OPEN_PARMS parms = {0};
    parms.wDeviceType = 0x204;             // MCI_DEVTYPE_CD_AUDIO (inferência)

    // Seleciona um drive CD global, se ainda não selecionado
    if (g_selectedDriveIndex == 0) {       // _DAT_10137a8c
        for (int i = 3; i < 26; i++) {
            char root[4];
            root[0] = (char)('A' + i);
            root[1] = g_driveSuffix0;       // DAT_1011b934 (inferência)
            root[2] = g_driveSuffix1;       // DAT_1011b936 (inferência)
            root[3] = '\0';

            parms.lpstrElementName = root;
            if (mciSendCommand(0, MCI_OPEN, 0x3200, &parms) == 0) {
                g_selectedDriveIndex = i;
                break;
            }
        }

        if (g_selectedDriveIndex == 0) {   // nenhum drive abriu
            g_status = 0x13;
            return 0;
        }

        g_driveStructs[g_selectedDriveIndex].mciDeviceId = parms.wDeviceID;
        InitDriveFields(&g_driveStructs[g_selectedDriveIndex]);
    }

    // Inicializa drive solicitado por parâmetro, se houver
    if (cd != NULL && *cd > 0) {
        char letter = (char)(*cd + 'A');
        g_tmpDriveLetter = letter;          // DAT_1011b930 (inferência)

        parms.lpstrElementName = &g_tmpDriveLetter;
        if (mciSendCommand(0, MCI_OPEN, 0x3200, &parms) == 0) {
            cd[1] = parms.wDeviceID;
            InitDriveFields(cd);
            *(char *)(cd + 0xa0) = '\0';    // offset 640 bytes
        }
    }

    // Cria janela oculta de notificação CD, se necessário
    if (g_cdNotifyHwnd == 0) {             // DAT_10137a88
        WNDCLASS wc = {0};
        wc.style = 3;
        wc.lpfnWndProc = WndProc_CDNotify;  // FUN_100c3e19
        wc.lpszClassName = "FMOD_CDROMNOTIFY";

        if (!RegisterClassA(&wc))
            return 0;

        g_cdNotifyHwnd = CreateWindowExA(
            0x88, "FMOD_CDROMNOTIFY", "FSOUND_CD_Driver",
            0x8000000, 0, 0, 0, 0, 0, 0, 0, 0);

        if (!g_cdNotifyHwnd)
            return 0;

        ShowWindow(g_cdNotifyHwnd, 0);      // SW_HIDE (inferência)
    }

    return 1;
}
```