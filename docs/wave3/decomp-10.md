# Wave 3 — Decompilação 10 (digest-10)

Baseado exclusivamente em `docs/wave3/data/digest-10.txt` (12 funções). Sem strings disponíveis; as classificações são inferências a partir de assinatura, tamanho, chamadas e padrões do código (ex.: realocação de vetores, recursão, floats).

| Endereço | Tamanho | Assinatura resumida | Provável função | Sistema |
|---|---:|---|---|---|
| `10042140` | 1788 | `void __thiscall FUN_10042140(int param_1, int param_2)` | Rotina de processamento com muitos inteiros/floats e chamadas a helpers numéricos (`FUN_10007796`, `FUN_10007a5c`, `FUN_10007bda`, `FUN_10007c5d`, `FUN_10008812`, `FUN_1000882f`, `FUN_10008eb9`, `FUN_10032400`, `FUN_10032d10`, `FUN_1003a940`). Sem strings; provável transformação/atualização geométrica ou de estado. | cena/avatar (incerto) |
| `100480a0` | 1423 | `int * __thiscall FUN_100480a0(int *param_1, undefined1 *param_2, uint param_3, int param_4, int param_5, int param_6, void *param_7)` | Construtor/parser a partir de buffer de bytes (`param_2`/`param_3`) com múltiplos parâmetros e helpers de memória/strings (`FUN_10001b2f`, `FUN_10001e5b`, `FUN_10001fd7`, `FUN_10003c93`, `FUN_100216e7`, `FUN_10025de7`, `FUN_10025deb`, `FUN_10026b85`, `FUN_10026dd0`, `FUN_10026e53`). | runtime (loader/recurso) |
| `100492e0` | 1021 | `void __thiscall FUN_100492e0(int param_1, undefined4 *param_2, int *param_3)` | Travessia/manipulação de estrutura em árvore (ponteiro para nó, sentinela `DAT_100fb4f8`, recursão em `FUN_100492e0`) com helpers `FUN_100490f0`, `FUN_100694b4`, `FUN_10069550`, `FUN_10069565`. | runtime/utilidade (container/árvore) |
| `1004b5e0` | 900 | `void __thiscall FUN_1004b5e0(int param_1, void *param_2, uint param_3, undefined4 param_4)` | Realocação/inserção em container vetorial com elemento de 100 bytes (`(...)/100`), padrão de crescimento de capacidade. | runtime/utilidade (vector) |
| `10048630` | 895 | `undefined4 * __thiscall FUN_10048630(undefined4 *param_1, undefined1 *param_2, uint param_3, int param_4, int param_5, int param_6, int param_7)` | Construtor/parser similar a `100480a0`, a partir de buffer e parâmetros extras, com helpers de memória/strings e chamadas `FUN_10036d90`, `FUN_1003d580`. | runtime (loader/recurso) |
| `100471a0` | 824 | `undefined4 __thiscall FUN_100471a0(int param_1, float param_2)` | Atualização numérica/geométrica dependente de `float`, com muitos floats/`float10` e helpers `FUN_10008812`, `FUN_1000a6ec`, `FUN_10031070`, `FUN_100449f0`, `FUN_10045600`, `FUN_10045f00`, `FUN_10045f10`, `FUN_10045f20`, recursão. | cena/avatar |
| `10043d00` | 816 | `void __thiscall FUN_10043d00(int param_1, undefined4 *param_2, uint param_3, undefined4 *param_4)` | Inserção/movimentação em container vetorial com elemento de 12 bytes (3 `undefined4`), cópia em loop. | runtime/utilidade (vector) |
| `1004a510` | 785 | `void __thiscall FUN_1004a510(int param_1, int param_2)` | Rotina de processamento com tratamento de exceção (locais `local_c`, `puStack_8`, `local_4`) e chamadas a subsistemas (`FUN_10001fd7`, `FUN_1000321d`, `FUN_1003d580`, `FUN_1003e140`, `FUN_10044d30`, `FUN_10047ae0`, `FUN_1004b5a0`, `FUN_1004baa0`, `FUN_1004bd20`, recursão). | runtime (incerto) |
| `100439b0` | 784 | `undefined4 * __thiscall FUN_100439b0(int param_1, undefined4 *param_2, uint param_3, undefined4 *param_4)` | Realocação/inserção em container vetorial com elemento de `0x54` (84) bytes, padrão de crescimento de capacidade. | runtime/utilidade (vector) |
| `10040a30` | 773 | `void __thiscall FUN_10040a30(int param_1, void *param_2, uint param_3, int param_4)` | Inserção/movimentação em container vetorial com elemento de `0x14` (20) bytes, cópia via `FUN_10040d40`. | runtime/utilidade (vector) |
| `10045100` | 771 | `void __thiscall FUN_10045100(int param_1, float *param_2)` | Operação vetorial/matemática com floats (`local_74`..`local_5c`, `local_58[12]`) e helpers `FUN_1000aaa5`, `FUN_1000b31f`, `FUN_1000b81f`, `FUN_10031070`, `FUN_10036ea0`, `FUN_100447d0`, recursão. | cena/avatar |
| `10044030` | 758 | `undefined4 * __thiscall FUN_10044030(int param_1, undefined4 *param_2, uint param_3, undefined4 *param_4)` | Inserção/movimentação em container vetorial com elemento de `0x14` (20) bytes (5 `undefined4`). | runtime/utilidade (vector) |

## Observações

- Várias funções (`1004b5e0`, `100439b0`, `10043d00`, `10040a30`, `10044030`) apresentam padrão típico de containers estilo `std::vector` (cálculo de capacidade, realocação, cópia/movimentação de elementos).
- `100492e0` apresenta padrão de travessia de árvore (sentinela e recursão).
- `100480a0` e `10048630` têm assinatura de construtor/parser a partir de buffer de bytes, sem strings no digest para confirmar o tipo de recurso.
- Sem strings no digest, não foi possível associar funções a GUI, rede ou avatar de forma conclusiva; as classificações são aproximadas.
- Funções com floats (`100471a0`, `10045100`, `10042140`) são candidatas a processamento de cena/avatar, mas isso é inferência.
---
Arquivo gerado por análise do digest-10.txt.
