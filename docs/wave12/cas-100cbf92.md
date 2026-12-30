# Relatório de tradução — `FUN_100cbf92`

## Nome provável (inferência)
`InitDirectXVersion` / `bbInitDirectX` — inicializa o suporte a DirectSound/DirectX e define a versão global disponível.

## Assinatura
```c
void FUN_100cbf92(void);
```
Sem parâmetros; retorno `void`.

## Objetivo (inferência)
Carrega `dsound.dll`, resolve funções do DirectSound, verifica se existe suporte a DirectSound8 e, dependendo disso, tenta identificar se o sistema também possui `d3d9.dll`. O resultado é armazenado em `DAT_1011d6cc`, aparentemente uma versão/nível do DirectX (`7`, `8` ou `9`).

## Passo a passo
1. Verifica se `DAT_10138b88` já é não nulo; se for, não faz nada.
2. Carrega `dsound.dll` em `DAT_10138b88`.
3. Se o byte de flags em `PTR_DAT_1011b8c4[9]` tiver bits `0x30` ativados, carrega também `dsound3d.dll` em `DAT_10138b8c`.
4. Resolve `DirectSoundCreate8` em `DAT_10138bac`.
5. Se `DirectSoundCreate8` não existir, tenta resolver `DirectSoundCreate` em `DAT_10138ba4`.
6. Resolve `DirectSoundEnumerateA` em `DAT_10138ba8`.
7. Chama `FUN_100e709a(DAT_10138b88, DAT_10138bac != 0)`, provavelmente registrando/inicializando o módulo do DirectSound.
8. Se não houver `DirectSoundCreate8`:
   - Carrega `ddraw.dll`.
   - Se existir `DirectDrawCreateEx`, define `DAT_1011d6cc = 7`.
   - Libera `ddraw.dll`.
9. Se houver `DirectSoundCreate8`:
   - Define `DAT_1011d6cc = 8`.
   - Obtém o diretório de sistema em `local_404`.
   - Monta o caminho `local_204` apontando para `d3d9.dll` dentro desse diretório.
   - Tenta carregar/verificar esse arquivo.
   - Se a operação for bem-sucedida, libera o recurso e define `DAT_1011d6cc = 9`.

## Globais e estruturas (offsets/inferências)

| Símbodo (original) | Offset/Endereço | Tipo provável | Significado inferido |
|---|---:|---|---|
| `DAT_101000c0` | `0x101000c0` | ponteiro de função | `LoadLibraryA` (inferência) |
| `DAT_101000c4` | `0x101000c4` | ponteiro de função | `GetProcAddress` (inferência) |
| `DAT_101000c8` | `0x101000c8` | ponteiro de função | `FreeLibrary` (inferência) |
| `DAT_101000d4` | `0x101000d4` | ponteiro de função | `GetSystemDirectoryA` (inferência) |
| `DAT_10138b88` | `0x10138b88` | `HMODULE` | handle de `dsound.dll` |
| `DAT_10138b8c` | `0x10138b8c` | `HMODULE` | handle de `dsound3d.dll` (inferência) |
| `DAT_10138bac` | `0x10138bac` | `FARPROC` | `DirectSoundCreate8` |
| `DAT_10138ba4` | `0x10138ba4` | `FARPROC` | `DirectSoundCreate` |
| `DAT_10138ba8` | `0x10138ba8` | `FARPROC` | `DirectSoundEnumerateA` |
| `DAT_1011d6cc` | `0x1011d6cc` | `int` | versão/nível DirectX detectado (`7`, `8` ou `9`) |
| `PTR_DAT_1011b8c4` | `0x1011b8c4` | ponteiro para estrutura/config | estrutura de opções; byte no offset `+9` contém flags |

## Chamadas importantes

| Chamada | Papel inferido |
|---|---|
| `DAT_101000c0` (`LoadLibraryA`) | carrega DLLs |
| `DAT_101000c4` (`GetProcAddress`) | resolve exports |
| `DAT_101000c8` (`FreeLibrary`) | libera DLL temporária |
| `DAT_101000d4` (`GetSystemDirectoryA`) | obtém diretório de sistema |
| `FUN_100e709a` | inicialização/registro do DirectSound |
| `FUN_100d1c44` | cópia de string/caminho |
| `FUN_100d1c86` | concatenação de nome de arquivo ao caminho |
| `FUN_100d2a2c` | tentativa de carregar/abrir arquivo/DLL |
| `FUN_100d2bbd` | liberação do recurso carregado |

## Pseudocódigo limpo
```c
void FUN_100cbf92(void)
{
    void *loadLibrary = DAT_101000c0;
    void *getProcAddress = DAT_101000c4;
    void *freeLibrary = DAT_101000c8;
    void *getSystemDirectory = DAT_101000d4;

    char systemDir[512];
    char d3d9Path[512];

    if (DAT_10138b88 == 0) {
        DAT_10138b88 = loadLibrary("dsound.dll");

        if ((PTR_DAT_1011b8c4[9] & 0x30) != 0) {
            DAT_10138b8c = loadLibrary("dsound3d.dll");
        }

        DAT_10138bac = getProcAddress(DAT_10138b88, "DirectSoundCreate8");

        if (DAT_10138bac == 0) {
            DAT_10138ba4 = getProcAddress(DAT_10138b88, "DirectSoundCreate");
        }

        DAT_10138ba8 = getProcAddress(DAT_10138b88, "DirectSoundEnumerateA");

        FUN_100e709a(DAT_10138b88, DAT_10138bac != 0);

        if (DAT_10138bac == 0) {
            int ddraw = loadLibrary("ddraw.dll");
            if (ddraw != 0) {
                int directDrawCreateEx = getProcAddress(ddraw, "DirectDrawCreateEx");
                if (directDrawCreateEx != 0) {
                    DAT_1011d6cc = 7;
                }
                freeLibrary(ddraw);
            }
        } else {
            DAT_1011d6cc = 8;

            int len = getSystemDirectory(systemDir, 0x104);
            if (len != 0) {
                FUN_100d1c44(d3d9Path, systemDir);
                FUN_100d1c86(d3d9Path, "d3d9.dll");

                int handle = FUN_100d2a2c(d3d9Path, 0, 0);
                if (handle != 0) {
                    FUN_100d2bbd(handle);
                    DAT_1011d6cc = 9;
                }
            }
        }
    }
}
```