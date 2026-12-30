# Relatório de tradução — `FUN_1003ddc0`

## Nome provável
**`bbSystemProperty` / `SystemProperty$`** — retorna uma propriedade do sistema como string Blitz3D.

**Inferência:** a função recebe um buffer de saída (`param_1`) e um nome de propriedade (`param_2`), compara com chaves conhecidas (`"CPU"`, `"OS"`, `"appdir"`, `"windowsdir"` e provavelmente `"systemdir"`), preenche o buffer com o valor correspondente e o retorna.

---

## Parâmetros
- `param_1`: `char *` — buffer/objeto de string de saída.
- `param_2`: propriedade solicitada. A assinatura aparece como `undefined4`, mas é usada como string/chave de comparação; provavelmente `BBStr*` ou `char*` no runtime Blitz3D.

## Retorno
- `param_1`, após ser preenchido com o valor da propriedade.

---

## Passo a passo
1. Inicializa manipulação de exceções e um objeto string auxiliar local (`FUN_100561d0`).
2. Compara `param_2` com a chave provável `"CPU"` (`DAT_10111ac4`).
   - Se igual, define o resultado como `"Intel"` (`s_Intel_10111abc`).
3. Se não for `"CPU"`, compara com a chave provável `"OS"` (`DAT_10111ab8`).
   - Chama `GetVersionExA` (`DAT_101000e0`) com `OSVERSIONINFOA`.
   - Mapeia versão do Windows:
     - Major `3`, minor `0x33` → Windows NT 3.51 (nome do símbolo aparece como `Windows_NT_3_1`, mas o minor `0x33` corresponde a NT 3.51; **inferência**).
     - Major `4`, minor `0` → Windows 95.
     - Major `4`, minor `10` → Windows 98.
     - Major `4`, minor `90` → Windows ME.
     - Major `5`, minor `0` → Windows 2000.
     - Major `5`, minor `1` → Windows XP.
4. Se não for `"OS"`, compara com `"appdir"`.
   - Chama provavelmente `GetModuleFileNameA` (`DAT_101000dc`) para obter o caminho do executável.
   - Copia o caminho para o buffer de saída.
   - Remove o nome do executável, mantendo apenas o diretório.
   - Garante barra final `\`.
5. Se não for `"appdir"`, compara com `"windowsdir"`.
   - Chama provavelmente `GetWindowsDirectoryA` (`DAT_101000d8`).
   - Copia o diretório do Windows para o buffer.
6. Caso contrário, há ramo adicional/truncado no código fornecido; provavelmente trata `"systemdir"` ou valor padrão/erro.
7. Libera objetos temporários e retorna `param_1`.

---

## Globais e estruturas relevantes

### Chaves de propriedade (inferidas)
| Símbodo | Provável conteúdo |
|---|---|
| `DAT_10111ac4` | `"CPU"` |
| `DAT_10111ab8` | `"OS"` |
| `s_appdir_10111a60` | `"appdir"` |
| `s_windowsdir_10111a54` | `"windowsdir"` |

### Strings de resultado
| Símbodo | Conteúdo provável |
|---|---|
| `s_Intel_10111abc` | `"Intel"` |
| `s_Windows_NT_3_1_10111a68` | nome de versão NT |
| `s_Windows_95_10111a78` | `"Windows 95"` |
| `s_Windows_98_10111a84` | `"Windows 98"` |
| `s_Windows_ME_10111a90` | `"Windows ME"` |
| `s_Windows_2000_10111a9c` | `"Windows 2000"` |
| `s_Windows_XP_10111aac` | `"Windows XP"` |

### Ponteiros de função (inferidos)
| Símbodo | Provável API |
|---|---|
| `DAT_101000e0` | `GetVersionExA` |
| `DAT_101000dc` | `GetModuleFileNameA` |
| `DAT_101000d8` | `GetWindowsDirectoryA` |

### Estrutura
- `OSVERSIONINFOA`:
  - `dwOSVersionInfoSize = 0x94`
  - `dwMajorVersion`
  - `dwMinorVersion`
  - `dwBuildNumber`
  - `dwPlatformId`
  - `szCSDVersion[128]`

---

## Funções auxiliares importantes
- `FUN_1000322d`: comparação/procura de strings; retorno `0` indica igualdade (inferência).
- `FUN_10001fd0`, `FUN_100021fe`, `FUN_1000229a`, `FUN_10001e54`, `FUN_10004020`: manipulação de strings Blitz3D (release, append, cópia, construção).
- `FUN_1001bcc0`: busca de caractere em string Blitz3D (usado para localizar última `\`).
- `FUN_10001b28`: alocação/construção auxiliar de string.
- `FUN_100561d0`: inicialização de objeto string local.

---

## Pseudocódigo limpo

```c
char *SystemProperty(char *out, const char *property) {
    // property == "CPU"
    if (StrEqual(property, "CPU")) {
        *out = savedSeparator;          // valor local preservado
        ReleaseString(out);
        AppendString(out, "Intel");
        return out;
    }

    // property == "OS"
    if (StrEqual(property, "OS")) {
        OSVERSIONINFOA vi;
        vi.dwOSVersionInfoSize = sizeof(vi);

        if (GetVersionExA(&vi)) {
            switch (vi.dwMajorVersion) {
                case 3:
                    if (vi.dwMinorVersion == 0x33) {
                        SetString(out, "Windows NT 3.51"); // nome exato inferido
                    }
                    break;
                case 4:
                    if (vi.dwMinorVersion == 0)   SetString(out, "Windows 95");
                    if (vi.dwMinorVersion == 10)   SetString(out, "Windows 98");
                    if (vi.dwMinorVersion == 90)   SetString(out, "Windows ME");
                    break;
                case 5:
                    if (vi.dwMinorVersion == 0)    SetString(out, "Windows 2000");
                    if (vi.dwMinorVersion == 1)    SetString(out, "Windows XP");
                    break;
            }
        }
        return out;
    }

    // property == "appdir"
    if (StrEqual(property, "appdir")) {
        char path[MAX_PATH];

        if (GetModuleFileNameA(NULL, path, MAX_PATH)) {
            CopyToBlitzString(out, path);
            TrimToDirectory(out); // remove nome do executável
            EnsureTrailingBackslash(out);
        }
        return out;
    }

    // property == "windowsdir"
    if (StrEqual(property, "windowsdir")) {
        char path[MAX_PATH];

        if (GetWindowsDirectoryA(path, MAX_PATH)) {
            CopyToBlitzString(out, path);
            EnsureTrailingBackslash(out);
        }
        return out;
    }

    // Ramo truncado no código fornecido:
    // provavelmente "systemdir" ou tratamento padrão.
    return out;
}
```

**Observação:** nomes exatos de chaves e APIs são inferências baseadas em padrões de chamada e strings visíveis; o código fornecido está truncado no último ramo.