# Relatório de tradução — `FUN_100da8b2`

## Nome provável (inferência)
`CarregarRecursoPorIdNoStream` / rotina de localização e leitura de um recurso identificado por 4 bytes em um stream.

## Assinatura observada
```c
undefined4 FUN_100da8b2(
    int param_1,          // contexto/objeto com stream e ponteiro para gerenciador
    int param_2,          // buffer de destino (id + payload)
    undefined4 param_3,   // não usado no código observado (inferência: reservado/flags)
    undefined4 param_4,   // repassado para FUN_100dd030 (inferência: modo/flags)
    undefined4 *param_5   // saída de status/tamanho (inferência)
);
```

## Parâmetros
- `param_1`: estrutura de contexto. Campos usados:
  - `+0x30`: ponteiro para estrutura secundária.
  - `+0x34`: handle/stream de arquivo.
- `param_2`: ponteiro para buffer de destino. O id de 4 bytes é lido em `param_2`; o payload é lido em `param_2 + 4`.
- `param_3`: não referenciado no corpo; provavelmente reservado (inferência).
- `param_4`: repassado para `FUN_100dd030`.
- `param_5`: ponteiro de saída; em falha recebe `0`.

## Globais/estruturas e offsets
- `param_1 + 0x30`: ponteiro para estrutura secundária.
- `estrutura_secundaria + 0x164`: handle/gerenciador de recursos (`local_c`).
- `param_1 + 0x34`: stream/handle de arquivo (`uVar4`).
- `local_8`: tamanho do recurso encontrado.
- `local_10`: valor de 4 bytes lido para validação adicional.
- `local_c`: handle/gerenciador obtido de `*(param_1 + 0x30) + 0x164`.
- Buffer de destino:
  - offset `0`: id de 4 bytes.
  - offset `4`: payload do recurso.

## Passo a passo
1. Salva `param_1` em `iVar1` e `param_2` em `iVar2`.
2. Inicializa `local_8 = 0`.
3. Obtém `local_c = *(*(param_1 + 0x30) + 0x164)`.
4. Zera o contador local `param_1 = 0`.
5. Obtém o stream `uVar4 = *(iVar1 + 0x34)`.
6. Entra em loop de busca:
   - Lê 4 bytes do stream para `iVar2` (id candidato).
   - Se não leu exatamente 4 bytes, falha.
   - Chama `FUN_100dcdc0(local_c, iVar2, 0, 0, &local_8)` para localizar o recurso pelo id e obter seu tamanho.
   - Se não encontrado:
     - Faz seek relativo de `-3` bytes no stream (`0xfffffffd`, modo `1`), permitindo busca sobreposta.
   - Se encontrado:
     - Se não for a primeira iteração (`param_1 != 0`):
       - Salva a posição atual do stream.
       - Faz seek relativo de `+local_8` bytes.
       - Lê 4 bytes em `local_10`.
       - Se a leitura não for de 4 bytes, falha.
       - Valida que `(char)local_10 == -1` e que `(local_10 & 0xe000) == 0xe000`; caso contrário marca como não encontrado.
       - Restaura a posição salva do stream.
     - Se marcado como não encontrado, faz seek relativo de `-3` bytes.
   - Incrementa o contador `param_1`.
   - Atualiza `uVar4 = *(iVar1 + 0x34)`.
   - Repete enquanto o recurso não tiver sido encontrado (`param_2 == 0`).
7. Após encontrar o recurso, lê `local_8` bytes do stream para `iVar2 + 4`.
8. Se a quantidade lida for igual a `local_8` e diferente de zero:
   - Chama `FUN_100dd030(local_c, iVar2, param_4, param_5)`.
   - Retorna `1`.
9. Caso contrário:
   - Define `*param_5 = 0`.
   - Retorna `0`.

## Chamadas importantes
- `FUN_100d2ed8(buffer, tamanho_item, quantidade, stream)`: leitura do stream (inferência: fread-like).
- `FUN_100dcdc0(gerenciador, id, 0, 0, &tamanho)`: busca/validação de recurso por id e obtenção do tamanho (inferência).
- `FUN_100d3156(stream, deslocamento, modo)`: posicionamento/seek no stream (inferência).
- `FUN_100d3235(stream)`: obtenção/salvamento da posição atual do stream (inferência).
- `FUN_100dd030(gerenciador, buffer, param_4, param_5)`: finalização/processamento do recurso encontrado (inferência).

## Pseudocódigo limpo
```c
int CarregarRecursoPorIdNoStream(Contexto *ctx, void *buffer, int reservado, int modo, int *saida)
{
    int *stream = ctx->stream;          // ctx + 0x34
    void *gerenciador = ctx->secundaria->campo_164; // ctx + 0x30 -> +0x164
    int tamanho = 0;
    int tentativas = 0;
    int encontrado = 0;

    while (!encontrado) {
        if (fread_like(buffer, 1, 4, stream) != 4)
            goto falha;

        encontrado = buscar_recurso(gerenciador, buffer, 0, 0, &tamanho);

        if (!encontrado) {
            seek_like(stream, -3, 1); // 0xfffffffd
        } else {
            if (tentativas != 0) {
                int pos_salva = tell_like(stream);
                seek_like(stream, tamanho, 1);

                uint valor;
                if (fread_like(&valor, 1, 4, stream) != 4)
                    goto falha;

                if ((char)valor != -1 || (valor & 0xe000) != 0xe000)
                    encontrado = 0;

                seek_like(stream, pos_salva, 0);
            }

            if (!encontrado)
                seek_like(stream, -3, 1); // 0xfffffffd
        }

        tentativas++;
        stream = ctx->stream;
    }

    if (fread_like((char *)buffer + 4, 1, tamanho, stream) == tamanho && tamanho != 0) {
        finalizar_recurso(gerenciador, buffer, modo, saida);
        return 1;
    }

falha:
    *saida = 0;
    return 0;
}
```