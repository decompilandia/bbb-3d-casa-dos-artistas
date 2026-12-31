# Relatório de tradução — `FUN_100e5ffa`

## Nome provável (inferência)

`CarregarModuloS3M` / `S3M_Load` — carregador de música no formato S3M (Scream Tracker 3), dentro do módulo de música do FMOD. A evidência é o magic verificado em `0x2c` (inferência: `"SCRM"`), a estrutura do cabeçalho S3M e os campos de ordens, instrumentos, padrões e amostras.

## Assinatura provável

```c
int CarregarModuloS3M(MusicaS3M *musica, Arquivo *arquivo);
```

- `musica` (`param_1`): estrutura de música a ser preenchida.
- `arquivo` (`param_2`): fluxo/handle de arquivo de entrada.
- Retorno: `1` em sucesso, `0` em falha.

## Visão geral

A função valida o cabeçalho S3M, lê metadados globais, mapa de canais, lista de ordens, paraponteiros de instrumentos/padrões, carrega instrumentos e padrões, lê amostras e prepara buffers internos. Em falhas de leitura/alocação, define `DAT_101337d8` com códigos `0x0a`, `0x0b` ou `0x0c` e retorna `0`.

## Passo a passo

1. Salva `musica = param_1` em variável local (`iVar1` no decompilado).
2. Posiciona o arquivo em `0x2c` e lê 4 bytes.
3. Compara com `DAT_1011f8b4` (inferência: magic `"SCRM"`). Se diferente, erro `0x0a`.
4. Define campos iniciais da música:
   - `musica+0x30 = 2` (inferência: tipo S3M)
   - `musica+0x60c = &LAB_100e5ecf` (inferência: callback/rotina associada)
   - `musica+0x4b4 = 0x100`
   - `musica+0x164 = 6` (velocidade inicial padrão)
   - `musica+0x168 = 0x7d` (tempo inicial padrão)
   - `musica+0x1ec = 0x40`
   - `musica+0x150 = 0`
   - `musica+0x5c6 = 0`
5. Volta ao início do arquivo e lê `0x1c` bytes para `musica+0x34` (inferência: título).
6. Em `0x20`, lê:
   - `numOrdens = local_18[0]`
   - `numInstrumentos = musica+0x15c`
   - `numPadroes = local_20`
   - `flags = uVar8`
7. Se `flags & 0x40 == 0`, `musica+0x5c8 = 0`; senão `1` (inferência: flag estéreo).
8. Lê `uVar6`; se `(uVar6 & 0xfff) == 300`, força `musica+0x5c8 = 1`.
9. Reposiciona em `0x2c`, relê magic; se diferente, erro `0x0a`.
10. Lê:
    - `musica+0x4c0 = volume global`
    - `musica+0x164 = velocidade inicial`
    - `musica+0x168 = tempo inicial`
    - `bVar3 = flags de master/pan`
    - um byte ignorado (inferência: ultraclick)
    - `cVar4 = flag de pan padrão` (comparado com `-4` / `0xFC`)
11. Posiciona em `0x40` e lê 32 configurações de canal:
    - se valor `< 0x10`, cria canal lógico;
    - `local_40[canalFisico] = indiceCanalLogico`;
    - define pan inicial em `musica+0x16c+indice` como `0` ou `0xff`, conforme valor `< 8`.
12. Aloca `musica+0x140 = malloc(numCanaisLogicos * 0x7c)` (inferência: array de estado por canal).
13. Posiciona em `0x60` e lê `numOrdens` bytes em `musica+0x4c5`.
14. Compacta a lista de ordens em `musica+0x4c5`, removendo entradas `>= 0xfe`; conta entradas válidas em `musica+0x14c` e calcula o maior índice de padrão em `musica+0x150`.
15. Lê `numPadroes + numInstrumentos` paraponteiros (words) em `local_3d0`.
16. Se a leitura não tiver o tamanho esperado, define erro `0x0b` e retorna `0`.
17. Se `cVar4 == 0xFC`, lê 32 bytes e, quando `valor & 0x10`, atualiza pan em `musica+0x16c + local_40[canal]`.
18. Se `(bVar3 & 0x80) == 0`, preenche `musica+0x16c` com `0x80808080` para 32 bytes (pan padrão).
19. Aloca `musica+0x138 = malloc(numInstrumentos * 4)` (array de ponteiros para instrumentos).
20. Para cada instrumento:
    - aloca estrutura com `FUN_100c5c0b(0xfffffffe, 0x2130)`;
    - posiciona em `paraponteiro * 16`;
    - lê campos do instrumento (`+0x10c`, `+0x110`, `+0x114`, byte em `+0x12c`, etc.);
    - ajusta flags em `+0x124`;
    - calcula tamanho do buffer de amostra e aloca `+0x108`, com dados começando em `+0x104 = buffer + 0x10`.
21. Calcula `slotsPadroes = max(musica+0x150, numPadroes)` e aloca `musica+0x134 = malloc(slotsPadroes * 8)`.
22. Para cada padrão:
    - cria entrada de 8 bytes: `+0 = 0x40` (inferência: 64 linhas), `+4 = ponteiro para células`;
    - aloca `numCanaisLogicos * 0x140` bytes para células;
    - posiciona em `paraponteiro * 16 + 2`;
    - decodifica 64 linhas do padrão S3M em células de 5 bytes: nota, instrumento, volume, efeito, parâmetro.
23. Cria entradas vazias para slots restantes até `musica+0x150`.
24. Para cada instrumento com amostra não vazia:
    - posiciona em `paraponteiroAmostra * 16`;
    - lê amostra em buffer temporário, reutilizando o maior buffer necessário;
    - chama `FUN_100c6afd(instrumento, buffer, 0x88 ou 0x90)` para converter/processar a amostra.
25. Libera buffer temporário e retorna `1`.

## Globais e estruturas (offsets observados)

### Estrutura principal `musica` (`param_1`)

| Offset | Tipo provável | Uso observado |
|---|---:|---|
| `+0x30` | byte | tipo de música; definido como `2` |
| `+0x34` | 28 bytes | título lido do arquivo |
| `+0x60c` | ponteiro/função | definido como `&LAB_100e5ecf` |
| `+0x4b4` | uint | definido como `0x100` |
| `+0x164` | uint | velocidade inicial |
| `+0x168` | uint | tempo inicial |
| `+0x1ec` | byte | definido como `0x40` |
| `+0x150` | uint | maior índice de padrão + 1 / quantidade de slots |
| `+0x5c6` | ushort | zerado |
| `+0x5c8` | ushort | flag estéreo |
| `+0x4c0` | uint/byte | volume global |
| `+0x160` | uint | número de canais lógicos |
| `+0x140` | ponteiro | array de estado por canal, tamanho `numCanais * 0x7c` |
| `+0x16c` | 32 bytes | pan por canal |
| `+0x138` | ponteiro | array de ponteiros para instrumentos |
| `+0x15c` | uint | número de instrumentos |
| `+0x4c5` | bytes | lista de ordens compactada |
| `+0x14c` | uint | quantidade de ordens válidas |
| `+0x134` | ponteiro | array de entradas de padrão, 8 bytes cada |
| `+0