# Relatório de tradução — `FUN_100ac73b`

## Nome provável
**`FSOUND_Mixer_FPU_Init`** — inicialização do mixer em ponto flutuante (FMOD 3.x), inferência baseada na string de arquivo `mixer_fpu...` e na estrutura de inicialização.

## Assinatura provável
```c
int MixerFPU_Init(void);
```
- **Parâmetros:** nenhum.
- **Retorno:** `0` em falha de alocação; provavelmente `1`/`TRUE` em sucesso. O valor alto retornado por Ghidra é artefato de registrador; o byte baixo é `1`.

## Passo a passo
1. Obtém a estrutura de saída/mixer a partir do global `PTR_DAT_100e885c + 0x30`.
2. Aloca um buffer de `0x410` bytes via `FUN_10091c33`, com metadados de depuração.
3. Se a alocação falhar, define `DAT_100feaf4 = 0xC` e retorna `0`.
4. Alinha o ponteiro alocado para 16 bytes e armazena em `DAT_1011e56c`.
5. Preenche uma tabela de 256 `float`:
   - índices `0..127`: `i * constante_1`;
   - índices `128..255`: `(i - 256) * constante_2`.
6. Chama a função apontada por `DAT_100d109c` com handle `iVar1 + 0x10`, constantes `0x1106`, `0x40` e endereço de variável local.
7. Chama a função apontada por `DAT_100d10a0` com o mesmo handle e `0x1106`.
8. Se o byte em `PTR_DAT_100e885c + 0x4D` for não zero, instala `LAB_100ab9c0` em `iVar1 + 0x0C`.
9. Se o byte em `PTR_DAT_100e885c + 0x4E` for não zero, instala `LAB_100aaa93` em `iVar1 + 0x14`.
10. Calcula `DAT_1010aad0 = (*(PTR_DAT_100e885c + 0x38) << 7) / 0xAC44`.
11. Calcula `_DAT_1011e570 = _DAT_100d14a8 / (float)DAT_1010aad0`.
12. Retorna sucesso (`1`).

## Globais e estruturas (offsets)

### Global `PTR_DAT_100e885c` — estrutura de sistema de áudio, inferência
| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x30` | `int`/ponteiro | ponteiro para estrutura de mixer/saída (`iVar1`) |
| `+0x38` | `int` | valor usado no cálculo da taxa/tamanho de bloco (`<< 7 / 0xAC44`) |
| `+0x4D` | `byte` | flag; se ativo instala rotina em `iVar1 + 0x0C` |
| `+0x4E` | `byte` | flag; se ativo instala rotina em `iVar1 + 0x14` |

### Estrutura apontada por `iVar1` — mixer/saída, inferência
| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x0C` | ponteiro de função | rotina de mixagem instalada condicionalmente (`LAB_100ab9c0`) |
| `+0x10` | handle/ponteiro | passado para funções de baixo nível |
| `+0x14` | ponteiro de função | rotina de mixagem instalada condicionalmente (`LAB_100aaa93`) |

### Outros globais
| Global | Papel |
|---|---|
| `DAT_1011e568` | buffer bruto alocado |
| `DAT_1011e56c` | buffer alinhado a 16 bytes |
| `DAT_1010aad0` | inteiro calculado (provável tamanho de bloco de mixagem) |
| `_DAT_1011e570` | `float` calculado (provável passo/incremento) |
| `_DAT_100d391c` | constante float para a primeira metade da tabela |
| `_DAT_100d3918` | constante float para a segunda metade da tabela |
| `_DAT_100d14a8` | constante float usada no cálculo final |
| `DAT_100feaf4` | código de erro (`0xC` na falha de alocação) |
| `DAT_100d109c` | ponteiro de função de baixo nível |
| `DAT_100d10a0` | ponteiro de função de baixo nível |
| `LAB_100ab9c0` | rotina de mixagem otimizada, inferência |
| `LAB_100aaa93` | rotina de mixagem otimizada, inferência |

## Chamadas importantes
- `FUN_10091c33(0, 0x410, arquivo+1, 0x41)` — alocador com informação de depuração, inferência.
- `(*DAT_100d109c)(handle, 0x1106, 0x40, &local)` — chamada de baixo nível, provável configuração/consulta do dispositivo ou mixer.
- `(*DAT_100d10a0)(handle, 0x1106)` — chamada de baixo nível complementar.

## Pseudocódigo limpo
```c
int MixerFPU_Init(void)
{
    MixerState *mixer = *(MixerState **)(g_audioSystem + 0x30);

    g_fpuBufferRaw = AllocDebug(0, 0x410, "mixer_fpu...", 0x41);
    if (g_fpuBufferRaw == 0) {
        g_lastError = 0xC;
        return 0;
    }

    g_fpuBuffer = (g_fpuBufferRaw + 0xF) & ~0xF;

    for (int i = 0; i < 0x100; i++) {
        float value;
        if (i < 0x80) {
            value = (float)i * CONST_1;
        } else {
            value = (float)(i - 0x100) * CONST_2;
        }
        g_fpuBuffer[i] = value;
    }

    int local = 0;
    g_lowLevelFn1(mixer->handle, 0x1106, 0x40, &local);
    g_lowLevelFn2(mixer->handle, 0x1106);

    if (g_audioSystem[0x4D] != 0) {
        mixer->mixFn1 = MixerRoutine_A; // LAB_100ab9c0
    }
    if (g_audioSystem[0x4E] != 0) {
        mixer->mixFn2 = MixerRoutine_B; // LAB_100aaa93
    }

    g_mixBlockCount = (g_audioSystem->mixRate << 7) / 0xAC44;
    g_mixStep = CONST_3 / (float)g_mixBlockCount;

    return 1;
}
```