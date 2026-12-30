# Relatório de tradução – `FUN_1007fde6`

## Nome provável
`bbInitTimeZone` / `AtualizarFusoHorario` *(inferência: inicializa/atualiza o fuso horário global a partir da variável `TZ` ou do sistema; nome original não recuperável)*.

## Assinatura
```c
void FUN_1007fde6(void);
```
- Parâmetros: nenhum.
- Retorno: `void`.

## Visão geral
A função sincroniza as variáveis globais de fuso horário do runtime. Primeiro tenta ler uma configuração externa (provável variável de ambiente `TZ`, via `FUN_10076e61`). Se não houver configuração, consulta o fuso horário do sistema operacional (provável `GetTimeZoneInformation`) e converte os nomes wide para multibyte. Se houver configuração `TZ`, faz parse manual do texto.

## Passo a passo
1. Entra em seção crítica de id `0xc` (`FUN_1007ac83`).
2. Reseta marcadores globais `DAT_100e5ba8`, `DAT_100e5b98` para `-1` e `DAT_100fe970` para `0`.
3. Tenta obter string de configuração em `_Str1 = FUN_10076e61(&DAT_100d2bc4)`.
4. **Se não houver string (`_Str1 == NULL`)**:
   - Sai da seção crítica.
   - Chama `(*DAT_100d1150)(&DAT_100fe978)`, provável `GetTimeZoneInformation`.
   - Se retorno for `-1`, retorna sem alterar mais nada.
   - Define `DAT_100fe970 = 1` (modo sistema).
   - `DAT_100e5b00 = Bias_do_sistema * 60` (offset base em segundos).
   - Se `StandardDate.wMonth != 0`, soma `StandardBias * 60`.
   - Se não houver horário de verão válido (`DaylightDate.wMonth == 0` ou `DaylightBias == 0`):
     - `DAT_100e5b04 = 0`
     - `DAT_100e5b08 = 0`
   - Caso contrário:
     - `DAT_100e5b04 = 1`
     - `DAT_100e5b08 = (DaylightBias - StandardBias) * 60`
   - Converte `StandardName` (wide) para multibyte em `*PTR_DAT_100e5b8c`; se falhar ou usar caractere padrão, esvazia o buffer.
   - Converte `DaylightName` (wide) para multibyte em `*PTR_DAT_100e5b90`; se sucesso sem caractere padrão, garante terminador em `[0x3f]`, senão esvazia.
5. **Se houver string (`_Str1 != NULL`)**:
   - Se a string não for vazia e for diferente da última salva em `DAT_100fea24`:
     - Libera a string anterior (`FUN_10079cd3`).
     - Aloca cópia e salva em `DAT_100fea24`.
     - Sai da seção crítica.
     - Copia até 3 caracteres para `*PTR_DAT_100e5b8c` (nome padrão).
     - Parseia offset no formato `[+/-]horas[:minutos[:segundos]]`.
     - `DAT_100e5b00 = horas * 3600 + minutos * 60 + segundos`, com sinal conforme o sinal inicial.
     - Se após o offset houver texto não nulo:
       - `DAT_100e5b04 = primeiro caractere restante` (qualquer valor não zero ativa DST).
       - Copia até 3 caracteres para `*PTR_DAT_100e5b90` (nome do horário de verão).
       - Retorna.
     - Caso contrário, esvazia `*PTR_DAT_100e5b90`.
   - Se a string for vazia ou igual à cache, apenas sai da seção crítica.

## Globais e estruturas relevantes

### Estrutura provável: `TIME_ZONE_INFORMATION` (Windows), base em `DAT_100fe978`
| Offset | Símbodo code | Campo provável |
|---|---:|---|
| `+0x00` | `DAT_100fe978` | `Bias` (minutos) |
| `+0x04` | `DAT_100fe97c` | `StandardName[32]` (wide) |
| `+0x44` | `DAT_100fe9bc` | `StandardDate` (SYSTEMTIME) |
| `+0x46` | `DAT_100fe9be` | `StandardDate.wMonth` |
| `+0x54` | `DAT_100fe9cc` | `StandardBias` |
| `+0x58` | `DAT_100fe9d0` | `DaylightName[32]` (wide) |
| `+0x98` | `DAT_100fea10` | `DaylightDate` (SYSTEMTIME) |
| `+0x9a` | `DAT_100fea12` | `DaylightDate.wMonth` |
| `+0xa8` | `DAT_100fea20` | `DaylightBias` |

### Globais de fuso
| Símbodo code | Uso provável |
|---|---|
| `DAT_100e5b00` | Offset base do fuso em segundos |
| `DAT_100e5b04` | Flag/presença de horário de verão (`0` = desativado) |
| `DAT_100e5b08` | Ajuste de horário de verão em segundos |
| `PTR_DAT_100e5b8c` | Ponteiro para buffer do nome padrão (até 63 chars + nulo) |
| `PTR_DAT_100e5b90` | Ponteiro para buffer do nome de verão (até 63 chars + nulo) |
| `DAT_100e5ba8` | Marcador global resetado para `-1` *(inferência: cache/estado)* |
| `DAT_100e5b98` | Marcador global resetado para `-1` *(inferência: cache/estado)* |
| `DAT_100fe970` | Flag de uso da configuração do sistema (`1` no ramo sistema) |
| `DAT_100fea24` | Cache da última string `TZ` processada |
| `DAT_100fe7f8` | Argumento de página de código/global passado a `WideCharToMultiByte` *(inferência)* |

## Chamadas importantes
| Chamada | Papel provável |
|---|---|
| `FUN_1007ac83(0xc)` / `FUN_1007ace4(0xc)` | Entrada/saída de seção crítica de id 12 *(inferência)* |
| `FUN_10076e61(&DAT_100d2bc4)` | Leitura de configuração/ambiente, provável `getenv("TZ")` |
| `FUN_10079cd3(...)` | Liberação de memória da string anterior |
| `_malloc`, `_strlen`, `_strcmp`, `_strncpy` | Manipulação de strings/CRT |
| `FUN_10076d50(...)` | Cópia de string (provável `strcpy`) |
| `FUN_10076f2d(...)` | Conversão de prefixo numérico para inteiro (provável `atoi`/`strtol`) |
| `(*DAT_100d1150)(&DAT_100fe978)` | Provável `GetTimeZoneInformation` |
| `(*DAT_100d1140)(...)` | Provável `WideCharToMultiByte`, conversão dos nomes de fuso |

## Pseudocódigo limpo
```c
void AtualizarFusoHorario(void) {
    EnterCriticalSection(12);

    g_timezoneMarker1 = -1;
    g_timezoneMarker2 = -1;
    g_usandoSistema = 0;

    char *tz = LerConfigOuAmbiente(&g_nomeVarTZ); // provável getenv("TZ")

    if (tz == NULL) {
        LeaveCriticalSection(12);

        DWORD r = GetTimeZoneInformation(&g_tzInfo); // inferência
        if (r == (DWORD)-1) return;

        g_usandoSistema = 1;
        g_offsetBaseSegundos = g_tzInfo.Bias * 60;

        if (g_tzInfo.StandardDate.wMonth != 0) {
            g_offsetBaseSegundos += g_tzInfo.StandardBias * 60;
        }

        if (g_tzInfo.DaylightDate.wMonth == 0 || g_tzInfo.DaylightBias == 0) {
            g_temHorarioVerao = 0;
            g_ajusteVeraoSegundos = 0;
        } else {
            g_temHorarioVerao = 1;
            g_ajusteVeraoSegundos = (g_tzInfo.DaylightBias - g_tzInfo.StandardBias) * 60;
        }

        // StandardName wide -> multibyte
        int usadoPadrao = 0;
        int ok = WideCharToMultiByte(g_codePage, 0x220,
                                     g_tzInfo.StandardName, -1,
                                     g_nomeFusoPadrao, 0x3f, NULL, &usadoPadrao);
        if (ok == 0 || usadoPadrao != 0) {
            g_nomeFusoPadrao[0] = '\0';
        } else {
            g_nomeFusoPadrao[0x3f] = '\0';
        }

        // DaylightName wide -> multibyte
        ok = WideCharToMultiByte(g_codePage, 0x220,
                                 g_tzInfo.DaylightName, -1,
                                 g_nomeFusoVerao, 0x3f, NULL, &usadoPadrao);
        if (ok != 0 && usadoPadrao == 0) {
            g_nomeFusoVerao[0x3f] = '\0';
        } else {
            g_nomeFusoVerao[0] = '\0';
        }
        return;
    }

    if (tz[0] != '\0' &&
        (g_tzCache == NULL || strcmp(tz, g_tzCache) != 0)) {

        LiberarString(g_tzCache);
        g_tzCache = malloc(strlen(tz) + 1);
        if (g_tzCache != NULL) {
            CopiarString(g_tzCache, tz);

            LeaveCriticalSection(12);

            strncpy(g_nomeFusoPadrao, tz, 3);
            g_nomeFusoPadrao[3] = '\0';

            char *p = tz + 3;
            char sinal = *p;
            if (sinal == '-') p = tz + 4;

            int horas = ConverterInteiro(p);
            g_offsetBaseSegundos = horas * 3600;

            // avança por '+' e dígitos
            while (*p == '+' || (*p > '/' && *p < ':')) p++;

            if (*p == ':') {
                p++;
                int minutos = ConverterInteiro(p);
                g_offsetBaseSegundos += minutos * 60;
                while (*p > '/' && *p < ':') p++;

                if (*p == ':') {
                    p++;
                    int segundos = ConverterInteiro(p);
                    g_offsetBaseSegundos += segundos;
                    while (*p > '/' && *p < ':') p++;
                }
            }

            if (sinal == '-') {
                g_offsetBaseSegundos = -g_offsetBaseSegundos;
            }

            g_temHorarioVerao = (int)*p; // qualquer valor não nulo ativa
            if (g_temHorarioVerao != 0) {
                strncpy(g_nomeFusoVerao, p, 3);
                g_nomeFusoVerao[3] = '\0';
                return;
            }

            g_nomeFusoVerao[0] = '\0';
        }
    } else {
        LeaveCriticalSection(12);
    }

    return;
}
```