# Relatório de tradução — `FUN_1008cc7d`

## Nome provável
`Movie_Seek` / `SeekMovie` (**inferência**): busca/posiciona um objeto de filme em uma posição informada.

## Assinatura provável
```c
uint Movie_Seek(void *movie, uint position);
```
- `movie` (`param_1`): ponteiro para estrutura de filme.
- `position` (`param_2`): posição desejada (**inferência**: índice de frame ou tempo, conforme backend).
- Retorno: `1` em sucesso, `0` em falha.

## Passo a passo
1. Obtém um valor via `FUN_1008f084()` e compara com o campo `+0x1c` do estado global apontado por `PTR_DAT_100e885c`.
2. Se forem iguais, zera `DAT_100feaf4` (código de erro global, **inferência**).
3. Valida o filme:
   - `movie == NULL`;
   - flag de carregado em `movie + 0x1c2` é `'\0'`;
   - `position >= movie->length` (`movie + 0x1b4`).
4. Se inválido, define `DAT_100feaf4 = 0x0E` e retorna `0`.
5. Se válido, escolhe backend pelo ponteiro de função em `movie + 0x34`:
   - Se for `FUN_1008ef6f` (**inferência**: caminho DirectShow/seek por interface):
     - calcula `position * movie->scale` (`movie + 0x9c`) em 64 bits;
     - divide pelo comprimento `movie->length` (`movie + 0x1b4`);
     - chama `FUN_10091a87(movie->obj_0x10->field_0x15d, posição_convertida)`.
   - Caso contrário (**inferência**: caminho de software/AVI):
     - salva estado atual de `movie->context_0x68` via `FUN_1008a3b7`;
     - define esse contexto para `1` via `FUN_1008a2fb`;
     - marca `movie + 0x1c3 = 1` (ocupado/busy, **inferência**);
     - aguarda enquanto `global_state[0x1535] != 0`, chamando `FUN_1009490a()` (processamento/yield, **inferência**);
     - chama `FUN_1008b98c(movie, position, 1)` (seek efetivo);
     - chama `FUN_1008b86d(movie)` (atualização pós-seek, **inferência**);
     - limpa `movie + 0x1c3 = 0`;
     - restaura estado anterior de `movie->context_0x68`;
     - limpa `movie + 0x1c4 = 0`.
6. Retorna `1`.

## Globais e estruturas (offsets observados)
- `PTR_DAT_100e885c`: ponteiro para estado global/gerenciador.
  - `+0x1c`: inteiro comparado com retorno de `FUN_1008f084()`.
  - byte em `+0x1535`: flag de ocupado/espera (**inferência**).
- `DAT_100feaf4`: código de erro global (**inferência**); valores observados: `0`, `0x0E`.
- Estrutura `movie` (`param_1`):
  - `+0x10`: ponteiro para objeto associado (**inferência**: grafo/interface).
    - `+0x15d`: campo usado como handle/interface de seek.
  - `+0x34`: ponteiro de função de backend; comparado com `FUN_1008ef6f`.
  - `+0x68`: contexto/handle usado por `FUN_1008a3b7`/`FUN_1008a2fb`.
  - `+0x9c`: inteiro usado como fator de escala na conversão de posição.
  - `+0x1b4`: `uint` comprimento/limite da posição (`uVar1`).
  - `+0x1c2`: `char` flag de filme carregado/válido.
  - `+0x1c3`: `char` flag de busca em andamento (**inferência**).
  - `+0x1c4`: `char` flag auxiliar, limpo ao final (**inferência**).

## Chamadas importantes
- `FUN_1008f084`: obtém valor de contexto/thread/dispositivo (**inferência**).
- `FUN_1008ef6f`: função de referência para identificar backend DirectShow (**inferência**).
- `__allmul`, `__aulldiv`: multiplicação/divisão 64 bits para conversão de posição.
- `FUN_10091a87`: define posição no backend DirectShow (**inferência**).
- `FUN_1008a3b7`, `FUN_1008a2fb`: leitura/escrita de estado do contexto `+0x68`.
- `FUN_1009490a`: processa eventos/aguarda enquanto flag global está ativo (**inferência**).
- `FUN_1008b98c`: executa seek no caminho de software.
- `FUN_1008b86d`: atualiza estado do filme após seek (**inferência**).

## Pseudocódigo limpo
```c
uint Movie_Seek(void *movie, uint position)
{
    int current = FUN_1008f084();

    if (global_state->field_0x1c == current) {
        global_error = 0;
    }

    if (movie == NULL ||
        movie->loaded_flag_0x1c2 == '\0' ||
        movie->length_0x1b4 <= position) {
        global_error = 0x0E;
        return 0;
    }

    if (movie->backend_seek_fn_0x34 == FUN_1008ef6f) {
        /* Caminho DirectShow (inferência) */
        uint64 ticks = (uint64)position * (uint64)movie->scale_0x9c;
        uint64 converted = ticks / (uint64)movie->length_0x1b4;
        FUN_10091a87(movie->obj_0x10->field_0x15d, (uint)converted);
    } else {
        /* Caminho de software (inferência) */
        unsigned char old_state = FUN_1008a3b7(movie->context_0x68);

        FUN_1008a2fb(movie->context_0x68, 1);
        movie->seeking_flag_0x1c3 = 1;

        while (global_state->busy_flag_0x1535 != '\0') {
            FUN_1009490a();
        }

        FUN_1008b98c(movie, position, 1);
        FUN_1008b86d(movie);

        movie->seeking_flag_0x1c3 = 0;
        FUN_1008a2fb(movie->context_0x68, old_state);
        movie->field_0x1c4 = 0;
    }

    return 1;
}
```