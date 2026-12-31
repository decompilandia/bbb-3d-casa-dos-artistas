# Relatório de tradução — `FUN_100efee4`

## Nome provável (inferência)
`LerProximoRunDeTokens` / `ObterProximoBlocoRLE` — leitor de sequência de tokens de 16 bits com codificação de comprimento (RLE) e estado de consumo.

## Assinatura observada
```c
int LerProximoRunDeTokens(EstadoLeitor *ctx, SaidaToken *out, int consumir);
```

- `ctx` (`int *param_1`): estado do leitor.
- `out` (`ushort *param_2`, usado como `int *`): estrutura de saída com 8 inteiros (32 bytes), pode ser `NULL`.
- `consumir` (`int param_3`): se não-zero, avança o estado; se zero, apenas consulta/preenche saída.

## Retorno
- `0`: fim dos dados (`ctx->indice >= ctx->quantidade`).
- `-1`: token especial com bit `0x400` encontrado; estado avançado em 1.
- `1`: token/bloco normal lido com sucesso.

## Passo a passo
1. Lê `indice = ctx[9]` e `quantidade = ctx[8]`.
2. Se `indice >= quantidade`, retorna `0`.
3. Obtém a palavra 16 bits `w = ctx->dados[indice]`, onde `ctx->dados = (ushort *)ctx[4]`.
4. Se `w & 0x400`:
   - incrementa `ctx[9]`;
   - incrementa contador 64 bits `ctx[0x56]/ctx[0x57]`;
   - retorna `-1`.
5. Se `w` não tem `0x400`:
   - Se `out == NULL` e `consumir == 0`, retorna `1` sem alterar estado.
   - Calcula:
     - `flags1 = w & 0x100`;
     - `flags2 = w & 0x200`;
     - `comprimento = (short)w & 0xFF`.
   - Se `comprimento == 0xFF`, acumula comprimentos estendidos:
     - percorre palavras seguintes;
     - soma seus bytes baixos a `comprimento`;
     - se alguma palavra tiver bit `0x200`, marca `flags2 = 0x200`;
     - para quando o byte baixo lido não for `0xFF`.
   - Se `out != NULL`, preenche:
     - `out[0] = ctx[3] + ctx[0]` (inferência: ponteiro/posição absoluta atual);
     - `out[1] = comprimento total`;
     - `out[2] = flags1`;
     - `out[3] = flags2`;
     - `out[4]/out[5] = valor 64 bits de `ctx[5][indice_final]`;
     - `out[6]/out[7] = contador 64 bits atual `ctx[0x56]/ctx[0x57]`.
   - Se `consumir != 0`:
     - `ctx[3] += comprimento`;
     - incrementa contador 64 bits `ctx[0x56]/ctx[0x57]`;
     - `ctx[9] = indice_final + 1`;
   - retorna `1`.

## Globais/estruturas observadas (offsets em `int`)
Campos inferidos de `ctx` (`int *`):

| Offset | Nome provável | Uso |
|---|---|---|
| `ctx[0]` | `base` | base somada a `ctx[3]` para posição absoluta |
| `ctx[3]` | `posicaoAtual` | offset/posição corrente no fluxo |
| `ctx[4]` | `dados` | ponteiro para array de `ushort` |
| `ctx[5]` | `tabela` | ponteiro para array de `int`/valores 64 bits |
| `ctx[8]` | `quantidade` | quantidade de palavras disponíveis |
| `ctx[9]` | `indice` | índice corrente em `dados` |
| `ctx[0x56]` (86) | `contadorBaixo` | parte baixa de contador 64 bits |
| `ctx[0x57]` (87) | `contadorAlto` | parte alta de contador 64 bits |

Estrutura de saída `out` (`int[8]`):

| Índice | Nome provável | Valor |
|---|---|---|
| `out[0]` | `posicaoAbsoluta` | `ctx[3] + ctx[0]` |
| `out[1]` | `comprimento` | comprimento acumulado |
| `out[2]` | `flag0x100` | bit `0x100` da primeira palavra |
| `out[3]` | `flag0x200` | bit `0x200` acumulado |
| `out[4]` | `valorBaixo` | `ctx[5][indice_final]` |
| `out[5]` | `valorAlto` | sinal/extendido do valor acima |
| `out[6]` | `contadorBaixoAntes` | `ctx[0x56]` antes do consumo |
| `out[7]` | `contadorAltoAntes` | `ctx[0x57]` antes do consumo |

## Chamadas importantes
Nenhuma chamada externa observada; apenas acesso direto a arrays e aritmética de ponteiros.

## Pseudocódigo limpo
```c
int LerProximoRunDeTokens(EstadoLeitor *ctx, SaidaToken *out, int consumir)
{
    int indice = ctx->indice;
    int quantidade = ctx->quantidade;

    if (indice >= quantidade)
        return 0;

    ushort *dados = (ushort *)ctx->dados;
    ushort w = dados[indice];

    if (w & 0x400) {
        ctx->indice = indice + 1;
        incrementar64(&ctx->contadorBaixo, &ctx->contadorAlto);
        return -1;
    }

    if (out == NULL && consumir == 0)
        return 1;

    uint flags1 = (uint)w & 0x100;
    uint flags2 = (uint)w & 0x200;
    uint comprimento = (uint)(short)w & 0xFF;

    int indiceFinal = indice;

    if (comprimento == 0xFF) {
        comprimento = 0xFF;
        ushort *p = &dados[indice];

        do {
            p++;
            indiceFinal++;
            uint b = (uint)(short)*p & 0xFF;
            if (((uint)(short)*p & 0x200) != 0)
                flags2 = 0x200;
            comprimento += b;
        } while (b == 0xFF);
    }

    if (out != NULL) {
        out->posicaoAbsoluta = ctx->posicaoAtual + ctx->base;
        out->comprimento = comprimento;
        out->flag0x100 = flags1;
        out->flag0x200 = flags2;

        int valor = ((int *)ctx->tabela)[indiceFinal];
        out->valorBaixo = valor;
        out->valorAlto = valor >> 31;

        out->contadorBaixoAntes = ctx->contadorBaixo;
        out->contadorAltoAntes = ctx->contadorAlto;
    }

    if (consumir != 0) {
        ctx->posicaoAtual += comprimento;
        incrementar64(&ctx->contadorBaixo, &ctx->contadorAlto);
        ctx->indice = indiceFinal + 1;
    }

    return 1;
}
```