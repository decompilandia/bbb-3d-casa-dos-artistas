# Relatório de tradução — `FUN_100be70e`

## Nome provável (inferência)

`Mesh_ProcessFrame` / `AnimMesh_UpdateIncremental` — função de processamento incremental de uma malha/frames, com retorno de status (`0`, `3`, `4`). O nome exato não pode ser recuperado do binário; a função parece avançar lotes de vértices/frames e delegar trabalho ao driver gráfico.

## Assinatura provável

```c
uint Mesh_ProcessFrame(void *obj);   // param_1 = objeto/instância
```

Retorno: `uint` com status:
- `0` = lote processado, estado salvo, pode retomar depois;
- `3` = frame avançado e reinicializado;
- `4` = todos os frames processados.

## Passo a passo

1. `iVar2 = param_1`; `iVar1 = obj->meshData` (`+0x188`).
2. Se `obj->surfaceCount` (`+0x124`) for maior que zero, para cada superfície:
   - obtém `surface->+0x0c`;
   - chama o método da vtable do objeto em `+0x20`, passando:
     - `obj`;
     - handle/buffer em `meshData->+0x48[surface->+0x04]`;
     - offset `obj->currentFrame (+0x80) * surface->+0x0c`;
     - tamanho `surface->+0x0c`;
     - flag `1`;
   - salva o ponteiro retornado em `local_3c[i]`.
3. Recupera o cursor `local_8` de `meshData->+0x18`.
4. Enquanto `local_8 < meshData->+0x1c`:
   - recupera `uVar8 = meshData->+0x14`;
   - se `uVar8 < obj->+0x138`:
     - para cada superfície, monta ponteiros de vértices em `meshData->+0x20`:
       - `local_14 = lockedPtr + local_8 * 4`;
       - `local_28 = surface->+0x34 * uVar8 * 0x80`;
       - para cada bloco `0..surface->+0x38-1`:
         - para cada item `0..surface->+0x34-1`:
           - armazena `*local_14 + local_28 + item*0x80` em `meshData->+0x20`;
     - chama `driver->method(+0x04)` com `(obj, meshData + 0x20)`;
     - se retornar `0`:
       - salva `meshData->+0x18 = local_8`;
       - salva `meshData->+0x14 = uVar8`;
       - retorna `0`;
     - incrementa `uVar8` e repete;
   - se `uVar8` esgotar:
     - `meshData->+0x14 = 0`;
     - `local_8++`;
5. Se `local_8` esgotar:
   - incrementa `obj->+0x80`;
   - se `obj->+0x80 < obj->+0x11c`:
     - chama `FUN_100be4b3(obj)` (inferência: prepara/reinicializa próximo frame);
     - retorna `3`;
   - senão:
     - chama método em `obj->+0x190` em `+0x0c`;
     - retorna `4`.

## Estruturas e offsets

### Objeto principal (`iVar2`)

| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x04` | vtable | método `+0x20` usado para lock/obtenção de buffer |
| `+0x80` | `int` | frame/índice atual |
| `+0x11c` | `uint` | limite de frames |
| `+0x124` | `int` | quantidade de superfícies/buffers |
| `+0x128` | `int*` | array de ponteiros para superfícies |
| `+0x138` | `uint` | limite do cursor `uVar8` |
| `+0x188` | `int*` | ponteiro para `meshData` |
| `+0x190` (`400`) | `int*` | objeto com método `+0x0c` de finalização |
| `+0x198` | `int*` | driver/graphics com método `+0x04` |

### Estrutura `meshData` (`iVar1`)

| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x14` | `uint` | cursor `uVar8` persistido |
| `+0x18` | `int` | cursor `local_8` persistido |
| `+0x1c` | `int` | limite do cursor `local_8` |
| `+0x20` | `int[]` | array de ponteiros/endereços de vértices |
| `+0x48` | `int[]` | array indexado por `surface->+0x04` |

### Superfície (elemento de `+0x128`)

| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x04` | `int` | índice em `meshData->+0x48` |
| `+0x0c` | `int` | quantidade/tamanho usado no lock |
| `+0x34` | `int` | quantidade de itens por bloco |
| `+0x38` | `int` | quantidade de blocos |

Observação: `local_3c` tem tamanho fixo de 4 inteiros no decompilado; portanto o código assume até 4 superfícies/buffers nesse caminho (inferência).

## Chamadas importantes

- `obj->vtable[+0x20]` — lock/obtenção de buffer por superfície.
- `driver->vtable[+0x04]` — processamento do lote de ponteiros de vértices.
- `FUN_100be4b3(obj)` — preparação/reinicialização ao avançar frame (inferência).
- `obj->+0x190->vtable[+0x0c]` — finalização quando não há mais frames.

## Pseudocódigo limpo

```c
uint Mesh_ProcessFrame(void *obj)
{
    MeshData *md = obj->meshData;          // +0x188
    int locked[4];

    if (obj->surfaceCount > 0) {           // +0x124
        for (i = 0; i < obj->surfaceCount; i++) {
            Surface *s = obj->surfaces[i]; // +0x128
            int n = s->field_0c;           // +0x0c
            locked[i] = obj->vtable->lockBuffer(
                obj,
                md->buffers[s->field_04],  // +0x48
                obj->currentFrame * n,     // +0x80
                n,
                1
            );
        }
    }

    int chunk = md->cursorChunk;           // +0x18

    while (chunk < md->chunkLimit) {       // +0x1c
        uint batch = md->cursorBatch;       // +0x14

        if (batch < obj->batchLimit) {      // +0x138
            int globalIndex = 0;

            for (i = 0; i < obj->surfaceCount; i++) {
                Surface *s = obj->surfaces[i];
                int items = s->field_34;    // +0x34
                int blocks = s->field_38;   // +0x38

                if (blocks > 0) {
                    int baseOffset = items * batch * 0x80;
                    int *p = (int *)(locked[i] + chunk * 4);

                    for (b = 0; b < blocks; b++) {
                        int addr = *p + baseOffset;
                        for (v = 0; v < items; v++) {
                            md->vertexPtrs[globalIndex++] = addr; // +0x20
                            addr += 0x80;
                        }
                        p++;
                    }
                }
            }

            char ok = obj->driver->process(obj, md->vertexPtrs); // +0x198, vtable +0x04

            if (ok == 0) {
                md->cursorChunk = chunk;    // +0x18
                md->cursorBatch = batch;     // +0x14
                return 0;
            }

            batch++;
        }

        md->cursorBatch = 0;               // +0x14
        chunk++;
    }

    obj->currentFrame++;                   // +0x80

    if (obj->currentFrame < obj->frameLimit) { // +0x11c
        PrepareNextFrame(obj);             // FUN_100be4b3, inferência
        return 3;
    }

    obj->finalizer->finish(obj);           // +0x190, vtable +0x0c
    return 4;
}
```