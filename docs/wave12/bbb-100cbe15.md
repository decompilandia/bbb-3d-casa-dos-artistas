# Relatório de tradução: `FUN_100cbe15`

## Nome provável
`bbImagesCollide` / rotina interna de colisão pixel-perfect entre duas imagens (inferência forte pelo uso de dois frames de imagem e comparação final de buffers).

## Assinatura inferida
```c
int bbImagesCollide(int dx, int dy,
                    void *img1, int frame1,
                    void *img2, int frame2,
                    void *ctx_or_handle);
```
Inferência: `param_1` e `param_2` são offsets/posições relativas; `param_3`/`param_5` são imagens; `param_4`/`param_6` são índices de frame; `param_7` é handle/contexto opcional.

## Parâmetros
| Parâmetro | Uso observado |
|---|---|
| `param_1` | Passado à comparação final como primeiro valor (provável `dx`) |
| `param_2` | Passado à comparação final como segundo valor (provável `dy`) |
| `param_3` | Primeira imagem; usado em `FUN_100cc3a6(param_3, param_4)` |
| `param_4` | Frame da primeira imagem; se `> 0`, convertido para ponteiro/handle de frame |
| `param_5` | Segunda imagem; usado em `FUN_100cc3a6(param_5, param_6)` |
| `param_6` | Frame da segunda imagem; se `> 0`, convertido para ponteiro/handle de frame |
| `param_7` | Handle/contexto opcional; se `0`, usa `DAT_100fe7f8` |

## Globais / estruturas / offsets relevantes
| Símbolo / offset | Papel inferido |
|---|---|
| `DAT_1011e8e0` @ `0x1011e8e0` | Modo de backend: `0` não inicializado, `1` modo 1, `2` modo 2 |
| `DAT_100d1178` @ `0x100d1178` | Ponteiro de função do backend 1; usado na inicialização e na comparação direta |
| `DAT_100d1174` @ `0x100d1174` | Ponteiro de função do backend 2; usado na inicialização e na comparação final |
| `DAT_100d1140` @ `0x100d1140` | Operação de superfície/buffer: lock, cópia ou preenchimento de descritores |
| `DAT_100fe7f8` @ `0x100fe7f8` | Handle/contexto padrão quando `param_7 == 0` |
| `FUN_100cc3a6` | Resolve imagem + frame para um handle/ponteiro de frame (inferência) |
| `FUN_10084310` | Limpeza/destrutor de escopo usado nos blocos `try` (inferência) |
| `aiStack_58[0..3]` | Descritor/buffer temporário da primeira imagem (`0x220` aparece como tamanho/flag) |
| `aiStack_98[0..2]` | Descritor/buffer temporário da segunda imagem |
| `0x220` | Constante usada nos descritores de superfície/buffer (inferência: tamanho, formato ou flags) |

## Fluxo passo a passo
1. Instala SEH/tratamento de exceções local.
2. Se `DAT_1011e8e0 == 0`, inicializa o backend:
   - Tenta `DAT_100d1178()`; se sucesso, modo = `1`.
   - Se falhar, tenta `DAT_100d1174()`; se sucesso, modo = `2`.
   - Se ambos falharem, retorna `0`.
3. Se `param_4 > 0`, converte o frame da primeira imagem:
   - `param_4 = FUN_100cc3a6(param_3, param_4)`.
4. Se `param_6 > 0`, converte o frame da segunda imagem:
   - `param_6 = FUN_100cc3a6(param_5, param_6)`.
5. Se ambos os frames/handles forem válidos (`param_4 != 0 && param_6 != 0`):
   - **Modo 1**: chama diretamente `DAT_100d1178(...)` com os dados das duas imagens e retorna seu resultado.
   - **Modo 2**:
     - Se `param_7 == 0`, usa `DAT_100fe7f8`.
     - Obtém um buffer/descritor para a primeira imagem via `DAT_100d1140(...)`.
     - Se válido, faz limpeza de escopo e tenta obter um segundo buffer/descritor.
     - Obtém buffer/descritor para a segunda imagem via `DAT_100d1140(...)`.
     - Se válido, faz limpeza de escopo e tenta uma chamada adicional de `DAT_100d1140(...)`.
     - Se tudo for válido, chama `DAT_100d1174(param_1, param_2, desc1, ptr1, desc2, ptr2)` e retorna seu resultado.
   - Se alguma etapa falhar, retorna `0`.
6. Se nem ambos os frames/handles forem válidos:
   - Se `param_4 != param_6`, retorna:
     - `3` se `param_4 >= param_6`;
     - `1` se `param_4 < param_6`.
   - Se forem iguais, retorna `2`.

## Chamadas importantes
| Chamada | Papel |
|---|---|
| `DAT_100d1178()` | Inicialização do backend 1 / comparação direta em modo 1 |
| `DAT_100d1174()` | Inicialização do backend 2 / comparação final em modo 2 |
| `FUN_100cc3a6()` | Resolução de frame de imagem |
| `DAT_100d1140()` | Operação de buffer/superfície para obter descritores/ponteiros |
| `FUN_10084310()` | Limpeza de escopo/RAII (inferência) |

## Pseudocódigo limpo
```c
int bbImagesCollide(int dx, int dy,
                    void *img1, int frame1,
                    void *img2, int frame2,
                    void *ctx)
{
    // Inicialização tardia do backend
    if (g_backendMode == 0) {
        if (g_fnBackend1()) {
            g_backendMode = 1;
        } else if (g_fnBackend2()) {
            g_backendMode = 2;
        } else {
            return 0;
        }
    }

    // Resolve frames para handles/ponteiros
    if (frame1 > 0)
        frame1 = resolveImageFrame(img1, frame1);
    if (frame2 > 0)
        frame2 = resolveImageFrame(img2, frame2);

    // Caminho principal: ambos os frames válidos
    if (frame1 != 0 && frame2 != 0) {
        if (g_backendMode == 1) {
            return g_fnBackend1(dx, dy, img1, frame1, img2, frame2);
        }

        if (g_backendMode == 2) {
            if (ctx == 0)
                ctx = g_defaultContext;

            // Primeira imagem
            void *desc1 = acquireBuffer(ctx, 0x220, img1, frame1, 0, 0, 0, 0);
            if (!desc1)
                return 0;

            scopeCleanup();
            void *ptr1 = acquireBuffer(ctx, 0x220, img1, frame1, desc1, ...);
            if (!ptr1)
                return 0;

            // Segunda imagem
            void *desc2 = acquireBuffer(ctx, 0x220, img2, frame2, ...);
            if (!desc2)
                return 0;

            scopeCleanup();
            if (acquireBuffer(ctx, 0x220, img2, frame2, desc2, ptr1?, 0, 0)) {
                return g_fnBackend2(dx, dy, desc1, ptr1, desc2, ptr2);
            }
        }

        return 0;
    }

    // Fallback quando nem ambos os frames são válidos
    if (frame1 != frame2)
        return (frame1 >= frame2) ? 3 : 1;

    return 2;
}
```

Observação: a ordem exata dos argumentos nas chamadas indiretas é inferida, pois o decompilador não expõe protótipos para `DAT_100d1178`, `DAT_100d1174` e `DAT_100d1140`. O significado de `0x220` e dos descritores também é inferência.