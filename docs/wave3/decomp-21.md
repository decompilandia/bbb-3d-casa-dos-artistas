# Decompilação wave3 — digest-21

Relatório baseado exclusivamente em `docs/wave3/data/digest-21.txt` (12 funções). As classificações são inferências prováveis a partir de assinaturas, chamadas e estrutura; não foram verificadas por execução.

## 100b40c8 (size=3191)
- **Provável função:** processamento/decodificação binária recursiva de estrutura (parser de dados), possivelmente com sub-rotina `FUN_100b4d56`.
- **Sistema:** runtime/utilidade.

## 100b6a87 (size=1435)
- **Provável função:** método de leitura/deserialização via vtable (`(*(code *)*puVar2)`), lendo campos (`ushort`) de um objeto de dados.
- **Sistema:** runtime/utilidade (possível I/O de rede/arquivo).

## 100b650b (size=1381)
- **Provável função:** método de leitura/deserialização similar, com bloco de 0x28 bytes e acesso a campos `ushort`.
- **Sistema:** runtime/utilidade.

## 100b53f2 (size=1277)
- **Provável função:** processamento de buffer com chamadas a `FUN_10076400`, `FUN_10079cd3` e `FUN_100b5925`, recursiva; provável transformação de dados.
- **Sistema:** runtime/utilidade.

## 100b5a73 (size=1239)
- **Provável função:** rotina de conversão/cópia com parâmetros (objeto, objeto, int) e uso de `size_t`/`byte`; provável manipulação de blocos de memória/dados.
- **Sistema:** runtime/utilidade.

## 100b4e5a (size=1195)
- **Provável função:** dispatcher/atualização de estado que armazena parâmetro em global `DAT_1011e8ac` e chama múltiplas sub-rotinas (`FUN_100b7b8d`, `FUN_100b7da1`, etc.).
- **Sistema:** runtime (possível rede/eventos).

## 100b354b (size=1016)
- **Provável função:** inicialização/registro de subsistema: incrementa contador global, atribui callbacks globais (`_DAT_1011e7b0` etc.) e chama rotinas de inicialização (`FUN_100ca8b4`, etc.).
- **Sistema:** rede/runtime.

## 100b0e76 (size=946)
- **Provável função:** cálculo geométrico com floats (`param_1`, `param_2`), chamando rotinas auxiliares; provável transformação de posição/rotação.
- **Sistema:** avatar/cena.

## 100aeea2 (size=939)
- **Provável função:** processamento de objetos de cena (parâmetros `int *`), com chamadas a rotinas de cena/objeto (`FUN_100ae8d1`, `FUN_100ae91f`, etc.).
- **Sistema:** cena/GUI.

## 100b30aa (size=736)
- **Provável função:** conversão de pixel/imagem: se entrada 0 retorna 0; obtém dimensões/propriedades e, se condição, cria cor com máscaras RGB; loop sobre área.
- **Sistema:** utilidade (imagem).

## 100b1e6f (size=611)
- **Provável função:** busca/criação de objeto em coleção (retorna ponteiro), com chamadas a rotinas de coleção/objeto.
- **Sistema:** cena/runtime.

## 100b7039 (size=606)
- **Provável função:** leitura de header/registro de 0xc bytes com campos `ushort` (método via vtable), provável pacote/estrutura de dados.
- **Sistema:** rede/runtime.
