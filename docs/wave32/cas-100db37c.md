# Relatório de tradução da função `FUN_100db37c`

## Nome provável (inferência)

Rotina interna do codec **Ogg Vorbis** do FMOD 3.72 para **construir/marcar a tabela de links encadeados** de um arquivo Ogg seekable.  
Provável equivalente aproximado de uma rotina de abertura/escaneamento de links (ex.: `_ov_open2` ou auxiliar de bisseção de serial), mas o nome exato não pode ser confirmado pelo decompilado.

## Assinatura inferida

```c
int FUN_100db37c(
    EstadoCodec* vf,          // param_1
    int64 inicioLink,        // param_2/param_3
    uint64 limiteInferior,   // param_4/param_5
    uint64 limiteSuperior,   // param_6/param_7
    int serialAtual,         // param_8
    int indiceLink           // param_9
);
```

## Visão geral

A função percorre um intervalo de bytes `[limiteInferior, limiteSuperior)` procurando o fim do link Ogg Vorbis cujo número serial é `serialAtual`.  
Ela usa busca binária sobre páginas Ogg: se a página lida tem o serial esperado, avança o limite inferior para depois dessa página; caso contrário, recua o limite superior.  
Ao final, registra o link atual nas tabelas do estado e, se houver próximo link, chama a si mesma recursivamente para processar o próximo segmento encadeado.

## Passo a passo

1. Verifica se `limiteInferior < limiteSuperior` em comparação 64-bit.
2. Enquanto houver intervalo válido:
   - Calcula um ponto médio entre `limiteInferior` e `limiteSuperior`.
   - Se a distância for pequena (`<= 0x2133`), usa diretamente `limiteInferior` em vez da média.
   - Faz seek para o ponto calculado.
   - Lê a próxima página Ogg no buffer local.
   - Se o retorno for `-0x80`, retorna erro `-0x80`.
   - Se a página tiver serial igual a `serialAtual`, avança `limiteInferior` somando os tamanhos locais da página (`local_24 + local_28 + local_30`).
   - Caso contrário, move `limiteSuperior` para o ponto médio.
3. Após o loop, faz seek para o limite inferior encontrado e lê uma página.
4. Se não houver próximo link (limites invertidos, EOF/erro ou leitura negativa):
   - Define `vf->links = indiceLink + 1`.
   - Aloca tabela de offsets 64-bit com `(indiceLink + 2)` entradas.
   - Aloca tabela de inteiros com `(indiceLink + 1)` entradas.
   - Registra `offsets[indiceLink + 1] = limiteInferior`.
5. Caso contrário:
   - Obtém informação do próximo link a partir da página lida.
   - Chama recursivamente `FUN_100db37c` para o próximo segmento, usando os limites superiores originais e o serial do próximo link.
   - Se a recursão retornar `-0x80`, propaga o erro.
6. Registra:
   - `offsets[indiceLink] = inicioLink`
   - `serialnos[indiceLink] = serialAtual`
7. Retorna `0` em sucesso.

## Globais / estruturas / offsets

Estado apontado por `param_1` (inferência de estrutura estilo `OggVorbis_File`):

| Offset | Tipo inferido | Uso |
|---|---:|---|
| `+0x08` / `+0x0C` | `int64` | Valor 64-bit usado como limite inferior inicial na chamada recursiva |
| `+0x34` | `int` | Quantidade de links (`links`) |
| `+0x38` | `int64*` | Tabela de offsets de páginas/links |
| `+0x40` | `int*` | Tabela de seriais por link |

Observações:

- `local_34` é buffer local para uma página Ogg.
- `local_24`, `local_28`, `local_30` são componentes de tamanho da página lida; sua soma avança o cursor após a página (inferência).
- `0x2133` é um limiar usado para evitar bisseção muito próxima do limite inferior (inferência: tamanho mínimo/limiar de página).

## Chamadas importantes

- `FUN_100db346(param_1, offset64)`: seek absoluto para offset 64-bit no stream.
- `FUN_100db063(param_1, buffer, -1, -1)`: lê a próxima página Ogg; retorna `-0x80` em EOF/erro.
- `FUN_100ef795(buffer)`: extrai o serial da página lida.
- `FUN_100ef795(buffer, indiceLink + 1)`: obtém informação/serial do próximo link (inferência).
- `FUN_100d244c(0, tamanho, arquivo, linha)`: alocador interno, equivalente a malloc/calloc com rastreamento de arquivo/linha.
- `__alldiv`: divisão 64-bit usada no cálculo da média.
- `FUN_100db37c`: chamada recursiva para processar o próximo link encadeado.

## Pseudocódigo limpo

```c
int FUN_100db37c(EstadoCodec* vf,
                 int64 inicioLink,
                 uint64 lo,
                 uint64 hi,
                 int serialAtual,
                 int idx)
{
    uint64 cur = hi;
    uint64 encontrado = hi;   // local_1c

    if (lo < hi) {
        do {
            uint64 mid;

            if (cur - lo > 0x2133) {
                mid = (cur + lo) / 2;   // __alldiv
            } else {
                mid = lo;
            }

            seek(vf, mid);

            PaginaOgg pg;
            int64 r = ler_pagina_ogg(vf, &pg, -1, -1);
            if (r == -0x80) {
                return -0x80;
            }

            if (r < 0 || serial_da_pagina(pg) != serialAtual) {
                cur = mid;              // recua limite superior
                if (r >= 0) {
                    encontrado = r;     // artefato do decompilado; valor efetivo depende da leitura
                }
            } else {
                lo += pg.tamanhoCabecalho
                    + pg.tamanhoCorpo
                    + pg.tamanhoExtra;  // local_24 + local_28 + local_30
            }
        } while (lo < cur);
    }

    encontrado = /* limite inferior final encontrado */ lo;

    seek(vf, encontrado);

    PaginaOgg pg;
    int64 r = ler_pagina_ogg(vf, &pg, -1, -1);
    if (r == -0x80) {
        return -0x80;
    }

    if (hi < lo || r < 0) {
        vf->links = idx + 1;
        vf->offsets = alocar((idx + 2) * sizeof(int64));
        vf->serialnos = alocar((idx + 1) * sizeof(int));
        vf->offsets[idx + 1] = lo;
    } else {
        int proximoSerial = info_proximo_link(pg, idx + 1); // inferência
        int rc = FUN_100db37c(
            vf,
            encontrado,
            vf->offset64,          // *(vf + 8)/(+0xC), inferência
            vf->offset64High,
            hiLow,                 // param_6/param_7 originais
            hiHigh,
            proximoSerial
            /* idx + 1 inferido, mas não aparece explicitamente no decompilado */
        );
        if (rc == -0x80) {
            return -0x80;
        }
    }

    vf->offsets[idx] = inicioLink;
    vf->serialnos[idx] = serialAtual;

    return 0;
}
```