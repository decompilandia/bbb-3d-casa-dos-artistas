# Relatório de função decompilada

## Nome provável
`LerBytesDeStream` / equivalente a `ReadBytes` ou `ReadData` de um stream/arquivo associado a `param_1` (inferência).

## Assinatura observada
```c
uint FUN_100da7eb(
    int param_1,
    undefined4 param_2,
    undefined4 param_3,
    byte *param_4,
    uint *param_5
);
```

- `param_1`: ponteiro/objeto principal do stream ou arquivo (inferência).
- `param_2`, `param_3`: presentes na assinatura, mas não são usados no corpo visível (inferência/observação).
- `param_4`: buffer de destino.
- `param_5`: ponteiro para quantidade solicitada; na saída recebe quantidade efetivamente lida.

## Retorno
- `1` quando a leitura ocorre sem atingir limite/EOF e sem leitura parcial (inferência).
- `0` quando `param_4 == NULL`, quando a quantidade solicitada excede o restante disponível, ou quando a leitura efetiva difere da solicitada.

## Passo a passo
1. Inicializa `status = 0x1000000`.
2. Se `param_4 == NULL`:
   - define `*param_5 = 0`;
   - define `status = 0`;
   - pula o restante.
3. Caso contrário:
   - obtém a posição atual do handle em `param_1 + 0x34` via `FUN_100d3235`;
   - calcula o total disponível como `*(param_1 + 0x4c4) + *(param_1 + 0x4c8)`;
   - se `total <= *param_5 + posicao_atual`:
     - recalcula a posição atual;
     - marca `status = 0`;
     - ajusta `*param_5 = total - posicao_atual`, ou seja, limita a leitura ao restante disponível.
   - salva a quantidade solicitada em `uVar3 = *param_5`;
   - chama `FUN_100d2ed8(param_4, 1, uVar3, handle)` para ler os bytes;
   - atualiza `*param_5` com a quantidade efetivamente lida;
   - se a quantidade lida for diferente da solicitada, marca `status = 0`;
   - se o bit `0x10` do byte em `*(param_1 + 0x30) + 0x124` estiver ativo:
     - percorre `uVar3 >> 1` palavras de 16 bits;
     - troca a ordem dos bytes de cada palavra;
   - se o bit `0x8` do mesmo byte estiver ativo:
     - percorre `uVar3` bytes;
     - aplica XOR com `0x80` em cada byte;
   - converte `status` com `status >> 24`.
4. Retorna `status`.

## Globais / estruturas e offsets
- `param_1 + 0x30`: ponteiro para estrutura de metadados/flags (inferência).
- `param_1 + 0x34`: handle/stream/`FILE*` usado por `FUN_100d3235` e `FUN_100d2ed8` (inferência).
- `param_1 + 0x4c4`: inteiro usado no cálculo do limite total (inferência).
- `param_1 + 0x4c8`: inteiro usado no cálculo do limite total (inferência).
- `*(param_1 + 0x30) + 0x124`: byte de flags:
  - bit `0x10`: ativa troca de bytes em palavras de 16 bits (inferência).
  - bit `0x8`: ativa XOR de cada byte com `0x80` (inferência).

## Chamadas importantes
- `FUN_100d3235(handle)`: provável obtenção da posição atual do stream/arquivo, equivalente a `ftell` (inferência).
- `FUN_100d2ed8(buffer, 1, count, handle)`: provável leitura de bytes, equivalente a `fread` (inferência).

## Observações
- As transformações pós-leitura usam `uVar3`, ou seja, a quantidade solicitada antes da leitura, e não necessariamente a quantidade efetivamente lida (observação do código).
- `param_2` e `param_3` não aparecem no corpo visível; podem ser parâmetros de interface/ABI não utilizados (inferência).

## Pseudocódigo limpo
```c
uint LerBytesDeStream(int streamObj, undefined4 unused1, undefined4 unused2,
                      byte *buffer, uint *size)
{
    uint status = 0x1000000;

    if (buffer == NULL) {
        *size = 0;
        status = 0;
    } else {
        void *handle = *(void **)(streamObj + 0x34);

        int pos = FUN_100d3235(handle);
        int total = *(int *)(streamObj + 0x4c4) + *(int *)(streamObj + 0x4c8);

        if ((uint)total <= *size + (uint)pos) {
            pos = FUN_100d3235(handle);
            status = 0;
            *size = (uint)total - (uint)pos;
        }

        uint requested = *size;
        uint read = FUN_100d2ed8(buffer, 1, requested, handle);
        *size = read;

        if (read != requested) {
            status = 0;
        }

        byte flags = *(byte *)(*(int *)(streamObj + 0x30) + 0x124);

        if ((flags & 0x10) != 0) {
            byte *p = buffer;
            for (uint i = requested >> 1; i != 0; i--) {
                ushort word = *(ushort *)p;
                *(ushort *)p = (word << 8) | (word >> 8);
                p += 2;
            }
        }

        if ((flags & 0x08) != 0) {
            for (uint i = requested; i != 0; i--) {
                *buffer ^= 0x80;
                buffer++;
            }
        }

        status >>= 24;
    }

    return status;
}
```