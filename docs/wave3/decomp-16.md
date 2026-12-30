# Decompile digest-16 — análise por função

Fonte: `docs/wave3/data/digest-16.txt` (12 funções decompiladas do BBB3D). Análise baseada exclusivamente no digest (assinaturas, tamanhos, strings, chamadas e início do C).

## 1. `FUN_100784ca` (0x100784ca, size=1007)
- **Provável função:** dispatcher baseado em um caractere (`param_1`) no intervalo `'M'..'['`, com casos explícitos para `Z`, `S`, `U`, `W`, `X` (e outros via comparações), manipulando ponteiros `int*` (`param_2/3/4`) e um inteiro `param_5`, e escrevendo em globals como `DAT_10130944`.
- **Sistema:** runtime/utilidade (processamento de comando/estado por código de caractere; sem strings, não é possível precisar GUI/rede).

## 2. `FUN_1007a56c` (0x1007a56c, size=781)
- **Provável função:** rotina que recebe `byte*` e `uint`, valida ponteiro nulo, usa bloco de exceção (`ExceptionList`, `puStack_*`) e variáveis locais de buffer; aparenta processar/transformar/copiar dados binários em buffer de bytes, retornando `byte*`.
- **Sistema:** utilidade (manipulação de buffers de bytes).

## 3. `FUN_10078998` (0x10078998, size=719)
- **Provável função:** loop de comparação/busca sobre buffers de bytes (`param_1`, `param_3`) com limite em `uint* param_4`, usando `param_2` e `param_5` como parâmetros de controle; atualiza `DAT_10130948` e termina quando encontra terminador/limite.
- **Sistema:** utilidade (comparação/busca em dados binários).

## 4. `FUN_1007b059` (0x1007b059, size=597)
- **Provável função:** função com muitos parâmetros (incluindo `byte* param_3/5` e inteiros) e stack local extenso; chama `FUN_1007b2d6` e `FUN_10084310`; possui `code *pcVar1` (ponteiro para função) e `undefined1*`, sugerindo dispatch/invocação indireta sobre estruturas.
- **Sistema:** runtime (orquestração/chamada indireta; sem strings).

## 5. `FUN_10079dbc` (0x10079dbc, size=582)
- **Provável função:** valida `param_1` no intervalo `0..5`, incrementa contador global `DAT_1012f934`, aguarda `DAT_1012f938 == 0` chamando `(*DAT_100d10c4)(1)` (sincronização/spin-wait), chama `FUN_1007ac83(0x13)` e outras rotinas; usa buffer local de 132 chars; retorna int.
- **Sistema:** runtime (sincronização/alocação de recurso por índice).

## 6. `FUN_10078183` (0x10078183, size=562)
- **Provável função:** função sem parâmetros que percorre ponteiro base `PTR_PTR_DAT_100e4d4c`, calcula vários `size_t` e retorna `int*`; parece inicializar/alocar estrutura (loop com contadores e ponteiros locais).
- **Sistema:** runtime/utilidade (inicialização de estrutura).

## 7. `FUN_1007a8b2` (0x1007a8b2, size=517)
- **Provável função:** classificação de bytes: percorre `byte* param_1`, usa tabela `PTR_DAT_100e549c` (ou `FUN_1007af3a` quando `DAT_100e5490 >= 2`) para testar bit `8` e contar/avançar enquanto a condição vale; retorna `uint`.
- **Sistema:** utilidade (validação/classificação de caracteres).

## 8. `FUN_1007ad16` (0x1007ad16, size=511)
- **Provável função:** função recursiva (chama a si mesma) com muitos parâmetros e stack grande; também chama `FUN_1007b2d6` e `FUN_10084310`; retorna int. Padrão de parser/interpretador com estado recursivo.
- **Sistema:** runtime (processamento recursivo).

## 9. `FUN_1007c19c` (0x1007c19c, size=444)
- **Provável função:** aloca bloco de `0x480` bytes via `_malloc`, define `DAT_1012f920 = 0x20` e `DAT_1012f820` para o bloco, inicializando 0x120 entradas (passo de 9 ints) com zero no campo de estado.
- **Sistema:** runtime (alocação/inicialização de tabela de slots).

## 10. `FUN_1007befb` (0x1007befb, size=440)
- **Provável função:** recebe dois inteiros e dois `byte*`; valida cadeia de ponteiros em `param_3` (campos +4 e +8) e retorna cedo se inválidos; usa `ExceptionList`; chama `FUN_1007b8dc` e outras rotinas de manipulação.
- **Sistema:** runtime (validação/atualização de estruturas encadeadas).

## 11. `FUN_1007c4fe` (0x1007c4fe, size=436)
- **Provável função:** parser de token/aspas: trata `param_1` começando com `0x22` (aspas), percorre até aspas/terminador, consulta tabela `DAT_1012f6e1` (bit 4) para caracteres especiais, atualiza contadores (`*param_5`) e ponteiros de saída (`param_2`, `param_4`).
- **Sistema:** utilidade (parsing de argumentos/strings).

## 12. `FUN_1007b9cd` (0x1007b9cd, size=435)
- **Provável função:** valida objeto apontado por `param_1` comparando magic number `-0x1f928c9d` e campos `param_1[4]==3`, `param_1[5]==0x19930520`, `param_1[7]==0`; chama `FUN_1007b774` e verifica `*(iVar2+0x6c)`; realiza operações subsequentes com `param_2/5`.
- **Sistema:** runtime (validação/dispatch de objeto tipado).
