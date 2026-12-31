# Relatório de tradução — `FUN_1008cedb`

## Nome provável
`FMUSIC_AllocModule` / alocador-inicializador de módulo musical (`FMUSIC_MODULE`) — **inferência**.  
A função não recebe parâmetros, aloca uma estrutura de módulo, inicializa campos e retorna seu ponteiro; em falha retorna `0` e define código de erro global.

## Assinatura inferida
```c
void *FUN_1008cedb(void);
```

## Parâmetros
- Nenhum.

## Retorno
- Ponteiro para a estrutura alocada em caso de sucesso.
- `0` em caso de falha.

## Passo a passo
1. Lê `iVar4 = *(int *)(PTR_DAT_100e885c + 0x48)`.
2. Se `iVar4 == 0`, define `DAT_100feaf4 = 3` e retorna `0`.
3. Caso contrário, lê `iVar1 = *(int *)(PTR_DAT_100e885c + 0x40)`.
4. Aloca bloco de `0xa00` bytes via `FUN_10091c33(0, 0xa00, "C:\\dev\\fmod360src\\src\\fmusic.c", 0xbc)`.
5. Se a alocação falhar, define `DAT_100feaf4 = 0xc` e retorna `0`.
6. Se a alocação for bem-sucedida:
   - zera campos nos offsets `0x118`, `0x114`, `0x120`, `0x5e4`, `0x5e8`;
   - aloca buffer de tamanho `(iVar1 / iVar4) * 6` via `FUN_10091c33(..., 0xc9)` e armazena em `+0x5ec`;
   - zera campos nos offsets `0x5f4`, `0x5f8`, `0x5f0`;
   - zera 256 inteiros a partir de `+0x5fc`;
   - chama `FUN_10088ce8()` e armazena resultado em `+0x5dc`;
   - define `+0x49c = 0x3f800000` (1.0f);
   - define `+0x0c = iVar2 + 8`;
   - define `*(iVar2 + 8) = iVar2 + 8`;
   - define `+0x498 = 0x3f800000` (1.0f);
   - define `+0x5e0 = 0`;
   - define `+0x9fc = 0`;
   - define byte `+0x5ad = 1`;
   - define `+0x04 = iVar2`;
   - define `+0x00 = iVar2`;
   - retorna `iVar2`.

## Globais e estruturas
- `PTR_DAT_100e885c`: ponteiro para estrutura/global de contexto; campos usados:
  - `+0x40`: valor inteiro usado no cálculo do tamanho do buffer secundário (**inferência**: contador/capacidade relacionada a padrões/canais).
  - `+0x48`: valor inteiro usado como divisor; se zero, erro.
- `DAT_100feaf4`: código de erro global (**inferência**: `FMUSIC_Error`).
  - `3`: erro quando `+0x48 == 0`.
  - `0xc`: erro de memória/alocação falhou.
- Estrutura alocada (`iVar2`), tamanho `0xa00`:
  - `+0x00`: ponteiro/autorreferência (`iVar2`).
  - `+0x04`: ponteiro/autorreferência (`iVar2`).
  - `+0x08`: cabeça/lista interna (`iVar2 + 8`).
  - `+0x0c`: ponteiro para `+0x08`.
  - `+0x114`: zerado.
  - `+0x118`: zerado.
  - `+0x120`: zerado.
  - `+0x498`: `1.0f`.
  - `+0x49c`: `1.0f`.
  - `+0x5ad`: byte `1`.
  - `+0x5dc`: resultado de `FUN_10088ce8()`.
  - `+0x5e0`: zerado.
  - `+0x5e4`: zerado.
  - `+0x5e8`: zerado.
  - `+0x5ec`: buffer alocado de tamanho `(iVar1 / iVar4) * 6`.
  - `+0x5f0`: zerado.
  - `+0x5f4`: zerado.
  - `+0x5f8`: zerado.
  - `+0x5fc` até `+0x9fb`: 256 inteiros zerados.
  - `+0x9fc`: zerado.

## Chamadas importantes
- `FUN_10091c33(0, size, arquivo, linha)`: alocador com rastreamento de depuração (**inferência**: `FSOUND_Malloc`/`FSOUND_Calloc`).
- `FUN_10088ce8()`: chamada auxiliar cujo retorno é armazenado em `+0x5dc` (**inferência**: criação/alocação de estrutura auxiliar de canais).

## Pseudocódigo limpo
```c
void *FUN_1008cedb(void)
{
    int divisor = *(int *)(PTR_DAT_100e885c + 0x48);

    if (divisor == 0) {
        DAT_100feaf4 = 3;
        return NULL;
    }

    int valor = *(int *)(PTR_DAT_100e885c + 0x40);

    void *mod = FUN_10091c33(0, 0xa00,
                              "C:\\dev\\fmod360src\\src\\fmusic.c", 0xbc);

    if (mod == NULL) {
        DAT_100feaf4 = 0xc;
        return NULL;
    }

    *(int *)(mod + 0x118) = 0;
    *(int *)(mod + 0x114) = 0;
    *(int *)(mod + 0x120) = 0;
    *(int *)(mod + 0x5e4) = 0;
    *(int *)(mod + 0x5e8) = 0;

    void *buffer = FUN_10091c33(0, (valor / divisor) * 6,
                                "C:\\dev\\fmod360src\\src\\fmusic.c", 0xc9);
    *(void **)(mod + 0x5ec) = buffer;

    *(int *)(mod + 0x5f4) = 0;
    *(int *)(mod + 0x5f8) = 0;
    *(int *)(mod + 0x5f0) = 0;

    int *p = (int *)(mod + 0x5fc);
    for (int i = 0x100; i != 0; i--) {
        *p = 0;
        p++;
    }

    *(void **)(mod + 0x5dc) = FUN_10088ce8();

    void *node = mod + 8;
    *(float *)(mod + 0x49c) = 1.0f;
    *(void **)(mod + 0x0c) = node;
    *(void **)node = node;
    *(float *)(mod + 0x498) = 1.0f;
    *(int *)(mod + 0x5e0) = 0;
    *(int *)(mod + 0x9fc) = 0;
    *(unsigned char *)(mod + 0x5ad) = 1;
    *(void **)(mod + 0x04) = mod;
    *(void **)mod = mod;

    return mod;
}
```