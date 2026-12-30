# Relatório da função `FUN_100fa57a`

## Nome provável (inferência)
Rotina de **comparação/colisão de imagens ou buffers gráficos**, com caminho acelerado por hardware e caminho por software.  
Candidatos prováveis: `ImagesCollide`, `CompareImageBuffers` ou equivalente interno do jogo/engine. A inferência vem do padrão: inicialização de modo gráfico, travamento de frames de imagem, descritores de superfície e chamada final a rotinas `HardwareCompare`/`SoftwareCompare`.

## Assinatura provável
```c
int FUN_100fa57a(
    int param_1,        // provável deslocamento/flag X ou parâmetro de comparação
    int param_2,        // provável deslocamento/flag Y ou parâmetro de comparação
    void *param_3,      // primeira imagem/superfície
    int param_4,        // frame/índice da primeira imagem; se >0 é convertido/travado
    void *param_5,      // segunda imagem/superfície
    int param_6,        // frame/índice da segunda imagem; se >0 é convertido/travado
    void *param_7       // contexto/superfície opcional; 0 usa padrão DAT_101333b8
);
```

## Passo a passo
1. Inicializa o modo gráfico global `DAT_10158928` se ainda for `0`:
   - Tenta `DAT_10100178()`; se retornar `0`, define modo `1` (inferência: hardware/DirectDraw).
   - Se falhar, tenta `DAT_10100174()`; se retornar `0`, define modo `2` (inferência: software/GDI).
   - Se ambos falharem, retorna `0`.
2. Se `param_4 > 0`, substitui `param_4` por `FUN_100fa795(param_3, param_4)` (inferência: travamento/conversão do frame da primeira imagem).
3. Se `param_6 > 0`, substitui `param_6` por `FUN_100fa795(param_5, param_6)` (inferência: travamento/conversão do frame da segunda imagem).
4. Se ambos os buffers/resultados forem não nulos:
   - **Modo 1**: chama diretamente `DAT_10100178(param_1, param_2, param_3, param_4, param_5, param_6)` e retorna seu resultado.
   - **Modo 2**: usa `param_7` ou `DAT_101333b8` como contexto padrão; monta descritores `aiStack_58` e `aiStack_98`; trava/atualiza superfícies via `DAT_10100140`; chama `FUN_100a7530()` em blocos de limpeza; finalmente chama `DAT_10100174(param_1, param_2, desc1, ptr1, desc2, ptr2)`.
   - Se qualquer etapa falhar, retorna `0`.
5. Se não houver ambos os buffers válidos, faz comparação de fallback entre `param_4` e `param_6`:
   - se diferentes, retorna `1` se `param_4 < param_6`, ou `3` se `param_4 > param_6`;
   - se iguais, retorna `2`.

## Globais e estruturas (offsets/inferências)
- `DAT_10158928`: modo gráfico inicializado.
  - `0` = não inicializado
  - `1` = hardware
  - `2` = software
- `DAT_10100178`: ponteiro para rotina de inicialização/comparação hardware.
- `DAT_10100174`: ponteiro para rotina de inicialização/comparação software.
- `DAT_10100140`: ponteiro para rotina de trava/atualização/liberação de superfície.
- `DAT_101333b8`: contexto/superfície padrão quando `param_7 == 0`.
- `FUN_100fa795`: conversão/travamento de frame de imagem em buffer/superfície.
- `FUN_100a7530`: rotina auxiliar de limpeza/encerramento de bloco, usada em trechos com SEH.

### Descritores locais
- `aiStack_58[4]`: descritor da primeira superfície/buffer.
  - `[0] = param_7` (ou contexto padrão)
  - `[1] = 0x220` (544; provável tamanho/formato/flags do descritor)
  - `[2] = param_3`
  - `[3] = param_4`
- `aiStack_98[3..]`: descritor da segunda superfície/buffer, mesma estrutura para `param_5`/`param_6`.
- Constante `0x220`: provável tamanho de descritor ou parâmetro fixo da API interna de superfície.

## Chamadas importantes
- `DAT_10100178()`: inicialização/teste do caminho hardware.
- `DAT_10100174()`: inicialização/teste do caminho software.
- `FUN_100fa795()`: travamento/conversão de frames.
- `DAT_10100140(...)`: trava/atualiza/libera superfícies no modo software.
- `FUN_100a7530()`: limpeza auxiliar.
- `DAT_10100174(...)` final: comparação software usando dois descritores/ponteiros travados.

## Pseudocódigo limpo
```c
int FUN_100fa57a(int p1, int p2,
                  void *img1, int frame1,
                  void *img2, int frame2,
                  void *ctx)
{
    static int graphicsMode = DAT_10158928; // 0,1,2

    if (graphicsMode == 0) {
        if (DAT_10100178() == 0) {
            graphicsMode = 1;                 // hardware
        } else if (DAT_10100174() == 0) {
            graphicsMode = 2;                 // software
        } else {
            return 0;
        }
        DAT_10158928 = graphicsMode;
    }

    if (frame1 > 0)
        frame1 = FUN_100fa795(img1, frame1);

    if (frame2 > 0)
        frame2 = FUN_100fa795(img2, frame2);

    if (frame1 != 0 && frame2 != 0) {
        if (graphicsMode == 1) {
            return DAT_10100178(p1, p2, img1, frame1, img2, frame2);
        }

        if (graphicsMode == 2) {
            if (ctx == 0)
                ctx = DAT_101333b8;

            SurfaceDesc desc1 = { ctx, 0x220, img1, frame1 };
            void *ptr1 = DAT_10100140(ctx, 0x220, img1, frame1, &desc1, 0, 0, 0);
            if (ptr1) {
                DAT_10100140(ctx, 0x220, img1, frame1, &desc1, ptr1, 0, 0);
                FUN_100a7530();

                SurfaceDesc desc2 = { ctx, 0x220, img2, frame2 };
                void *ptr2 = DAT_10100140(ctx, 0x220, img2, frame2, &desc2, 0, 0, 0);
                if (ptr2) {
                    DAT_10100140(ctx, 0x220, img2, frame2, &desc2, ptr2, 0, 0);
                    FUN_100a7530();

                    return DAT_10100174(p1, p2, &desc1, ptr1, &desc2, ptr2);
                }
            }
        }

        return 0;
    }

    // Fallback quando nem todos os buffers estão válidos.
    if (frame1 != frame2)
        return (frame1 < frame2) ? 1 : 3;

    return 2;
}
```