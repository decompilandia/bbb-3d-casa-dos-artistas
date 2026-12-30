# Relatório de análise: `FUN_100cd1ec`

## Nome provável (inferência)
`RenderWorld` / `bbRenderWorld` — função de renderização do mundo 3D: inicia cena, configura transformação/câmera, percorre entidades e finaliza cena.

## Assinatura
```c
void RenderWorld(void);  // sem parâmetros visíveis; usa estado global
```

> Inferência: o tween/câmera podem vir de globais, não de argumento.

## Fluxo passo a passo

1. Se o dispositivo 3D global `DAT_10138b84` for nulo, retorna imediatamente.
2. Chama `FUN_100cea24(DAT_1015b1c0)` — provável `BeginScene`/início de renderização.
3. Lê flags globais em `PTR_DAT_1011b8c4 + 8`; usa o bit 11 como parâmetro booleano.
4. Se `DAT_1011b9d4 == 1`:
   - Monta um bloco de 16 dwords com `local_48 = 0x40` e valores de câmera/projeção vindos de globais.
   - Chama `device->vtable[0x28](device, &bloco, flagBit11)`.
5. Senão:
   - Monta bloco padrão/identidade, com `local_48 = 0x40`, vários zeros e `0x3f800000` (1.0f).
   - Chama o mesmo método `device->vtable[0x28]`.
   - Percorre entidades de `first` a `last`:
     - Se a entidade existir e tiver objeto renderizável em `entity + 0xcc`, chama `FUN_100c5b95(entidade, flagBit11)` para obter um float.
     - Chama o método virtual `+0x4c` desse objeto com `(objeto, 0, 0, float)`.
6. Percorre novamente todas as entidades e chama `FUN_100d6c3c(entidade, 0)`.
7. Se `globals[9] & 8` (mesmo bit 11 das flags), chama `device->vtable[0x44](device)`.
8. Chama `FUN_100cea36(DAT_1015b1c0)` — provável `EndScene`/fim de renderização.

## Globais e estruturas

### Dispositivo/cena
| Símbodo | Uso provável |
|---|---|
| `DAT_10138b84` | Dispositivo 3D global; possui vtable com métodos em `+0x28` e `+0x44` |
| `DAT_1015b1c0` | Cena/canvas/contexto 3D; usado por begin/end de renderização |
| `FUN_100cea24` | Início de cena/render 3D (inferência) |
| `FUN_100cea36` | Fim de cena/render 3D (inferência) |

### Estrutura global apontada por `PTR_DAT_1011b8c4`
| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x008` | `uint` | Flags globais; bit 11 é usado como parâmetro |
| `+0xaa8` | `void*` / base de array | Base do array de entidades |
| `+0xab0` | `int` | Índice inicial da faixa de entidades |
| `+0xab4` | `int` | Índice final da faixa de entidades |

### Entidade
| Offset | Uso |
|---:|---|
| stride `0x1dc` bytes | Tamanho de cada entrada de entidade |
| `entity + 0xcc` | Ponteiro para objeto renderizável (ex.: mesh/modelo); deve ter vtable |

### Objeto renderizável
| Offset vtable | Uso |
|---:|---|
| `+0x4c` | Método de renderização/desenho, chamado como `(obj, 0, 0, tweenFloat)` |

### Globais de câmera/transformação (valores exatos não confirmados)
| Símbodo | Uso inferido |
|---|---|
| `DAT_1011b9d4` | Flag de câmera ativa (`== 1` usa bloco de câmera) |
| `DAT_1011b9c8`, `DAT_1011b9cc`, `DAT_1011b9d0` | Componentes de posição/transformação da câmera |
| `DAT_1011b938`, `DAT_1011b93c`, `DAT_1011b940` | Componentes de orientação/transformação |
| `DAT_1011b968`, `DAT_1011b96c`, `DAT_1011b970` | Componentes adicionais de transformação |
| `DAT_10137a90`, `DAT_10137a94`, `DAT_10137a98` | Componentes de matriz/projeção (inferência) |
| `DAT_10137ac0`, `DAT_10137ac4`, `DAT_10137ac8` | Componentes de matriz/projeção (inferência) |

### Bloco passado para `device->vtable[0x28]`
- 16 dwords consecutivos.
- Primeiro valor fixo: `0x40` (64), provável tipo/modo/estado.
- Demais valores: floats ou componentes de transformação, dependendo do ramo.

## Chamadas importantes

| Chamada | Papel inferido |
|---|---|
| `FUN_100cea24(DAT_1015b1c0)` | Iniciar renderização/cena |
| `FUN_100cea36(DAT_1015b1c0)` | Finalizar renderização/cena |
| `device->vtable[0x28](device, &bloco, bit11)` | Aplicar transformação/estado de renderização |
| `FUN_100c5b95(entidade, bit11)` | Calcular tween/visibilidade/distância (retorna float) |
| `objeto->vtable[0x4c](objeto, 0, 0, tween)` | Renderizar objeto individual |
| `FUN_100d6c3c(entidade, 0)` | Atualizar/renderizar entidade de forma genérica |
| `device->vtable[0x44](device)` | Ação condicional final: flush/present/limpeza (inferência) |

## Pseudocódigo limpo

```c
// Inferência: RenderWorld()
void FUN_100cd1ec(void)
{
    if (g_d3dDevice == NULL)
        return;

    BeginScene(g_scene);

    uint flags = g_globals->flags;
    int renderFlag = (flags >> 11) & 1;

    if (g_cameraActive == 1) {
        TransformBlock block;
        block.mode = 0x40;
        block.values[0..14] = /* globais de câmera/projeção */;
        g_d3dDevice->ApplyTransformBlock(&block, renderFlag);
    } else {
        TransformBlock block;
        block.mode = 0x40;
        /* bloco padrão/identidade */
        block.values[0..14] = 0, 1.0f, ...;
        g_d3dDevice->ApplyTransformBlock(&block, renderFlag);

        for (int i = g_globals->firstEntity;
             i <= g_globals->lastEntity;
             ++i) {
            Entity* e = g_globals->entityArray + i * 0x1dc;

            if (e != NULL && e->renderableObject != NULL) {
                float tween = ComputeTweenOrDistance(e, renderFlag);
                e->renderableObject->Draw(e->renderableObject, 0, 0, tween);
            }
        }
    }

    for (int i = g_globals->firstEntity;
         i <= g_globals->lastEntity;
         ++i) {
        Entity* e = g_globals->entityArray + i * 0x1dc;
        UpdateOrRenderEntity(e, 0);
    }

    if (g_globals->flags & 0x800) { // bit 11
        g_d3dDevice->ConditionalFinalize();
    }

    EndScene(g_scene);
}
```

## Observações de incerteza
- Os nomes das globais, estruturas e métodos são inferidos a partir de offsets e padrões de uso.
- `FUN_100c5b95` pode calcular tween, distância ou visibilidade; o valor é usado como parâmetro float de renderização.
- `FUN_100d6c3c` pode ser atualização, renderização auxiliar ou processamento de bounds.
- Os métodos `+0x28` e `+0x44` do dispositivo não foram identificados nominalmente; seus papéis são inferidos pelo contexto.