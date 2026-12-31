# Relatório de tradução — `FUN_100dae4c`

## Nome provável (inferência)

`CarregarAmostraOggVorbis` / equivalente interno de carregamento de amostra/stream Ogg Vorbis (FMOD 3.72, conforme string de depuração `F:\dev\fmodsrc372win\ogg_vorbis\...`).

## Assinatura provável

```c
int CarregarAmostraOggVorbis(
    int fonte_ou_handle,          // param_1
    AmostraOgg *amostra,          // param_2
    void *dados_memoria,          // param_3
    size_t tamanho_dados,         // param_4
    int modo,                     // param_5
    OpenFn callback_abertura,     // param_6
    int param_7,                  // param_7
    int param_8                   // param_8
);
```

## Parâmetros (inferência de papéis)

- `fonte_ou_handle`: fonte original; se for `0`, tratada como `-1`; caso contrário, `callback_abertura(fonte, 0, 0, 1)` é chamada para abrir/acessar a fonte.
- `amostra`: estrutura de saída, zerada no início; tamanho `0x2c8` bytes.
- `dados_memoria`: se não for `NULL`, a carga ocorre a partir de memória.
- `tamanho_dados`: tamanho dos dados em memória.
- `modo`: armazenado em `amostra + 0x2b8`.
- `callback_abertura`: função de abertura; também armazenada em `amostra + 0x2bc`.
- `param_7`, `param_8`: valores auxiliares armazenados em `amostra + 0x2c0` e `amostra + 0x2c4`.

## Passo a passo

1. Guarda `fonte_ou_handle` original em `iVar3`.
2. Se `fonte_ou_handle == 0`, define `fonte_ou_handle = -1`; senão chama `callback_abertura(fonte_ou_handle, 0, 0, 1)`.
3. Zera toda a estrutura `amostra` com `memset(..., 0, 0x2c8)`.
4. Restaura a fonte original em `amostra[0]`.
5. Armazena `modo`, callback, `param_7` e `param_8` nos campos finais da estrutura.
6. Inicializa a subestrutura Ogg em `amostra + 6` (`offset 0x18`) com `FUN_100ef958`.
7. Se `dados_memoria != 0`:
   - prepara/obtém buffer com `FUN_100ef9a1(subestrutura, tamanho_dados)`;
   - copia `dados_memoria` para esse buffer com `FUN_10099c40`;
   - finaliza a carga em memória com `FUN_100efa1f(subestrutura, tamanho_dados)`.
8. Se a fonte aberta não for `-1`, marca `amostra[1] = 1`.
9. Define `amostra[0x0d] = 1`.
10. Aloca 32 bytes (`0x20`) em `amostra[0x12]`, com informação de depuração da linha `0x290`.
11. Aloca `amostra[0x0d] << 4` bytes, ou seja 16 bytes, em `amostra[0x13]`, com informação de depuração da linha `0x291`.
12. Inicializa `amostra[0x1c]` com `-1`.
13. Chama `FUN_100daf3f(amostra, amostra[0x12], amostra[0x13], &amostra[0x17], 0)` para inicializar o decodificador.
14. Se o retorno for negativo:
    - zera `amostra[0]`;
    - chama `FUN_100dace9(amostra)` para limpeza.
15. Caso contrário, se `amostra[0x16] < 1`, define `amostra[0x16] = 1`.
16. Retorna o código de status da inicialização do decodificador.

## Globais / estrutura (offsets)

Base da estrutura: `param_2` / `amostra`.

| Offset (índice int) | Offset (bytes) | Campo provável |
|---|---:|---|
| `+0x00` | `0x00` | fonte original; zerado em falha |
| `+0x01` | `0x04` | flag de abertura bem-sucedida |
| `+0x06` | `0x18` | subestrutura/estado Ogg |
| `+0x0d` | `0x34` | valor base para alocação do segundo buffer; inicializado com `1` |
| `+0x12` | `0x48` | ponteiro para buffer A, 32 bytes |
| `+0x13` | `0x4c` | ponteiro para buffer B, 16 bytes |
| `+0x16` | `0x58` | valor mínimo ajustado para `1` se `< 1` |
| `+0x17` | `0x5c` | saída/estado do decodificador, preenchido por `FUN_100daf3f` |
| `+0x1c` | `0x70` | inicializado com `-1` |
| `+0xae` | `0x2b8` | `modo` (`param_5`) |
| `+0xaf` | `0x2bc` | callback de abertura (`param_6`) |
| `+0xb0` | `0x2c0` | `param_7` |
| `+0xb1` | `0x2c4` | `param_8` |

Tamanho total da estrutura: `0x2c8` bytes.

## Chamadas importantes

- `(*param_6)(param_1, 0, 0, 1)` — abertura/acesso à fonte.
- `_memset(param_2, 0, 0x2c8)` — limpeza da estrutura.
- `FUN_100ef958(piVar1)` — inicialização do estado Ogg.
- `FUN_100ef9a1(piVar1, param_4)` — preparação de buffer para carga em memória.
- `FUN_10099c40(uVar2, param_3, param_4)` — cópia dos dados de memória.
- `FUN_100efa1f(piVar1, param_4)` — finalização da carga em memória.
- `FUN_100d25e1(...)` — alocador com informação de depuração.
- `FUN_100ef7d7(param_2 + 0x1c, -1)` — inicialização de campo com `-1`.
- `FUN_100daf3f(...)` — inicialização do decodificador Ogg Vorbis.
- `FUN_100dace9(param_2)` — limpeza em caso de erro.

## Pseudocódigo limpo

```c
int CarregarAmostraOggVorbis(
    int fonte,
    AmostraOgg *amostra,
    void *dados_memoria,
    size_t tamanho_dados,
    int modo,
    OpenFn callback_abertura,
    int param_7,
    int param_8
) {
    int fonte_original = fonte;

    if (fonte == 0) {
        fonte = -1;
    } else {
        fonte = callback_abertura(fonte, 0, 0, 1);
    }

    memset(amostra, 0, 0x2c8);

    amostra->fonte_original = fonte_original;
    amostra->modo = modo;
    amostra->callback_abertura = callback_abertura;
    amostra->param_7 = param_7;
    amostra->param_8 = param_8;

    InicializarEstadoOgg(&amostra->estado_ogg);

    if (dados_memoria != NULL) {
        void *buffer = PrepararBufferMemoria(&amostra->estado_ogg, tamanho_dados);
        CopiarDados(buffer, dados_memoria, tamanho_dados);
        FinalizarCargaMemoria(&amostra->estado_ogg, tamanho_dados);
    }

    if (fonte != -1) {
        amostra->aberta = 1;
    }

    amostra->base_canais_ou_blocos = 1;

    amostra->buffer_a = AlocarDebug(0, 0x20, "ogg_vorbis", 0x290);
    amostra->buffer_b = AlocarDebug(0, amostra->base_canais_ou_blocos << 4, "ogg_vorbis", 0x291);

    InicializarCampoComMenosUm(&amostra->campo_1c);

    int status = InicializarDecodificador(
        amostra,
        amostra->buffer_a,
        amostra->buffer_b,
        &amostra->saida_decodificador,
        0
    );

    if (status < 0) {
        amostra->fonte_original = 0;
        LiberarAmostra(amostra);
    } else if (amostra->valor_min < 1) {
        amostra->valor_min = 1;
    }

    return status;
}
```