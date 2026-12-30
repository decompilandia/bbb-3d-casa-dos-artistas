# Casa dos Artistas — digest-16: análise de 12 funções

Baseado apenas em `docs/wave4/data/digest-16.txt` (nomes, tamanhos, strings, calls e cabeçalhos). Sem strings literais disponíveis, as classificações são inferências de padrão.

## 1. `FUN_100ac25c` (size=1016)
- **Provável função:** inicialização/registro de um subsistema: incrementa contador `DAT_101337a4` e, na primeira chamada, preenche ponteiros globais `_DAT_101336xx` com funções `FUN_100ab6d6/7c9/ab1/ad7/93c/a3f/7f3`. Chama também `FUN_100ac105/125/25c` e `FUN_100f84d9/85a6/866e`.
- **Sistema:** runtime/utilidade (bootstrap de módulo/codec).

## 2. `FUN_100abdb7` (size=736)
- **Provável função:** processa um objeto `param_1` (retorna 0 se nulo): obtém campos via `FUN_100aba13/29/3f`; se o terceiro campo for 1, cria recurso via `FUN_100ab6d6(..., 0x20, 0xff, 0xff00, 0xff0000)` e itera sobre `iVar2` elementos.
- **Sistema:** runtime/utilidade (provável criação/conversão de superfície ou bitmap com parâmetros de formato de cor).

## 3. `FUN_100a8fee` (size=719)
- **Provável função:** rotina com flags em `param_2` (testa bit 0x80); manipula bytes/ponteiros e chama `FUN_1009dcaa/9dd1d/9dd26`, `FUN_100a38da`, `FUN_100a402a`, `FUN_100a4d3a`, `FUN_100a895b/8a7e/8c1a`. Parece processamento de dados binários com ramificações por flag.
- **Sistema:** utilidade/runtime (possível decodificação/transformação de buffer).

## 4. `FUN_100a8d5b` (size=659)
- **Provável função:** recebe `int`, três `uint`, `int`, `byte` e `short *`; manipula blocos de shorts e chama `FUN_100a9986/99b4/aa8/cc8`. Indica operação sobre arrays de amostras/shorts.
- **Sistema:** utilidade/runtime (possível processamento de áudio ou buffers de amostras).

## 5. `FUN_100a9aa8` (size=544)
- **Provável função:** opera sobre dois ponteiros `int *`, lendo/escrevendo `short`/`ushort` e variáveis locais de 16 bits; chama `FUN_100a9907/9986/99b4/aa8`. Provável transformação/empacotamento de dados em estruturas de 16 bits.
- **Sistema:** utilidade/runtime.

## 6. `FUN_100a9d44` (size=486)
- **Provável função:** função matemática retornando `float10` a partir de `double`; detecta casos especiais (`(param_1._6_2_ & 0x7ff0) == 0x7ff0`), chama `FUN_100a3729`, `FUN_100a2f85` e usa `_DAT_10101458`. Comportamento típico de tratamento de NaN/inf em rotina numérica.
- **Sistema:** runtime/utilidade (matemática de ponto flutuante).

## 7. `FUN_100a76f8` (size=429)
- **Provável função:** recebe `undefined4`, chama `FUN_1009de63(0x19)` e `FUN_100a78a5(param_1)`; compara resultado com global `DAT_1016a234` e, se diferente e não zero, itera com `byte *`/arrays. Sugere verificação/associação de um identificador de recurso/dispositivo.
- **Sistema:** utilidade/runtime (possível gestão de recurso ou dispositivo).

## 8. `FUN_100a93f5` (size=423)
- **Provável função:** recebe múltiplos parâmetros incluindo tamanhos (`size_t _Size`) e ponteiros; chama `FUN_1009a1d0` e `FUN_100a7530`. Provável alocação/cópia/parse de bloco de memória com tamanhos variáveis.
- **Sistema:** utilidade/runtime (memória/buffers).

## 9. `FUN_100a8304` (size=417)
- **Provável função:** função recursiva/autochamada com muitos blocos inalcançáveis removidos pelo decompilador; sem chamadas externas além de si mesma. Indica grande `switch`/máquina de estados ou conversão de formato otimizada.
- **Sistema:** runtime/utilidade (transformação de dados de baixo nível).

## 10. `FUN_100a7cc9` (size=391)
- **Provável função:** parse de string `chave=valor`: retorna `-1` se `param_1` nulo ou sem `=` (busca via `FUN_100a9845(param_1, 0x3d)`); gerencia array global `DAT_101333e8/ec` e chama `FUN_100a7ea8`. Claramente processamento de configuração/parâmetros.
- **Sistema:** utilidade (configuração).

## 11. `FUN_100a794b` (size=389)
- **Provável função:** chama callback indireto `(*DAT_10100170)(DAT_1016a234, local_18)`; se retorna 1, itera e preenche buffers locais (`local_518`, `local_318`, `local_218`, `local_118`). Sugere enumeração/consulta de dispositivo ou recurso.
- **Sistema:** utilidade/runtime (possível enumeração de dispositivo/recurso).

## 12. `FUN_100a8109` (size=364)
- **Provável função:** recebe `ushort *`, `uint *`, `int *`; extrai campos (incluindo `uVar3 = uVar1 & 0x7fff`, expoente `iVar4 = uVar3 - 0x3fff`, mantissa deslocada) e trata caso especial `iVar4 == -0x3fff`. Padrão de desempacotamento de número de ponto flutuante de 80 bits.
- **Sistema:** runtime/utilidade (conversão de float80).

## Observação geral
Nenhuma das 12 funções apresenta strings literais no digest, portanto não é possível associá-las diretamente a rede, GUI, avatar ou cena; as evidências apontam predominantemente para **utilidade/runtime** (buffers, números, configuração, inicialização de subsistema). Classificações de domínio mais específicos (rede/GUI/avatar/cena) não são suportadas pelo material fornecido.
