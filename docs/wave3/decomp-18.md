# Decomp 18 — Relatório

Baseado apenas no digest `docs/wave3/data/digest-18.txt` (12 funções). Sem inventar detalhes além do observado.

## 1008c16a (size=1473)
- **Provável função:** Processa entrada com buffer local de 256 bytes (`local_14c[256]`) e parâmetros incluindo `char *param_2` e `uint param_3`, chamando várias rotinas internas (incluindo recursão em si mesma). Indica transformação/validação de dados em etapas.
- **Sistema:** utilidade (processamento de dados/buffer).

## 100885e9 (size=1382)
- **Provável função:** Valida faixas (`param_1` entre 4000 e 0xffff, `param_2 >= 1`) e inicializa estado global (`PTR_DAT_100e885c`): campos `0x20=0`, `0x1c`, `0xae0=0x100`, `0xac0=param_2`, `0x38=param_1`; define status `DAT_100feaf4`.
- **Sistema:** rede (inicialização de contexto/sessão).

## 1008ad6c (size=831)
- **Provável função:** Verifica se o contexto global está pronto (`PTR_DAT...[0x1c] == FUN_1008f084()` e `PTR_DAT...[0x20] != '\0'`); caso contrário retorna 0 com status 2. Recebe `char *param_2` e tamanhos, sugerindo operação de envio/transferência.
- **Sistema:** rede.

## 10085dcb (size=719)
- **Provável função:** Manipulação de bytes com teste de bit alto (`param_2 & 0x80`) e constante local `0xc`; trata fluxo de bytes em etapas.
- **Sistema:** utilidade (transformação de dados).

## 1008a8f9 (size=663)
- **Provável função:** Verifica disponibilidade de recurso (`PTR_DAT...+0xad8`) e ajusta bits de `param_2` (flags) com valores como `0x20`, `0x8`, `0x1`, além de tratar `0x100000`.
- **Sistema:** rede (configuração de flags de operação).

## 10085b38 (size=659)
- **Provável função:** Processa parâmetros incluindo `short *param_6` e bytes locais, manipulando shorts e valores de 8 bits; sugere conversão/empacotamento de dados.
- **Sistema:** utilidade (processamento de estruturas de dados).

## 1008d548 (size=628)
- **Provável função:** Valida ponteiro `param_1` não nulo (status 0xe se nulo), consulta `PTR_DAT...+0x30` e status global; processa bloco apontado.
- **Sistema:** rede/runtime (gerenciamento de recurso/estado).

## 100898a6 (size=603)
- **Provável função:** Valida identificadores especiais (`0xfffffc18`, `0xffffffff`) e faixa via `PTR_DAT...+0xabc`; retorna status 0xe em caso inválido.
- **Sistema:** runtime (gerenciamento de handles/ids).

## 1008d301 (size=583)
- **Provável função:** Valida `param_1` não nulo; loop enquanto byte em `PTR_DAT...[0x69]` for não zero; processa estado associado.
- **Sistema:** runtime (iteração/estado).

## 1008b305 (size=555)
- **Provável função:** Percorre estrutura em `param_1` (offsets `0x13c`, `0x104`, `0x118`), escrevendo valores `undefined2` em array indexado por `iVar3`; condicionado por bits de flags.
- **Sistema:** cena/avatar? (manipulação de buffers/estruturas indexadas) — classificação incerta; mais próximo de utilidade.

## 10086878 (size=544)
- **Provável função:** Recebe dois ponteiros `int*` e manipula shorts/bytes locais (`local_24`, `uStack_22`, etc.), sugerindo transformação de dados estruturados.
- **Sistema:** utilidade.

## 10086b14 (size=486)
- **Provável função:** Operação matemática com `double`/`float10`, verificando padrão `0x7ff0` (NaN/infinito) e chamando rotinas de apoio; retorna `float10`.
- **Sistema:** utilidade (matemática).
