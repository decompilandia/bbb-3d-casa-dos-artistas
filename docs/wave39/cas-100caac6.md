# Relatório de tradução — `FUN_100caac6`

## Nome provável

`FMUSIC_LoadSongEx` / carregamento de módulo de música FMOD (inferência), com base no caminho de fonte `fmusic` e na manipulação de módulos/lista global.

## Parâmetros

| Parâmetro | Tipo | Uso provável |
|---|---|---|
| `param_1` | `int` | Nome de arquivo **ou** ponteiro para dados em memória, conforme flags |
| `param_2` | `uint` | Flags/modo de carregamento |
| `param_3` | `undefined4` | Valor armazenado em `+0xb34` (possivelmente offset/comprimento; ordem inferida) |
| `param_4` | `undefined4` | Valor armazenado em `+0xb30` (possivelmente comprimento/offset; ordem inferida) |
| `param_5` | `int` | Ponteiro para lista/array de samples |
| `param_6` | `int` | Quantidade de samples em `param_5` |

## Passo a passo

1. Verifica se o sistema global está inicializado (`PTR_DAT_1011b8c4[0x20]`).
   - Se não estiver, define `DAT_101337d8 = 2` e retorna `0`.
2. Aloca/inicializa um handle de módulo de música com `FUN_100ca605()`.
   - Se falhar, retorna `0`.
3. Se `param_2` **não** possui o bit `0x1000000`:
   - Chama `FUN_100ca931(handle, param_1, param_2, param_3, param_4, param_5, param_6)`.
   - Se retornar `0`, libera o handle com `FUN_100cac6c`, restaura `DAT_101337d8` e retorna `0`.
   - Caso contrário, marca `handle + 0xb44 = 1` e retorna o handle.
4. Se `param_2` possui o bit `0x1000000`:
   - Chama `FUN_100ceb22()`.
   - Se retornar falso, retorna o handle sem concluir a configuração.
   - Zera `handle + 0x18` e prepara nó de lista em `handle + 0x10`.
   - Se não houver flag `0x8000` (`FMUSIC_LOADMEMORY` inferido), copia `param_1` para buffer `handle + 0xa2c` com limite `0xff`.
   - Se houver flag `0x8000`, armazena `param_1` em `handle + 0xb2c` como ponteiro de dados.
   - Salva flags em `+0xb38`, `param_3` em `+0xb34` e `param_4` em `+0xb30`.
   - Se `param_6 != 0`, aloca array de `param_6` ponteiros em `+0xb3c`; se a alocação falhar, define erro `0xc` e retorna `0`; copia os valores de `param_5` para o array.
   - Define `+0xb44 = 0`, `+0xb45 = 0`, `+0xb40 = param_6`.
   - Insere o handle na lista duplamente encadeada global.
   - Define `+0x18 = handle`, `+0x1c = 1`.
   - Retorna o handle.

## Globais e estruturas

### Global `PTR_DAT_1011b8c4` (inferência: estrutura global do sistema de áudio)

| Offset | Uso |
|---|---|
| `+0x20` | Byte de inicialização do sistema |
| `+0x154c` | Cabeça da lista de módulos de música (inferência) |
| `+0x1550` | Cauda/ponteiro anterior da lista de módulos (inferência) |

### Global `DAT_101337d8`

- Código de erro/status global (inferência).

### Estrutura do módulo de música (`iVar5` / handle)

| Offset | Uso |
|---|---|
| `+0x10` | Nó da lista encadeada |
| `+0x14` | Ponteiro anterior na lista |
| `+0x18` | Ponteiro/owner associado ao módulo |
| `+0x1c` | Estado/flag (`1` após inserção) |
| `+0xa2c` | Buffer de nome de arquivo, limite `0xff` (inferência) |
| `+0xb2c` | Ponteiro para dados em memória quando flag `0x8000` |
| `+0xb30` | `param_4` |
| `+0xb34` | `param_3` |
| `+0xb38` | Flags (`param_2`) |
| `+0xb3c` | Array alocado de ponteiros de samples |
| `+0xb40` | Quantidade de samples (`param_6`) |
| `+0xb44` | Byte de estado/propriedade (`0` ou `1`) |
| `+0xb45` | Byte zerado |

## Chamadas importantes

| Função | Papel inferido |
|---|---|
| `FUN_100ca605` | Aloca/inicializa handle de módulo de música |
| `FUN_100ca931` | Carrega módulo a partir de arquivo ou memória |
| `FUN_100cac6c` | Libera handle em caso de falha |
| `FUN_100ceb22` | Verifica/inicializa subsistema necessário |
| `FUN_100d1c5b` | Copia string com limite |
| `FUN_100d25e1` | Alocador de memória com rastreamento de arquivo/linha |

## Pseudocódigo limpo

```c
int carregar_modulo_musica(int param_1, uint param_2, int param_3, int param_4,
                          int param_5, int param_6)
{
    if (!sistema_audio_inicializado()) {
        erro_global = 2;
        return 0;
    }

    ModuloMusica *mod = alocar_modulo_musica();
    if (!mod)
        return 0;

    if ((param_2 & 0x1000000) == 0) {
        int ok = carregar_modulo_interno(mod, param_1, param_2, param_3,
                                         param_4, param_5, param_6);
        int erro_anterior = erro_global;
        if (!ok) {
            liberar_modulo(mod);
            erro_global = erro_anterior;
            return 0;
        }
        mod->flag_b44 = 1;
        return (int)mod;
    }

    if (!verificar_subsystem()) {
        return (int)mod;
    }

    mod->ptr_18 = 0;
    ListaNode *node = &mod->node_10;
    mod->ptr_14 = node;
    *node = node;

    if ((param_2 & 0x8000) == 0) {
        copiar_string(mod->nome_arquivo, param_1, 0xff);
    } else {
        mod->dados_memoria = param_1;
    }

    mod->flags = param_2;
    mod->valor_b34 = param_3;
    mod->valor_b30 = param_4;

    if (param_6 != 0) {
        mod->array_samples = alocar_memoria(0, param_6 * sizeof(void *),
                                            "fmusic", 0x253);
        if (!mod->array_samples) {
            erro_global = 0xc;
            return 0;
        }

        for (int i = 0; i < param_6; i++) {
            mod->array_samples[i] = ((void **)param_5)[i];
        }
    }

    mod->flag_b44 = 0;
    mod->flag_b45 = 0;
    mod->qtd_samples = param_6;

    inserir_na_lista_global(mod);
    mod->ptr_18 = (int)mod;
    mod->estado_1c = 1;

    return (int)mod;
}
```