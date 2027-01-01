# Relatório de tradução — `FUN_1000edc0`

## Nome provável (inferência)
`InicializarNoObjeto` / `CriarNoVinculadoAGlobal` — função que prepara uma estrutura apontada por `param_1`, garantindo a existência de um singleton global e alocando um nó de 0x50 bytes associado a ela.

## Parâmetros
- `param_1` (`int` usado como ponteiro): ponteiro para a estrutura/objeto a ser inicializado.
  - Escrita em `param_1 + 0x04`.
  - Escrita em `param_1 + 0x0C`.

## Passo a passo
1. Aloca 0x50 bytes em `local_8`.
2. Define `local_8[1] = 0` (offset `+0x04`).
3. Define `local_8[0x13] = 1` (offset `+0x4C`).
4. Chama `FUN_100694b4()` (provável bloqueio/inicialização de contexto; inferência).
5. Se `DAT_100fa990 == NULL`:
   - torna `local_8` o singleton global;
   - define `*local_8 = 0` (offset `+0x00`);
   - zera `local_8` localmente;
   - define `DAT_100fa990[2] = 0` (offset `+0x08`).
6. Incrementa o contador global `_DAT_100fa994`.
7. Chama `FUN_10069550()`.
8. Se `local_8 != NULL`, chama `FUN_10069565(local_8)` (provável liberação do temporário; inferência).
9. Lê o singleton global em `puVar1 = DAT_100fa990`.
10. Aloca outro bloco de 0x50 bytes em `pvVar2`.
11. Define `pvVar2 + 0x04 = puVar1` (ponteiro para o singleton global).
12. Define `pvVar2 + 0x4C = 0`.
13. Define `param_1 + 0x04 = pvVar2`.
14. Define `param_1 + 0x0C = 0`.
15. Define `*pvVar2 = pvVar2` (offset `+0x00`, auto-referência).
16. Define `pvVar2 + 0x08 = pvVar2` (auto-referência).
17. Retorna.

## Globais e estruturas (offsets)
- `DAT_100fa990` (`0x100fa990`): ponteiro global para singleton/lista/cabeça, tipo `undefined4 *`.
- `_DAT_100fa994` (`0x100fa994`): contador inteiro adjacente ao singleton.
- Bloco alocado de tamanho `0x50`:
  - `+0x00`: ponteiro/auto-referência.
  - `+0x04`: ponteiro para `DAT_100fa990` ou valor inicial `0`.
  - `+0x08`: ponteiro/auto-referência ou valor inicial `0`.
  - `+0x4C`: flag/contador/estado (`1` no temporário, `0` no nó final).
- Estrutura apontada por `param_1`:
  - `+0x04`: ponteiro para o nó alocado.
  - `+0x0C`: valor inicializado com `0`.

## Chamadas importantes
- `operator_new(0x50)`: duas alocações de 80 bytes.
- `FUN_100694b4()`: provável preparação/bloqueio de contexto (inferência).
- `FUN_10069550()`: provável finalização/commit de operação (inferência).
- `FUN_10069565(local_8)`: provável liberação do temporário não utilizado (inferência).

## Pseudocódigo limpo
```c
void InicializarNoObjeto(int *objeto)
{
    undefined4 *temp = (undefined4 *)operator_new(0x50);

    temp[1] = 0;          // offset +0x04
    temp[0x13] = 1;       // offset +0x4C

    FUN_100694b4();

    if (DAT_100fa990 == NULL) {
        DAT_100fa990 = temp;
        *temp = 0;        // offset +0x00
        temp = NULL;
        DAT_100fa990[2] = 0; // offset +0x08
    }

    _DAT_100fa994++;

    FUN_10069550();

    if (temp != NULL) {
        FUN_10069565(temp);
    }

    undefined4 *global = DAT_100fa990;
    void *no = operator_new(0x50);

    *(undefined4 **)((char *)no + 0x04) = global;
    *(int *)((char *)no + 0x4C) = 0;

    objeto[1] = (int)no;   // param_1 + 0x04
    objeto[3] = 0;         // param_1 + 0x0C

    *(void **)no = no;     // offset +0x00
    *(int *)((char *)no + 0x08) = (int)no; // offset +0x08
}
```