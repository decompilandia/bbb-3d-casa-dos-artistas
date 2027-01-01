# Relatório de tradução — `FUN_1001bad0`

## Nome provável
Construtor/inicializador de um objeto de 0x? bytes com contêiner/lista embutida e vínculo a um nó global (inferência).

## Assinatura observada
```c
undefined1 * __thiscall FUN_1001bad0(undefined1 *param_1,
                                     undefined1 *param_2,
                                     undefined1 *param_3)
```

- `param_1`: ponteiro `this` para o objeto sendo inicializado (inferência).
- `param_2`: valor byte copiado para `this[1]` (inferência: flag/parâmetro).
- `param_3`: valor byte copiado para `this[0]` (inferência: flag/parâmetro).

## Passo a passo
1. Copia `*param_3` para o byte no offset `0` de `param_1`.
2. Copia `*param_2` para o byte no offset `1` de `param_1`.
3. Zera o byte no offset `8` de `param_1`.
4. Aloca um bloco de `0x50` bytes (`puVar1`).
5. Inicializa `puVar1[1] = 0` (offset `0x04`) e `puVar1[0x13] = 1` (offset `0x4C`).
6. Chama `FUN_1008cbab()` (inferência: entrada em seção crítica/lock).
7. Se `DAT_1012b644 == NULL`:
   - define `DAT_1012b644 = puVar1`;
   - define `*puVar1 = 0` (offset `0x00`);
   - define `puVar1 = NULL`;
   - define `DAT_1012b644[2] = 0` (offset `0x08`).
8. Incrementa `_DAT_1012b640` (inferência: contador global).
9. Chama `FUN_1008cc47()` (inferência: saída de seção crítica/unlock).
10. Se `puVar1 != NULL`, chama `FUN_1008cc5c(puVar1)` (inferência: liberação/destruição do bloco temporário).
11. Define `puVar1 = DAT_1012b644`.
12. Aloca outro bloco de `0x50` bytes (`pvVar2`).
13. Inicializa:
    - `pvVar2 + 0x04 = puVar1` (ponteiro para o nó global);
    - `pvVar2 + 0x4C = 0`;
    - `param_1 + 0x04 = pvVar2`;
    - `param_1 + 0x0C = 0`;
    - `*pvVar2 = pvVar2` (offset `0x00`);
    - `pvVar2 + 0x08 = pvVar2` (offset `0x08`).
14. Retorna `param_1`.

## Globais e estruturas

### Globais
- `DAT_1012b644`: ponteiro para nó global de `0x50` bytes (inferência: cabeça de lista/singleton).
- `_DAT_1012b640`: contador inteiro incrementado a cada chamada (inferência).
- `FUN_1008cbab`: possível lock (inferência).
- `FUN_1008cc47`: possível unlock (inferência).
- `FUN_1008cc5c`: possível liberação/destrutor auxiliar (inferência).

### Estrutura do nó global (`0x50` bytes), inferência
| Offset | Tipo provável | Uso observado |
|---|---:|---|
| `0x00` | ponteiro | `*puVar1 = 0` quando vira cabeça global |
| `0x04` | ponteiro/int | `puVar1[1] = 0` |
| `0x08` | ponteiro/int | `DAT_1012b644[2] = 0` |
| `0x4C` | int | `puVar1[0x13] = 1` |

### Estrutura do contêiner anexado a `param_1` (`0x50` bytes), inferência
| Offset | Tipo provável | Uso observado |
|---|---:|---|
| `0x00` | ponteiro | inicializado com `pvVar2` (auto-referência) |
| `0x04` | ponteiro | recebe `DAT_1012b644` |
| `0x08` | ponteiro | inicializado com `pvVar2` (auto-referência) |
| `0x4C` | int | inicializado com `0` |

### Estrutura de `param_1`, inferência
| Offset | Tipo provável | Uso observado |
|---|---:|---|
| `0x00` | byte | recebe `*param_3` |
| `0x01` | byte | recebe `*param_2` |
| `0x04` | ponteiro | recebe `pvVar2` |
| `0x08` | byte | zerado |
| `0x0C` | int/ponteiro | zerado |

## Chamadas importantes
- `operator_new(0x50)`: duas alocações de blocos de 80 bytes.
- `FUN_1008cbab()`: possível lock (inferência).
- `FUN_1008cc47()`: possível unlock (inferência).
- `FUN_1008cc5c(puVar1)`: possível liberação do bloco temporário quando a lista global já existia (inferência).

## Pseudocódigo limpo
```c
void* FUN_1001bad0(void* self, unsigned char* param_2, unsigned char* param_3)
{
    self[0] = *param_3;
    self[1] = *param_2;
    self[8] = 0;

    void* node = operator_new(0x50);
    node[1] = 0;          // offset 0x04
    node[0x13] = 1;       // offset 0x4C

    lock();               // FUN_1008cbab (inferência)

    if (g_globalNode == NULL) {
        g_globalNode = node;
        g_globalNode[0] = NULL;   // offset 0x00
        node = NULL;
        g_globalNode[2] = NULL;   // offset 0x08
    }

    g_counter++;              // _DAT_1012b640

    unlock();                 // FUN_1008cc47 (inferência)

    if (node != NULL) {
        freeOrDestroy(node);   // FUN_1008cc5c (inferência)
    }

    node = g_globalNode;

    void* container = operator_new(0x50);
    container->globalNode = node;   // offset 0x04
    container->field_4C = 0;       // offset 0x4C
    self->container = container;   // offset 0x04
    self->field_0C = 0;            // offset 0x0C
    container->field_00 = container; // offset 0x00
    container->field_08 = container; // offset 0x08

    return self;
}
```