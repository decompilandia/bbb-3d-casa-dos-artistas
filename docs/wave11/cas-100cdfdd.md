# Relatório de decompilação — `FUN_100cdfdd`

## Nome provável
`AtualizarEstadoDeEntradaOuSelecao` *(inferência; função parece inicializar/ler dispositivo de entrada e atualizar estado/seleção horizontal)*

## Assinatura inferida
```c
uint FUN_100cdfdd(void *contexto);   // Ghidra declarou void, mas EBP+8 é usado
```

## Parâmetros
- `contexto` (`EBP+8`, inferido): ponteiro passado para `FUN_100d1db7` para localizar uma entrada nomeada `"  Left"`.

## Retorno
- `1` em caso de sucesso.
- `0` em falha; códigos de erro são gravados em `DAT_101337d8` (`0xC` = falha de alocação; `3` = falha de processamento).

## Passo a passo
1. Chama `FUN_10099a6c()` (prólogo/SEH, inferido).
2. Se `DAT_10138bd8 == 0`, aloca `0x10` bytes com `operator_new` e inicializa via `FUN_100e8947()`.
   - Se a alocação/inicialização falhar, grava `DAT_101337d8 = 0xC` e retorna `0`.
3. Zera um buffer local de `0xA8` bytes com `memset`.
4. Guarda `*(PTR_DAT_1011b8c4 + 0x18)` em variável local (`EBP-0x1C`).
5. Procura, em `contexto`, a entrada nomeada `"  Left"` usando `FUN_100d1db7`.
   - Se encontrada:
     - `DAT_1011d7b8 = byte[+0x11] - '0'`
     - `DAT_1011d7bc = byte[+0x11] - '/'` (equivale a `+1` em relação ao anterior, inferido)
     - zera `byte[0]` da entrada encontrada
6. Chama `FUN_100e8983()`; se retornar falso/zero, falha.
7. Chama `FUN_100e823c()`; deve retornar `0`.
8. Chama `FUN_100e8331(&DAT_10138bd0, &DAT_10138bb4, &DAT_10138bd4, &DAT_10138bbc)`; deve retornar `0`.
9. Chama `FUN_100e836e()`; deve retornar `0`.
10. Verifica se `valorDouble` (local `EBP-0x14`) está fora da faixa `[_DAT_10100650, _DAT_10103720]`.
    - Se fora:
      - toma `iVar6 = *(PTR_DAT_1011b8c4 + 0x38)`
      - `valorDouble = iVar6`
      - chama `FUN_100e8388(valorDouble)`; deve retornar `0`
      - chama novamente `FUN_100e836e()`; deve retornar `0`
11. Em caso de sucesso até aqui:
    - `*(PTR_DAT_1011b8c4 + 0x38) = (int)valorDouble`
    - `*(PTR_DAT_1011b8c4 + 0x48) = DAT_10138bd4`
    - `*(PTR_DAT_1011b8c4 + 0x40) = DAT_10138bd4 * 2`
    - `DAT_10138bdc = (FUN_100e8450() == 0) ? 1 : 0`
    - chama `FUN_100e8307(&DAT_10138bb8, &DAT_10138bb0)`; deve retornar `0`
    - se retornar `0`, zera campos do estado principal e grava `0x10` em `+0xAEC`, retornando `1`
12. Se qualquer etapa falhar, grava `DAT_101337d8 = 3` e retorna `0`.

## Globais / estruturas (offsets)
| Símbodo decompilado | Nome inferido | Observação |
|---|---|---|
| `DAT_10138bd8` | `g_pDispositivoEntrada` | Singleton de `0x10` bytes, criado por `FUN_100e8947` |
| `PTR_DAT_1011b8c4` | `g_pEstadoPrincipal` | Ponteiro para estrutura principal do jogo/estado |
| `+0x00` | `pSubestrutura` | Primeiros dois `dword` zerados no sucesso |
| `+0x18` | `campo_18` | Copiado para variável local; uso não totalmente claro |
| `+0x38` | `indiceOuContador` | Convertido a partir de `double` |
| `+0x40` | `campo_40` | `DAT_10138bd4 * 2` |
| `+0x48` | `campo_48` | `DAT_10138bd4` |
| `+0xADC` | `campo_adc` | Zerado no sucesso |
| `+0xAE0` | `campo_ae0` | Zerado no sucesso |
| `+0xAEC` | `campo_aec` | Recebe `0x10` no sucesso |
| `DAT_1011d7b8` | `g_codigoEsquerda` | Byte derivado da entrada `"  Left"` |
| `DAT_1011d7bc` | `g_codigoDireita` | Byte derivado da entrada `"  Left"` (`+1` inferido) |
| `DAT_10138bd0`, `DAT_10138bb4`, `DAT_10138bd4`, `DAT_10138bbc` | Estado de eixos/valores de entrada | Preenchidos por `FUN_100e8331` |
| `DAT_10138bb8`, `DAT_10138bb0` | Estado de botões | Preenchidos por `FUN_100e8307` |
| `DAT_10138bdc` | `g_flagInvertido` | `1` se `FUN_100e8450()` retornar `0` |
| `DAT_101337d8` | `g_status` | Código de status/erro |
| `_DAT_10100650`, `_DAT_10103720` | Limites `double` | Faixa válida inferida |

## Chamadas importantes
| Função | Papel inferido |
|---|---|
| `FUN_10099a6c` | Prólogo/SEH |
| `operator_new(0x10)` | Aloca objeto de entrada |
| `FUN_100e8947` | Construtor do dispositivo/objeto de entrada |
| `FUN_100d1db7` | Localiza entrada nomeada (`"  Left"`) |
| `FUN_100e8983` | Inicializa/polla dispositivo; retorna bool |
| `FUN_100e823c` | Adquire dispositivo; `0` = sucesso |
| `FUN_100e8331` | Lê eixos/estado; `0` = sucesso |
| `FUN_100e836e` | Atualiza/processa entrada; `0` = sucesso |
| `FUN_100e8388` | Define valor `double`; `0` = sucesso |
| `FUN_100e8450` | Consulta botão; retorno usado invertido |
| `FUN_100e8307` | Lê botões; `0` = sucesso |
| `__ftol` | Converte `double` para `int` |
| `memset` | Zera buffer local |

## Pseudocódigo limpo
```c
uint AtualizarEstadoDeEntradaOuSelecao(void *contexto) {
    FUN_10099a6c();

    if (!g_pDispositivoEntrada) {
        void *p = operator_new(0x10);
        g_pDispositivoEntrada = p ? FUN_100e8947() : 0;
        if (!g_pDispositivoEntrada) {
            g_status = 0xC;
            return 0;
        }
    }

    char buffer[0xA8];
    memset(buffer, 0, 0xA8);

    void *tmp = g_pEstadoPrincipal->campo_18; // local; uso não totalmente confirmado

    EntradaNomeada *pEsquerda = FUN_100d1db7(contexto, "  Left");
    if (pEsquerda) {
        g_codigoEsquerda = pEsquerda->byte_11 - '0';
        g_codigoDireita  = pEsquerda->byte_11 - '/';
        pEsquerda->byte_0 = 0;
    }

    if (!FUN_100e8983()) goto erro;
    if (FUN_100e823c() != 0) goto erro;
    if (FUN_100e8331(&g_axis0, &g_axis1, &g_int0, &g_int1) != 0) goto erro;
    if (FUN_100e836e() != 0) goto erro;

    if (valorDouble <= LIMITE_MIN || LIMITE_MAX < valorDouble) {
        int idx = g_pEstadoPrincipal->indiceOuContador;
        valorDouble = (double)idx;

        if (FUN_100e8388(valorDouble) != 0) goto erro;
        if (FUN_100e836e() != 0) goto erro;
    }

    g_pEstadoPrincipal->indiceOuContador = __ftol(valorDouble);
    g_pEstadoPrincipal->campo_48 = g_int0;
    g_pEstadoPrincipal->campo_40 = g_int0 * 2;

    g_flagInvertido = (FUN_100e8450() == 0) ? 1 : 0;

    if (FUN_100e8307(&g_btn0, &g_btn1) != 0) goto erro;

    g_pEstadoPrincipal->pSubestrutura->dword0 = 0;
    g_pEstadoPrincipal->pSubestrutura->dword1 = 0;
    g_pEstadoPrincipal->campo_adc = 0;
    g_pEstadoPrincipal->campo_ae0 = 0;
    g_pEstadoPrincipal->campo_aec = 0x10;

    return 1;

erro:
    g_status = 3;
    return 0;
}
```