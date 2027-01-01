# Relatório de tradução

## Nome provável
`ConnectTcpStream` / rotina de conexão TCP a host e porta (inferência).

## Assinatura inferida
```c
int ConnectTcpStream(void *streamOrSocket, const char *host, int port);
```

## Parâmetros
- `param_1`: identificador/objeto de socket ou stream a ser conectado (inferência).
- `param_2`: string C com host ou endereço IP (não pode ser nula/vazia).
- `param_3`: porta TCP em formato host (inferência).

## Retorno
- `-1` (`0xffffffff`) em caso de falha de validação, parse do host ou conexão.
- Caso contrário, retorna o resultado de `FUN_100aa35c`, provavelmente `connect` (inferência).

## Passo a passo
1. Valida se `param_2` não é nulo, não é string vazia e se `param_3 != 0`.
2. Zera áreas locais usadas para montar a estrutura de endereço.
3. Chama `FUN_100eeb99(param_2, local_54, 0x2e)` para processar/validar o host, usando `'.'` (`0x2e`) como separador (inferência).
4. Se o parse for bem-sucedido, chama `FUN_100eeb51(local_54, local_20)` para converter o host em bytes de endereço (inferência).
5. Copia 4 bytes do endereço parseado para a estrutura de conexão com `FUN_10099c40(local_10, local_20, 4)` (inferência: cópia de memória).
6. Define a família de endereço como `2` (`AF_INET`, inferência) em `local_14`.
7. Converte a porta com `FUN_100aa320(param_3)` e armazena em `local_12` (inferência: `htons`).
8. Chama `FUN_100aa35c(param_1, &local_14, 0x10)` para efetuar a conexão usando uma estrutura de 16 bytes (inferência: `connect`).
9. Retorna o resultado da conexão.
10. Se alguma validação/parse falhar, chama `FUN_100eeaab(param_1)` (inferência: fechamento/limpeza do socket) e retorna `-1`.

## Globais / estruturas
Nenhuma global é referenciada diretamente no trecho.

Estrutura local montada, compatível com `sockaddr_in` (inferência):
- offset `0`: `local_14` — família de endereço (`AF_INET = 2`)
- offset `2`: `local_12` — porta em network byte order
- offset `4`: `local_10` — endereço IPv4 de 4 bytes, seguido de bytes de preenchimento até 16 bytes

Buffer temporário:
- `local_54[48]`: buffer para processamento do host (inferência).
- `local_20[12]`: bytes do endereço parseado (inferência).

## Chamadas importantes
- `FUN_100eeb99`: parse/validação do host, usando `'.'`.
- `FUN_100eeb51`: conversão do host para endereço binário.
- `FUN_10099c40`: cópia de 4 bytes do endereço.
- `FUN_100aa320`: conversão da porta (inferência: `htons`).
- `FUN_100aa35c`: tentativa de conexão (inferência: `connect`).
- `FUN_100eeaab`: limpeza/fechamento em caso de falha (inferência).
- `_memset`: zeragem de buffers locais.

## Pseudocódigo limpo
```c
int ConnectTcpStream(void *stream, const char *host, int port)
{
    char hostBuffer[48];
    unsigned char addressBytes[12];
    struct sockaddr_in addr;

    if (host == NULL || host[0] == '\0' || port == 0)
        return -1;

    memset(&addr, 0, sizeof(addr)); // inferência: zeragem local

    if (ParseHost(host, hostBuffer, '.') == 0)
        goto fail;

    if (ConvertHostToAddress(hostBuffer, addressBytes) == 0)
        goto fail;

    memcpy(addr.sin_addr, addressBytes, 4); // inferência
    addr.sin_family = AF_INET;              // 2
    addr.sin_port = htons(port);            // inferência

    return Connect(stream, &addr, sizeof(addr)); // inferência

fail:
    CloseOrCleanup(stream); // inferência
    return -1;
}
```