# Relatório de tradução — `FUN_1009e1eb`

## 1. Nome provável

**`AtualizarCanaisModulo` / `ProcessarLinhaDoPattern`**  
*(inferência: processa uma linha de pattern de um player de módulo/tracker, aplicando comandos de efeito e atualizando vozes de áudio.)*

---

## 2. Assinatura provável

```c
void AtualizarCanaisModulo(PlayerModulo *player);
```

- `param_1`: ponteiro para o estado principal do player/mixer de módulo.

---

## 3. Resumo funcional

A função processa **uma linha de pattern** para **todos os canais** do módulo. Para cada canal:

1. Calcula o endereço dos 5 bytes da linha atual do pattern.
2. Lê o índice de amostra e resolve o ponteiro da amostra.
3. Lê o comando de efeito (`bVar3`) e o parâmetro (`bVar4`).
4. Atualiza o nó de voz principal do canal:
   - período/nota;
   - volume;
   - flags de processamento;
   - comandos especiais de tracker.
5. Percorre a lista de vozes do canal e aplica as alterações ao áudio:
   - troca de amostra;
   - volume;
   - pan;
   - frequência;
   - parada de voz, se necessário.

---

## 4. Estruturas e offsets inferidos

### 4.1 Estado do player (`param_1`)

| Offset | Tipo provável | Uso |
|---|---:|---|
| `0x114` | `int *` | Tabela de patterns/tracks. |
| `0x118` | `char **` | Tabela de amostras; indexada por `canal.indiceAmostra`. |
| `0x120` | `CanalEstado *` | Array de estados de canal; tamanho de cada entrada `0x6C`. |
| `0x13C` | `int` | Quantidade máxima de amostras válidas. |
| `0x140` | `int` | Quantidade de canais. |
| `0x494` | `int` | Multiplicador usado no cálculo de volume. |
| `0x5B0` | `int` | Contador de ticks/linha, usado em efeitos temporizados. |
| `0x5BC` | `int` | Índice/offset da linha atual do pattern. |
| `0x5C0` | `int` | Base/índice usado para obter o pattern atual. |
| `0x5DC` | `int` | Limite usado para decidir roubo/parada de voz. |
| `0x5E0` | `int` | Limite de volume acumulado (`volume + pan`). |

### 4.2 Estado do canal (`CanalEstado`, tamanho `0x6C`)

| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x08` | `Voz *` | Cabeça da lista circular de vozes; valor igual ao próprio endereço representa lista vazia. |
| `+0x10` | `byte` | Índice da amostra do canal. |
| `+0x11` | `byte` | Nota base do canal. |
| `+0x14` | `int` | Período base usado em portamento. |

### 4.3 Nó de voz (`Voz`)

| Índice/Campo | Offset | Tipo provável | Uso |
|---|---:|---|---|
| `[0]` | `0x00` | `Voz *` | Próximo nó na lista circular. |
| `[2]` | `0x08` | `void *` | Ponteiro para slot/objeto de áudio. |
| `[4]` | `0x10` | `int` | Handle/valor de áudio em cache. |
| `[6]` byte | `0x18` | `byte` | Flags de processamento. |
| `[7]` | `0x1C` | `int` | Período atual. |
| `[8]` | `0x20` | `int` | Volume. |
| `[9]` byte | `0x24` | `byte` | Volume do canal/linha. |
| `[10]` | `0x28` | `int` | Valor auxiliar, provavelmente pan ou volume fino. |
| `[11]` | `0x2C` | `int` | Delta de período para portamento. |

### 4.4 Flags em `Voz.flags` (offset `+0x18`)

| Bit | Valor | Significado provável |
|---|---:|---|
| `0x01` | período alterado |
| `0x02` | volume alterado |
| `0x04` | pan/valor auxiliar alterado |
| `0x08` | retrigger/troca de amostra |
| `0x20` | parar/roubar voz |

---

## 5. Passo a passo

1. Calcula o endereço da linha atual:
   - obtém índice de pattern a partir de `param_1 + 0x5C0`;
   - obtém base de patterns em `param_1 + 0x114`;
   - soma deslocamento de linha: `linhaAtual * canais * 5`.

2. Se o endereço for válido e houver canais:
   - inicia `pbVar7` em `dadosLinha + 4`;
   - para cada canal:
     - calcula `canal = param_1 + 0x120 + i * 0x6C`;
     - resolve amostra:
       - se índice válido, `amostra = tabelaAmostras[indice]`;
       - senão usa `"Invalid Sample"`.
     - obtém nó principal da lista de vozes:
       - se lista vazia, usa nó global padrão.
     - zera `deltaPeriodo`, `volumeAux`, flags.
     - lê:
       - `cmd = pbVar7[-1]`;
       - `param = *pbVar7`;
       - `paramAlto = param >> 4`;
       - `paramBaixo = param & 0x0F`.
     - processa `cmd`:
       - `0`: arpeggio/portamento de nota, se parâmetro não zero.
       - `1`: portamento de período para cima.
       - `2`: portamento de período para baixo.
       - `3`: comando de tone portamento/ligação.
       - `4`: vibrato.
       - `5`: tone portamento + slide de volume.
       - `6`: vibrato + slide de volume.
       - `7`: tremolo.
       - `10 (0xA)`: slide de volume.
       - `14 (0xE)`: comandos estendidos:
         - `E9`: retrigger condicional.
         - `EC`: note cut.
         - `ED`: note delay.
       - outros valores seguem funções específicas.
     - para `cmd == 6`, também aplica slide de volume após note on.
     - percorre a lista circular de vozes do canal:
       - limpa flag de período se `periodo + deltaPeriodo == 0`;
       - marca flag de parada se volume acumulado estiver abaixo do limite e houver condição de roubo;
       - se flag de retrigger ativa, troca amostra;
       - se flag de volume ativa, recalcula volume;
       - se flag auxiliar ativa, aplica pan/valor auxiliar;
       - se flag de período ativa, aplica frequência;
       - se flag de parada ativa, para a voz.
     - avança para o próximo canal:
       - `i++`;
       - `canal += 0x6C`;
       - `pbVar7 += 5`.

---

## 6. Comandos de efeito reconhecidos (inferência)

| `cmd` | Provável efeito de tracker |
|---:|---|
| `0` | Arpeggio |
| `1` | Portamento up |
| `2` | Portamento down |
| `3` | Tone portamento |
| `4` | Vibrato |
| `5` | Tone portamento + volume slide |
| `6` | Vibrato + volume slide |
| `7` | Tremolo |
| `10 (0xA)` | Volume slide |
| `14 (0xE)` | Comandos estendidos |
| `E9` | Retrigger note |
| `EC` | Note cut |
| `ED` | Note delay |

---

## 7. Chamadas importantes

| Função | Papel provável |
|---|---|
| `FUN_1009c3d9(iVar6)` | Encerra/limpa nota ou canal. |
| `FUN_1009daf2(nota, amostra+0x144)` | Converte nota em período/frequência. |
| `FUN_1009db0a(iVar6)` | Dispara nota / note on. |
| `FUN_1009db93(iVar6)` | Processa tremolo. |
| `FUN_1008cfcd(player, canal)` | Aloca/obtém nó de voz. |
| `FUN_10088d06()` | Retorna quantidade/estado de vozes ativas. |
| `FUN_10089ccd(slot+8, amostra)` | Associa amostra à voz. |
| `FUN_10089fa6(handle, volume)` | Define volume da voz. |
| `FUN_1008a162(handle, valor)` | Define pan/valor auxiliar. |
| `FUN_10089da9(handle, freq)` | Define frequência da voz. |
| `FUN_10089cfd(handle)` | Para a voz. |
| `__ftol()` | Converte float para inteiro. |

---

## 8. Pseudocódigo limpo

```c
void AtualizarCanaisModulo(PlayerModulo *p) {
    int idxPattern = *(unsigned char *)(
        *(int *)(p + 0x5C0) + 0x4A5 + (int)p
    );

    int *tabelaPatterns = *(int **)(p + 0x114);
    int baseLinha = tabelaPatterns[1 + idxPattern * 2]; // inferência: entrada de 8 bytes

    int dadosLinha = baseLinha + *(int *)(p + 0x5BC) * *(int *)(p + 0x140) * 5;

    if (dadosLinha == 0) return;
    if (*(int *)(p + 0x140) <= 0) return;

    unsigned char *pb = (unsigned char *)(dadosLinha + 4);
    int iCanal = 0;

    do {
        CanalEstado *canal = (CanalEstado *)((char *)p + 0x120 + iCanal * 0x6C);

        int idxAmostra = canal->indiceAmostra;
        char *amostra;

        if (idxAmostra < *(int *)(p + 0x13C))
            amostra = ((char **)(p + 0x118))[idxAmostra];
        else
            amostra = "Invalid Sample";

        Voz *voz = canal->listaVozes;
        Voz *cabecaLista = &canal->listaVozes;

        if (voz == cabecaLista)
            voz = &vozPadraoGlobal;

        voz->deltaPeriodo = 0;
        voz->volumeAux = 0;
        voz->flags = 0;

        unsigned char cmd = pb[-1];
        unsigned char param = *pb;
        unsigned char paramAlto = param >> 4;
        unsigned char paramBaixo = param & 0x0F;

        if (cmd < 6) {
            if (cmd == 5) {
                EncerrarOuLimparCanal(canal);
                goto aplicar_volume_slide;
            }

            if (cmd == 0) {
                if (param != 0) {
                    int tick = *(int *)(p + 0x5B0) % 3;

                    if (tick == 1) {
                        int p1 = PeriodoDaNota(canal->notaBase + paramAlto, amostra + 0x144);
                        int p0 = PeriodoDaNota(canal->notaBase, amostra + 0x144);
                        voz->deltaPeriodo = p1 - p0;
                    } else if (tick == 2) {
                        int p1 = PeriodoDaNota(canal->notaBase + paramBaixo, amostra + 0x144);
                        int p0 = PeriodoDaNota(canal->notaBase, amostra + 0x144);
                        voz->deltaPeriodo = p1 - p0;
                    }

                    voz->flags |= 0x01;
                }
            } else if (cmd == 1) {
                voz->periodo += param * -4;
                if (voz->periodo < 0x38)
                    voz->periodo = 0x38;
                voz->flags |= 0x01;
            } else if (cmd == 2) {
                voz->periodo += param * 4;
                voz->flags |= 0x01;
            } else if (cmd == 3) {
                EncerrarOuLimparCanal(canal);
            } else if (cmd == 4) {
                DispararNota(canal);
            }

            // cmd 5 já tratado acima
        } else {
            if (cmd == 6) {
                DispararNota(canal);
                goto aplicar_volume_slide;
            }

            if (cmd == 7) {
                ProcessarTremolo(canal);
            } else if (cmd == 10) {
                if (paramAlto == 0) {
                    if (paramBaixo != 0) {
                        voz->volume -= paramBaixo;
                        if (voz->volume < 0)
                            voz->volume = 0;
                    }
                } else {
                    voz->volume += paramAlto;
                    if (voz->volume > 0x40)
                        voz->volume = 0x40;
                }
                voz->flags |= 0x02;
            } else if (cmd == 14) {
                if (paramAlto == 9) {
                    if (paramBaixo != 0 &&
                        *(int *)(p + 0x5B0) % paramBaixo == 0) {
                        voz->flags |= 0x08;
                    }
                } else if (paramAlto == 12) {
                    if (*(unsigned int *)(p + 0x5B0) == paramBaixo) {
                        voz->volume = 0;
                    }
                } else if (paramAlto == 13) {
                    if (*(unsigned int *)(p + 0x5B0) == paramBaixo) {
                        if (voz == &vozPadraoGlobal) {
                            voz = AlocarOuObterVoz(p, canal);
                            if (voz == NULL) {
                                voz = &vozFallbackGlobal;
                                // inicialização do fallback
                            }
                        }

                        if (pb[-3] != 0) {
                            voz->flags |= 0x02;
                            voz->volume = *(int *)(amostra + 0x130);
                        }

                        voz->volumeCanal = *(unsigned char *)(iCanal + 0x14C + (int)p);
                        voz->flags |= 0x0D;
                        voz->periodo = *(int *)(canal + 0x14);
                    } else {
                        voz->flags &= 0xF4;
                    }
                }
            }
        }

aplicar_volume_slide:
        if (cmd == 5 || cmd == 6) {
            if (paramAlto == 0) {
                if (paramBaixo != 0) {
                    voz->volume -= paramBaixo;
                    if (voz->volume < 0)
                        voz->volume = 0;
                }
            } else {
                voz->volume += paramAlto;
                if (voz->volume > 0x40)
                    voz->volume = 0x40;
            }
            voz->flags |= 0x02;
        }

        // Aplica alterações a todas as vozes do canal
        for (Voz *v = *cabecaLista; v != cabecaLista; v = v->proximo) {
            int handle = v->handleAudio;

            if (v->periodo + v->deltaPeriodo == 0)
                v->flags &= ~0x01;

            if ((v->volumeAux + v->volume) < *(int *)(p + 0x5E0)) {
                int estado = ObterEstadoVozes();
                if (*(int *)(p + 0x5DC) < estado)
                    v->flags |= 0x20;
            }

            if (v->flags & 0x08) {
                handle = AssociarAmostra(v->slotAudio + 8, amostra);
                v->handleAudio = handle;
            }

            if (v->flags & 0x02) {
                DefinirVolume(handle, (v->volumeAux + v->volume) * *(int *)(p + 0x494) >> 7);
            }

            if (v->flags & 0x04) {
                long valor = (long)__ftol();
                DefinirPan(handle, valor);
            }

            if (v->flags & 0x01) {
                int periodo = v->periodo + v->deltaPeriodo;
                if (periodo < 1)
                    periodo = 1;
                DefinirFrequencia(handle, 0xDA7600 / periodo);
            }

            if (v->flags & 0x20) {
                PararVoz(handle);
                *(int *)(v->slotAudio + 0x2C) = 0;
            }
        }

        iCanal++;
        canal = (CanalEstado *)((char *)canal + 0x6C);
        pb += 5;

    } while (iCanal < *(int *)(p + 0x140));
}
```

---

## 9. Observações e inferências

- A função é fortemente compatível com um **player de módulo tracker** (MOD/XM/S3M/IT).
- `0xDA7600 / periodo` é típico de conversão de período Amiga para frequência.
- Offsets como `0x120`, `0x118`, `0x5B0` etc. são inferidos a partir do uso; os nomes reais podem diferir.
- `FUN_1009c3d9`, `FUN_1009db0a`, `FUN_1009db93` provavelmente implementam efeitos específicos de tracker, mas seus nomes exatos exigiriam análise individual.
- A lista de vozes é circular com sentinel; quando vazia, o sentinel aponta para si mesmo.