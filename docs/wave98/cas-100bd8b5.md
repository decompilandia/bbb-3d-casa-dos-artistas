# Relatório de tradução — `FUN_100bd8b5`

## Nome provável
`Inicializar textura/recurso de imagem a partir de nome e dados` *(inferência)*

## Assinatura observada
```c
void FUN_100bd8b5(
    int param_1,          // contexto/gerenciador (inferência)
    int param_2,          // objeto/estrutura de textura (inferência)
    char *param_3,        // nome/caminho textual (inferência)
    unsigned char param_4,// byte de configuração/flags (inferência)
    int param_5,          // dados de origem (inferência)
    unsigned int param_6  // tamanho dos dados em bytes (inferência)
);
```

## Parâmetros
- `param_1`: contexto de alocação/gerenciamento ou dispositivo associado ao recurso *(inferência)*.
- `param_2`: estrutura do recurso/textura que receberá os campos preenchidos *(inferência)*.
- `param_3`: string de identificação, provavelmente nome ou caminho do arquivo *(inferência)*.
- `param_4`: valor de configuração armazenado no recurso, possivelmente formato/flags *(inferência)*.
- `param_5`: ponteiro para os dados de origem a serem copiados *(inferência)*.
- `param_6`: quantidade de bytes a alocar/copiar para o buffer de dados *(inferência)*.

## Passo a passo
1. Valida se `param_1`, `param_2`, `param_3` e `param_5` são não nulos.
2. Calcula o tamanho da string `param_3` com `_strlen`.
3. Aloca um buffer de `strlen(param_3) + 1` bytes via `FUN_100b1aa8(param_1, ...)`.
4. Copia `param_3` para esse buffer via `FUN_100a41f0`.
5. Aloca um buffer de `param_6` bytes via `FUN_100b1aa8(param_1, param_6)`.
6. Copia `param_6` bytes de `param_5` para o buffer recém-alocado via `FUN_10099c40`.
7. Chama `FUN_100b5da1(param_1, param_2, 0x10, 0)`, possivelmente registrando o objeto com tipo `0x10` *(inferência)*.
8. Define o bit `0x10` no campo de flags em `param_2 + 0xb8`.
9. Define o bit `0x10` no byte de flags em `param_2 + 9`.
10. Armazena o ponteiro da string copiada em `param_2 + 0xc4`.
11. Armazena o ponteiro do buffer de dados em `param_2 + 0xc8` (`200` decimal).
12. Armazena `param_6` em `param_2 + 0xcc`.
13. Armazena `param_4` em `param_2 + 0xd0`.

## Globais / estruturas (offsets)
Estrutura apontada por `param_2` *(inferência)*:

| Offset | Tipo | Uso observado |
|---|---:|---|
| `+0x09` | `byte` | flags; recebe `|= 0x10` |
| `+0xb8` | `uint` | flags; recebe `|= 0x10` |
| `+0xc4` | `void*` / `char*` | ponteiro para nome/caminho copiado |
| `+0xc8` (`200`) | `void*` | ponteiro para buffer de dados copiado |
| `+0xcc` | `unsigned int` | tamanho dos dados em bytes |
| `+0xd0` | `unsigned char` | valor de configuração `param_4` |

Não foram observadas variáveis globais nomeadas diretamente na função.

## Chamadas importantes
- `_strlen`: calcula o tamanho da string de entrada.
- `FUN_100b1aa8(param_1, tamanho)`: alocação de memória associada ao contexto `param_1` *(inferência)*.
- `FUN_100a41f0(destino, origem)`: cópia de string *(inferência)*.
- `FUN_10099c40(destino, origem, tamanho)`: cópia de bloco de dados, equivalente a `memcpy` *(inferência)*.
- `FUN_100b5da1(param_1, param_2, 0x10, 0)`: registro/inicialização do objeto com tipo `0x10` *(inferência)*.

## Pseudocódigo limpo
```c
void FUN_100bd8b5(
    Contexto *ctx,
    Recurso *recurso,
    char *nome,
    unsigned char config,
    void *dadosOrigem,
    unsigned int tamanhoDados
) {
    if (ctx == NULL || recurso == NULL || nome == NULL || dadosOrigem == NULL) {
        return;
    }

    size_t tamanhoNome = strlen(nome) + 1;

    char *nomeCopia = alocar(ctx, tamanhoNome);
    copiarString(nomeCopia, nome);

    void *dadosCopia = alocar(ctx, tamanhoDados);
    copiarMemoria(dadosCopia, dadosOrigem, tamanhoDados);

    registrarObjeto(ctx, recurso, 0x10, 0);

    recurso->flags32 |= 0x10;
    recurso->flags8 |= 0x10;

    recurso->nome = nomeCopia;
    recurso->dados = dadosCopia;
    recurso->tamanhoDados = tamanhoDados;
    recurso->config = config;
}
```