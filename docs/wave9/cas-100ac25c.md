# Relatório de análise de `FUN_100ac25c`

## Nome provável (inferência)
Inicialização do runtime/módulos do Blitz3D, equivalente a algo como `bbInitBlitz3D` / `Blitz3D_Init`.  
A função usa um contador estático para garantir inicialização única, preenche uma tabela de ponteiros de função, cria um objeto pequeno e carrega plugins `.fip` de diretórios configurados.

## Assinatura observada
```c
void FUN_100ac25c(int param_1);
```

Assinatura sugerida:
```c
void Blitz3D_Init(int loadPlugins);
```

## Parâmetros
- `param_1`: flag de carregamento de plugins (inferência).
  - Se for `0`, a função percorre os diretórios de plugins e carrega bibliotecas encontradas.
  - Se for diferente de `0`, pula a etapa de scan de plugins.
  - Internamente é reutilizado como índice do loop.

## Comportamento passo a passo
1. Lê e incrementa `DAT_101337a4`, usado como contador de inicialização.
2. Executa a inicialização pesada apenas na primeira chamada, quando o valor anterior era `0`.
3. Preenche uma grande tabela de ponteiros de função em `0x101336xx`, provavelmente a tabela de despacho do runtime/Blitz3D.
4. Aloca um objeto de `0x14` bytes com `operator_new`; se a alocação falhar, grava `0` em `DAT_101337a0`; caso contrário chama `FUN_100ac105`.
5. Registra vários módulos internos via `FUN_100ac125`, passando ponteiros de laboratório/funções `LAB_...` e zeros.
6. Se `param_1 == 0` e existirem diretórios de plugins (`DAT_101179d4 > 0`):
   - Itera o array de diretórios em `PTR_DAT_101179cc`.
   - Monta padrão de busca com `FUN_100a41f0` + `FUN_100a4200`, provavelmente `diretório\*.fip`.
   - Usa `FUN_100f84d9` como `FindFirstFile`.
   - Para cada arquivo encontrado:
     - Reconstrói o caminho completo.
     - Carrega a DLL via ponteiro dinâmico `DAT_101000c0`, provavelmente `LoadLibraryA`.
     - Obtém a exportação `_Init` via `DAT_101000c4`, provavelmente `GetProcAddress`.
     - Se a exportação não existir, descarrega a DLL via `DAT_101000c8`, provavelmente `FreeLibrary`.
     - Se existir, registra o módulo via `FUN_100ac125(initProc, hModule, 0, 0, 0, 0)`.
   - Continua com `FUN_100f85a6` (`FindNextFile`) até `-1`.
   - Fecha a busca com `FUN_100f866e` (`FindClose`).
7. Retorna.

## Globais e estruturas relevantes

| Endereço / símbodo | Tipo inferido | Uso |
|---|---|---|
| `DAT_101337a4` | `int` | Contador de inicialização/refcount; inicialização ocorre quando valor anterior é `0`. |
| `DAT_101337a0` | `void*` / objeto | Ponteiro para objeto alocado de `0x14` bytes. |
| `DAT_101336b8` .. `DAT_101337a0` | tabela de `void*`/funções | Tabela de despacho do runtime; preenchida com `FUN_100ab...`, `FUN_100b0...` e `LAB_...`. |
| `PTR_DAT_101179cc` | `char**` | Array de diretórios onde procurar plugins. |
| `DAT_101179d4` | `int` | Quantidade de diretórios de plugins. |
| `DAT_101000c0` | ponteiro de função | Provável `LoadLibraryA`. |
| `DAT_101000c4` | ponteiro de função | Provável `GetProcAddress`. |
| `DAT_101000c8` | ponteiro de função | Provável `FreeLibrary`. |
| `s___fip_101179ec` | string | Wildcard de plugins, provavelmente `*.fip`. |
| `s__Init_8_101179e4` | string | Nome da exportação procurada nas DLLs, `_Init`. |

Observação: os offsets exatos de cada campo da tabela `0x101336xx` não estão semanticamente nomeados no decompilado; a lista completa de atribuições foi preservada na função original.

## Chamadas importantes
- `FUN_100ac105`: construtor/inicializador do objeto de `0x14` bytes.
- `FUN_100ac125`: registro de módulo/callback; chamado tanto para módulos internos quanto para plugins carregados.
- `FUN_100a41f0`: cópia de string para buffer local, provável `strcpy`.
- `FUN_100a4200`: concatenação de string, provável `strcat`.
- `_strncat`: concatena nome de arquivo ao caminho.
- `FUN_100f84d9`: busca primeiro arquivo, provável `FindFirstFileA`.
- `FUN_100f85a6`: busca próximo arquivo, provável `FindNextFileA`.
- `FUN_100f866e`: fecha handle de busca, provável `FindClose`.
- `operator_new(0x14)`: alocação do objeto central.
- Indireções `*DAT_101000c0`, `*DAT_101000c4`, `*DAT_101000c8`: carregamento dinâmico de DLLs e resolução de símbodo `_Init`.

## Pseudocódigo limpo

```c
void Blitz3D_Init(int loadPlugins)  // nome inferido
{
    int previousCount = g_initCounter;
    g_initCounter++;

    if (previousCount == 0) {
        // Preenche tabela de despacho do runtime
        g_dispatchTable.fn... = FUN_100ab...;
        // ... demais atribuições da tabela ...

        void* obj = operator_new(0x14);
        g_mainObject = (obj != NULL) ? FUN_100ac105(obj) : 0;

        // Módulos internos
        RegisterModule(LAB_100af082, 0, 0, 0, 0, 0);
        RegisterModule(LAB_100aedb4, 0, 0, 0, 0, 0);
        RegisterModule(LAB_100ae6fe, 0, 0, 0, 0, 0);
        RegisterModule(LAB_100ae0b1, 0, 0, 0, 0, 0);
        RegisterModule(LAB_100adab7, 0, 0, 0, 0, 0);
        RegisterModule(LAB_100acdae, 0, 0, 0, 0, 0);

        if (loadPlugins == 0 && g_pluginDirCount > 0) {
            char** dirs = g_pluginDirs;

            for (int i = 0; i < g_pluginDirCount; i++) {
                char path[460];
                char foundName[260];
                WIN32_FIND_DATA-like findData; // inferência

                strcpy(path, dirs[i]);
                strcat(path, "*.fip"); // inferência

                HANDLE hFind = FindFirstFile(path, &findData);
                if (hFind != INVALID_HANDLE_VALUE) {
                    do {
                        strcpy(path, dirs[i]);
                        strncat(path, foundName, 0x1CC);

                        HMODULE hModule = LoadLibraryA(path); // inferência
                        if (hModule != NULL) {
                            FARPROC initProc = GetProcAddress(hModule, "_Init"); // inferência
                            if (initProc == NULL) {
                                FreeLibrary(hModule); // inferência
                            } else {
                                RegisterModule(initProc, hModule, 0, 0, 0, 0);
                            }
                        }

                        int result = FindNextFile(hFind, &findData);
                    } while (result != -1);

                    FindClose(hFind);
                }

                loadPlugins++; // reutilizado como índice
                dirs++;
            }
        }
    }
}
```