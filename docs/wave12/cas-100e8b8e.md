# Relatório de reversão — `FUN_100e8b8e`

## Nome provável (inferência)
`InicializarTabelasFloatPotenciaDe2` / `BuildPowerOfTwoFloatTables` — função de inicialização que preenche tabelas globais de `float` com tamanhos potência de 2 (32 a 4096).  
**Parâmetros:** nenhum (`void`).  
**Retorno:** `void`.

## Visão geral passo a passo
1. Inicializa `pfVar3 = 32` (`0x20`) e `pfVar1 = 32`.
2. Entra em laço `do { ... } while (pfVar3 < 0x1001)`; portanto processa `n = 32, 64, 128, 256, 512, 1024, 2048, 4096`.
3. Para cada `n`, seleciona um array global de `float` conforme o valor de `n`.
4. Se o ponteiro selecionado for não nulo e `n > 0`, zera o índice `local_8` e preenche `n` elementos.
5. Para cada índice `i` de `0` a `n-1`, calcula:
   - fase/valor intermediário: `FUN_100f9144((((float)i + _DAT_101004b0) / (float)n) * _DAT_10103b48)`
   - valor final: `FUN_100f9144(valor_intermediario * valor_intermediario * _DAT_10103b48)`
   - armazena como `float` na tabela.
6. Incrementa `i`, avança o ponteiro de destino e repete até preencher `n` floats.
7. Dobra `n` (`n *= 2`) e repete até `n >= 4097`.

## Globais e estruturas (offsets/inferências)
Tabelas globais de `float`, uma por tamanho:

| `n` | Endereço global | Tamanho aproximado |
|---:|---|---:|
| 32 | `0x10147ba4` | 128 bytes |
| 64 | `0x10143ca4` | 256 bytes |
| 128 | `0x10143da4` | 512 bytes |
| 256 | `0x10143fa4` | 1024 bytes |
| 512 | `0x101443a4` | 2048 bytes |
| 1024 | `0x10144ba4` | 4096 bytes |
| 2048 | `0x10145ba4` | 8192 bytes |
| 4096 | `0x1013fca4` | 16384 bytes |

Constantes globais usadas:

- `_DAT_101004b0` (`0x101004b0`): aditivo no índice, provável `0.5` (inferência).
- `_DAT_10103b48` (`0x10103b48`): multiplicador usado tanto na fase quanto na amplitude, provável constante angular (ex.: π), inferência.

Não há estrutura complexa identificada; são arrays planos de `float`.

## Chamadas importantes
- `FUN_100f9144`: função matemática não identificada no trecho.  
  **Inferência:** provável `sin`/seno, porque recebe `double`, usa constante angular e é aplicada duas vezes na geração dos valores. Pode ser outra função trigonométrica; marcar como incerto.

## Pseudocódigo limpo (inferências marcadas)

```c
void FUN_100e8b8e(void)
{
    int n;
    float *tabela;

    for (n = 32; n < 4097; n <<= 1) {
        tabela = selecionar_tabela_global(n); // mapeamento por tamanho, ver tabela acima

        if (tabela != NULL) {
            for (int i = 0; i < n; i++) {
                double fase = (((double)i + C0) / (double)n) * C1; // C0=_DAT_101004b0, C1=_DAT_10103b48
                double x = FUN_100f9144(fase);                     // inferido: seno
                double y = x * x * C1;
                tabela[i] = (float)FUN_100f9144(y);                // inferido: seno
            }
        }
    }
}
```

**Observação de inferência:** a semântica exata de `FUN_100f9144` e o propósito final das tabelas (janela, envelope, tabela trigonométrica, etc.) não podem ser confirmados apenas por este trecho; o código claramente inicializa tabelas de `float` potência de 2 usando uma transformação trigonométrica provável.