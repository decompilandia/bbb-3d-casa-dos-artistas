# Relatório de tradução — `FUN_100c2e5c`

## Nome provável
Rotina rápida de descompressão DEFLATE / `inflate_fast` (inferência). Trata-se de um decodificador de blocos DEFLATE com tabelas de códigos de literais/comprimentos e distâncias, cópia com janela deslizante e saída em buffer.

## Assinatura inferida
```c
int fast_inflate(
    uint lbits,          // param_1: quantidade de bits da tabela de literais/comprimentos
    uint dbits,          // param_2: quantidade de bits da tabela de distâncias
    code *lcode,         // param_3: tabela de códigos de literais/comprimentos
    code *dcode,         // param_4: tabela de códigos de distâncias
    inflate_ctx *state,  // param_5: contexto de saída/janela/bits
    z_stream *strm       // param_6: fluxo de entrada/saída
);
```

## Parâmetros
- `param_1` (`lbits`): inicialmente índice/máscara da tabela de literais; depois reutilizado como `hold`.
- `param_2` (`dbits`): inicialmente índice/máscara da tabela de distâncias; depois reutilizado como valor de distância e código de retorno.
- `param_3` (`lcode`): ponteiro para tabela de códigos de literais/comprimentos.
- `param_4` (`dcode`): ponteiro para tabela de códigos de distâncias.
- `param_5` (`state`): contexto com ponteiros de saída, janela e estado de bits.
- `param_6` (`strm`): estrutura de fluxo, com `next_in`, `avail_in`, `total_in` e `msg`.

## Passo a passo
1. Carrega `next_in`, `avail_in`, `next_out`, `hold`, `bits` e calcula o espaço restante de saída (`left`).
2. Garante pelo menos 20 bits em `hold`, lendo bytes da entrada quando necessário.
3. Consulta a tabela `lcode` usando `hold & mask[lbits]`.
4. Se o código for literal (`op == 0`), consome seus bits, decrementa o espaço de saída e escreve o byte literal.
5. Se for código de comprimento (`op & 0x10`):
   - lê bits extras para obter o comprimento;
   - garante bits suficientes para a distância;
   - consulta `dcode`, percorrendo sub-tabelas se necessário;
   - lê bits extras para obter a distância;
   - copia `comprimento` bytes da janela/saída anterior para a saída atual, tratando wrap da janela;
   - atualiza `left`.
6. Se for fim de bloco (`op & 0x20`), finaliza e retorna `1`.
7. Se for código inválido (`op & 0x40` sem `0x20`), define mensagem de erro e retorna `-3`.
8. Se for salto de tabela, consome os bits do código atual e recalcula o ponteiro da sub-tabela.
9. Repete enquanto houver espaço de saída suficiente (`left >= 0x102`) e entrada suficiente (`avail_in >= 10`).
10. Ao sair, retrocede a entrada consumida conforme os bits restantes em `hold`, atualiza `strm` e `state`, e retorna `0`, `1` ou `-3`.

## Globais e estruturas

### Global
- `DAT_1011b880`: tabela de máscaras de bits, indexada por quantidade de bits; valores inferidos como `(1 << n) - 1`.

### `strm` (`param_6`, offsets usados)
- `+0x00`: `next_in` (`byte *`)
- `+0x04`: `avail_in` (`uint`)
- `+0x08`: `total_in` (`uint`)
- `+0x18`: `msg` (`char *`, índice 6 em `int *`)

### `state` (`param_5`, offsets usados)
- `+0x1c`: `bits` (`uint`)
- `+0x20`: `hold` (`uint`)
- `+0x28`: início da saída/janela base (`byte *`) (inferência)
- `+0x2c`: topo/limite superior da janela (`byte *`) (inferência)
- `+0x30`: limite de saída (`byte *`) (inferência)
- `+0x34`: `next_out` (`byte *`)

### Entrada de tabela de código (tamanho 8 bytes, offsets usados)
- `+0x00`: `op` (`byte`)
- `+0x01`: `bits` (`byte`)
- `+0x04`: `val` (`int`)

### Strings referenciadas
- `s_invalid_distance_code_1011a650`
- `s_invalid_literal_length_code_1011a668`

## Chamadas importantes
Nenhuma chamada de função externa é feita nesta rotina. Ela é autocontida e opera diretamente sobre ponteiros, tabelas e estado. As referências importantes são à tabela global de máscaras e às strings