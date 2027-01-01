# Relatório de tradução — `FUN_1004aaf0`

## Nome provável (inferência)
`InicializarEstruturaLista` / inicializador de uma estrutura de lista/coleção vinculada a um singleton global.

## Assinatura
```c
void __fastcall FUN_1004aaf0(int param_1);
```
- `param_1`: ponteiro para estrutura/objeto de destino que receberá a nova lista/coleção.

## Passo a passo
1. Aloca um objeto candidato de 20 bytes (`0x14`) com `operator_new`.
2. Inicializa `candidato[1] = 0` e `candidato[4] = 1`.
3. Entra em seção crítica via `FUN_1008cbab()` (inferência: lock).
4. Se o singleton global `DAT_1012bb9c` for nulo:
   - torna o candidato o singleton global;
   - define `singleton[0] = 0`;
   - zera `candidato` local para evitar liberação posterior;
   - define `singleton[2] = 0`;
   - incrementa o contador global `_DAT_1012bb98`.
5. Sai da seção crítica via `FUN_1008cc47()` (inferência: unlock).
6. Se o candidato local ainda não for nulo (ou seja, o singleton já existia), libera-o via `FUN_1008cc5c()` (inferência: delete/free).
7. Recupera o singleton global em `puVar1`.
8. Aloca um novo nó/cabeçalho de lista de 20 bytes.
9. Define:
   - `no[1] = singleton global`;
   - `no[4] = 0`;
   - `param_1 + 0x0C = 0`;
   - `param_1 + 0x04 = no`;
   - `no[0] = no`;
   - `no[2] = no`.
10. Retorna.

## Globais e estruturas (offsets)
- `DAT_1012bb9c`: `undefined4 *` — singleton global, provável gerenciador/cabeçalho compartilhado.
- `_DAT_1012bb98`: contador global incrementado quando o singleton é criado.
- Objeto candidato de 20 bytes:
  - `+0x00`: link/campo 0
  - `+0x04`: campo 1
  - `+0x08`: campo 2
  - `+0x0C`: campo 3
  - `+0x10`: campo 4, inicializado com `1`
- Nó/cabeçalho de lista de 20 bytes:
  - `+0x00`: ponteiro anterior/self, inicializado com o próprio nó
  - `+0x04`: ponteiro para o singleton global
  - `+0x08`: ponteiro próximo/self, inicializado com o próprio nó
  - `+0x0C`: não inicializado explicitamente neste trecho
  - `+0x10`: inicializado com `0`
- Estrutura apontada por `param_1`:
  - `+0x04`: ponteiro para o nó/cabeçalho de lista
  - `+0x0C`: inteiro inicializado com `0`

## Chamadas importantes
- `operator_new(0x14)`: alocação de 20 bytes.
- `FUN_1008cbab()`: provável entrada em seção crítica (inferência).
- `FUN_1008cc47()`: provável saída de seção crítica (inferência).
- `FUN_1008cc5c(puVar1)`: provável liberação/destruição do candidato não utilizado (inferência).

## Pseudocódigo limpo
```c
void __fastcall InicializarEstruturaLista(int obj)
{
    Objeto20 *candidato = (Objeto20 *)operator_new(20);

    candidato->campo1 = 0;
    candidato->campo4 = 1;

    EnterCriticalSection(); // inferência

    if (g_singleton == NULL) {
        g_singleton = candidato;
        g_singleton->campo0 = 0;
        candidato = NULL;          // evita liberação posterior
        g_singleton->campo2 = 0;
        g_contadorGlobal++;
    }

    LeaveCriticalSection(); // inferência

    if (candidato != NULL) {
        DeleteObject(candidato); // inferência
    }

    Objeto20 *singleton = g_singleton;

    NoLista *no = (NoLista *)operator_new(20);
    no->dono = singleton;
    no->campo4 = 0;

    obj->contador = 0;
    obj->lista = no;

    no->anterior = no;
    no->proximo = no;
}
```