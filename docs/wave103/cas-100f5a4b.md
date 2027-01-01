# Relatório de tradução — `FUN_100f5a4b`

## Nome provável (inferência)
`copiar_blocos_localizados_por_chave` — copia para um buffer de saída blocos de inteiros localizados em uma estrutura indexada, usando uma chave/argumento de busca.

## Assinatura inferida
```c
int copiar_blocos_localizados_por_chave(
    int *descritor,   // param_1
    int *saida,       // param_2
    undefined4 chave, // param_3
    int total_ints    // param_4
);
```

## Parâmetros
- `param_1` (`int *`): ponteiro para descritor/estrutura de dados.  
  - Offset `0x00` (`*param_1`): quantidade de inteiros por bloco/registro (stride em ints).  
  - Offset `0x0C` (`param_1[3]`): ponteiro base para o armazenamento dos blocos.
- `param_2` (`int *`): buffer de saída onde os inteiros copiados são gravados.
- `param_3` (`undefined4`): chave/argumento repassado à função de busca `FUN_100f56eb`.
- `param_4` (`int`): quantidade total de inteiros a preencher no buffer de saída.

## Passo a passo
1. Inicializa o cursor de saída `iVar4 = 0`.
2. Se `param_4 <= 0`, retorna `0` imediatamente.
3. Entra em laço externo enquanto `iVar4 < param_4`.
4. Chama `FUN_100f56eb(param_1, param_3)` para obter o índice de um bloco.
5. Se o retorno for `-1`, aborta e retorna `-1`.
6. Calcula o endereço do bloco encontrado:
   - `base = param_1[3] + (*param_1 * indice * 4)` bytes.
7. Se `*param_1 > 0`, copia `*param_1` inteiros do bloco para o buffer de saída, avançando:
   - ponteiro de saída;
   - cursor `iVar4`;
   - ponteiro de origem.
8. Repete o laço externo até que `iVar4 >= param_4`.
9. Retorna `0` em caso de sucesso.

## Observação importante (inferência)
A função copia blocos inteiros de tamanho `*param_1`. Se `param_4` não for múltiplo desse tamanho, o último bloco pode ultrapassar a quantidade solicitada, pois a verificação de término ocorre apenas após copiar o bloco completo.

## Globais/estruturas (offsets)
- `param_1 + 0x00`: stride do bloco, em quantidade de `int`.
- `param_1 + 0x0C`: ponteiro base dos dados, em bytes/elementos de 4 bytes.

## Chamadas importantes
- `FUN_100f56eb(param_1, param_3)`: busca/localiza um bloco e retorna seu índice; retorna `-1` em caso de falha. Nome provável (inferência): `buscar_indice_bloco`.

## Pseudocódigo limpo
```c
int copiar_blocos_localizados_por_chave(int *descritor, int *saida, undefined4 chave, int total_ints)
{
    int cursor_saida = 0;

    if (total_ints <= 0)
        return 0;

    while (cursor_saida < total_ints) {
        int indice = buscar_indice_bloco(descritor, chave);
        if (indice == -1)
            return -1;

        int *origem = (int *)(descritor[3] + descritor[0] * indice * sizeof(int));
        int *destino = saida + cursor_saida;

        for (int i = 0; i < descritor[0]; i++) {
            *destino = *origem;
            destino++;
            origem++;
            cursor_saida++;
        }
    }

    return 0;
}
```