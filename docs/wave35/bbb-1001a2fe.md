# Relatório de tradução — `FUN_1001a2fe`

## Nome provável (inferência)
`bbCreateTCPStream` / `CreateTCPStream` — criação de um stream TCP (Blitz3D), com conexão a um host remoto e porta remota, opcionalmente fazendo bind em porta local.

## Assinatura provável (inferência)
```c
int CreateTCPStream(host, remotePort, localPort)
```
- `host` (`EBP+8`): valor/objeto de string do host a resolver; se não nulo, é liberado após a resolução.
- `remotePort` (`EBP+0xC`): porta remota, convertida com `htons`.
- `localPort` (`EBP+0x10`): porta local opcional; se diferente de 0, faz bind antes da conexão. O mesmo slot é reutilizado para retornar o handle do stream.
- Retorno: handle do stream TCP criado, ou `0` em falha.

## Visão geral
A função só executa se a flag global de subsistema de rede estiver ativa. Resolve o host para um endereço IPv4, cria um socket TCP, opcionalmente faz bind em uma porta local, conecta ao endereço/porta remotos e, em sucesso, cria/registra um objeto de stream TCP, retornando seu handle.

## Passo a passo
1. Chama `FUN_1007622c()` (provável prólogo/configuração de exceções).
2. Verifica `DAT_100facd8`; se for zero, retorna `0`.
3. Lê `host = *(EBP+8)`.
4. `ip = FUN_1001a407(host)` — provável resolução de host para IPv4.
5. Se `host != 0`, chama `FUN_10004083()` e `FUN_10003f9a(host)` — provável limpeza/liberação do host.
6. Se `ip == -1`, encerra com retorno `0`.
7. Cria socket: `socket = FUN_10087126(2, 1, 0)` (`AF_INET`, `SOCK_STREAM`, protocolo 0).
8. Se `socket == -1`, encerra com retorno `0`.
9. Se `localPort != 0`:
   - monta `sockaddr_in` em `EBP-0x1C`: família `2`, porta `htons(localPort)`, endereço `0.0.0.0`;
   - chama `FUN_10087120(socket, &sockaddr, 16)` — provável `bind`;
   - se falhar, fecha o socket e retorna `0`.
10. Monta `sockaddr_in` em `EBP-0x2C`: família `2`, porta `htons(remotePort)`, endereço `ip`.
11. Chama `FUN_1008712C(socket, &sockaddr, 16)` — provável `connect`.
12. Se a conexão falhar, fecha o socket e retorna `0`.
13. Aloca objeto de 24 bytes (`0x18`) com `operator_new`.
14. Se a alocação for válida, chama `FUN_100199ab(socket, 0)` — provável construtor/fábrica do stream TCP — obtendo `handle`.
15. Armazena `handle` em `EBP+0x10`.
16. Chama `FUN_1001ad4d(EBP-0x14, &handle)` — provável registro/inserção do stream em lista/mapa global.
17. Retorna `handle`.

## Globais e estruturas (offsets)
- `DAT_100facd8`: flag global de inicialização/disponibilidade da rede (inferência).
- Parâmetros na pilha:
  - `EBP+8`: host.
  - `EBP+0xC`: porta remota.
  - `EBP+0x10`: porta local de entrada / handle de saída.
- Locais na pilha:
  - `EBP-0x2C` a `EBP-0x1D`: `sockaddr_in` para conexão remota.
  - `EBP-0x1C` a `EBP-0x0D`: `sockaddr_in` para bind local.
  - `EBP-0x14`: campo reutilizado/variável local usada em `FUN_1001ad4d` (inferência).
  - `EBP-4`: estado de exceção.
  - `EBP-0xC`: `ExceptionList` salvo.
- Objeto alocado: 24 bytes (`0x18`), provável estrutura de stream TCP (inferência).

## Chamadas importantes
- `FUN_1007622c`: prólogo/configuração de exceções (inferência).
- `FUN_1001a407`: resolução de host para IPv4 (inferência).
- `FUN_10004083`, `FUN_10003f9a`: limpeza/liberação do host (inferência).
- `FUN_10087126`: criação de socket (inferência: `socket`).
- `FUN_100870ea`: conversão de porta (inferência: `htons`).
- `FUN_10087120`: bind local (inferência).
- `FUN_1008712c`: conexão remota (inferência: `connect`).
- `FUN_100870c6`: fechamento de socket (inferência: `closesocket`).
- `operator_new(0x18)`: alocação do objeto de stream.
- `FUN_100199ab`: criação/inicialização do stream TCP (inferência).
- `FUN_1001ad4d`: registro do stream em estrutura global (inferência).

## Pseudocódigo limpo
```c
int CreateTCPStream(host, remotePort, localPort)
{
    if (!g_networkReady)                 // DAT_100facd8
        return 0;

    ip = ResolveHost(host);              // FUN_1001a407
    if (host != 0)
        FreeHost(host);                  // FUN_10004083 / FUN_10003f9a

    if (ip == -1)
        return 0;

    socket = socket(AF_INET, SOCK_STREAM, 0); // FUN_10087126
    if (socket == -1)
        return 0;

    if (localPort != 0) {
        sockaddr_in local;
        local.sin_family = AF_INET;
        local.sin_port   = htons(localPort);
        local.sin_addr   = INADDR_ANY;
        memset(local.sin_zero, 0, 8);

        if (bind(socket, &local, 16) != 0) { // FUN_10087120
            closesocket(socket);             // FUN_100870c6
            return 0;
        }
    }

    sockaddr_in remote;
    remote.sin_family = AF_INET;
    remote.sin_port   = htons(remotePort);
    remote.sin_addr   = ip;
    memset(remote.sin_zero, 0, 8);

    if (connect(socket, &remote, 16) != 0) { // FUN_1008712c
        closesocket(socket);                 // FUN_100870c6
        return 0;
    }

    obj = new 0x18;                         // operator_new
    handle = 0;
    if (obj != NULL)
        handle = CreateTcpStreamObject(socket, 0); // FUN_100199ab

    localPort = handle;
    RegisterStream(&localPort, &handle);     // FUN_1001ad4d

    return handle;
}
```