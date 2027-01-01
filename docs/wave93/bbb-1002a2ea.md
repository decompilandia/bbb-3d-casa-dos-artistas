# Relatório de tradução — `FUN_1002a2ea`

## Nome provável
`FUN_1002a2ea` — **inicializador/alocador de handle de objeto/instância** (inferência).  
Não há nome original disponível no trecho; o nome sugerido descreve o comportamento observado: cria/associa um descritor global de tipo e um handle circular de 32 bytes ao objeto recebido.

## Parâmetros
- `param_1` (`int`, usado como ponteiro): ponteiro para estrutura de objeto/instância que receberá o handle alocado (inferência).

## Passo a passo
1. Aloca um bloco de `0x20` bytes (`local_8`), usado como descritor de tipo/classe (inferência).
2. Inicializa `local_8[1] = 0` (offset `0x04`) e `local_8[7] = 1` (offset `0x1c`).
3. Chama `FUN_100694b4()` — provável entrada em seção crítica/lock (inferência).
4. Se `DAT_100faf24 == NULL`, consome `local_8` como descritor global:
   - `DAT_100faf24 = local_8`;
   - `*local_8 = 0` (offset `0x00`);
   - `local_8 = NULL`;
   - `DAT_100faf24[2] = 0` (offset `0x08`).
5. Incrementa o contador global `_DAT_100faf28`.
6. Chama `FUN_10069550()` — provável saída da seção crítica/unlock (inferência).
7. Se `local_8 != NULL`, libera o bloco não consumido via `FUN_10069565(local_8)` (inferência: destrutor/free).
8. Lê o descritor global em `puVar1 = DAT_100faf24`.
9. Aloca outro bloco de `0x20` bytes (`pvVar2`), usado como handle/instância (inferência).
10. Inicializa o handle:
    - `pvVar2[1] = puVar1` (offset `0x04` aponta para o descritor global);
    - `pvVar2[7] = 0` (offset `0x1c`).
11. Associa ao objeto recebido:
    - `param_1 + 0x04 = pvVar2`;
    - `param_1 + 0x0c = 0`.
12. Torna o handle auto-referenciado nas posições de lista:
    - `*pvVar2 = pvVar2` (offset `0x00`);
    - `pvVar2[2] = pvVar2` (offset `0x08`), via `*(param_1+4)+8`.

## Globais e estruturas

### Globais
- `DAT_100faf24`: ponteiro global para descritor de tipo/classe de 32 bytes; inicializado apenas uma vez (inferência).
- `_DAT_100faf28`: contador global incrementado a cada chamada (inferência).

### Chamadas importantes
- `operator_new(0x20)`: aloca blocos de 32 bytes.
- `FUN_100694b4()`: provável lock/entrada em seção crítica (inferência).
- `FUN_10069550()`: provável unlock/saída de seção crítica (inferência).
- `FUN_10069565(ptr)`: provável liberação/destruição do bloco não utilizado (inferência).

### Estrutura de 32 bytes observada
Campos tocados:
- offset `0x00`: ponteiro; no handle recebe auto-referência; no descritor global recebe `0` (inferência: cabeça/prev).
- offset `0x04`: ponteiro; no descritor inicial recebe `0`; no handle recebe `DAT_100faf24` (inferência: tipo/next).
- offset `0x08`: ponteiro; no descritor global recebe `0`; no handle recebe auto-referência (inferência: next/self).
- offset `0x1c`: inteiro; descritor recebe `1`; handle recebe `0` (inferência: flags/refcount).

### Estrutura apontada por `param_1`
Campos tocados:
- offset `0x04`: ponteiro para o handle alocado.
- offset `0x0c`: inteiro zerado (inferência: estado/contador).

## Pseudocódigo limpo

```c
void FUN_1002a2ea(Object *param_1)  // nome original desconhecido
{
    TypeDesc *desc = (TypeDesc *)operator_new(0x20);

    desc->field_04 = 0;
    desc->field_1c = 1;

    Lock();  // FUN_100694b4 (inferência)

    if (g_TypeDesc == NULL) {
        g_TypeDesc = desc;
        desc->field_00 = 0;
        desc = NULL;
        g_TypeDesc->field_08 = 0;
    }

    g_Counter++;  // _DAT_100faf28

    Unlock();  // FUN_10069550 (inferência)

    if (desc != NULL) {
        FreeOrDestroy(desc);  // FUN_10069565 (inferência)
    }

    TypeDesc *type = g_TypeDesc;

    Handle *handle = (Handle *)operator_new(0x20);
    handle->field_04 = type;   // offset 0x04
    handle->field_1c = 0;      // offset 0x1c

    param_1->handle = handle;  // offset 0x04
    param_1->field_0c = 0;     // offset 0x0c

    handle->field_00 = handle; // offset 0x00
    handle->field_08 = handle; // offset 0x08
}
```