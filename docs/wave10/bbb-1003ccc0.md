# Relatório de função (inferências marcadas)

## Nome provável
- `RenderScene` / `RenderWorld` customizado do jogo (inferência).
- Alternativas possíveis: `DesenharCena`, `AtualizarERenderizarMundo` (inferência).

## Assinatura observada
```c
void FUN_1003ccc0(undefined4 param_1, int param_2)
```

- `param_1`: não é usado diretamente no corpo visível; pode ser `tween`/reservado/legado (inferência).
- `param_2`: modo de renderização/câmera:
  - `0`: copia matriz de câmera global para `DAT_100fb308` e modo de render `0`.
  - `!= 0`: executa pipeline estendido de preparação de view matrix e modo `1`.

## Visão geral
A função prepara matrizes de visão (view/camera), define modo de render, percorre listas de objetos, aplica teste de visibilidade, processa objetos em múltiplas passagens e desenha/flusha resultados. Há uso intensivo de buffers em anel de 64 entradas para matrizes 3x3 + vetor.

## Globais e estruturas (offsets)

### Controle de anel/buffers
- `DAT_100fa964`: contador de índice para anel, usado com `& 0x3f` (64 entradas).
- `DAT_100fb5a8`: base do anel de transformações; stride `0x30` bytes (12 `dword`s).
  - offset `+0x00..+0x23`: matriz 3x3 (9 floats).
  - offset `+0x24..+0x2f`: vetor/translation (3 floats), acessado via `DAT_100fb5cc`.
- `DAT_100fb308`: matriz global de visão/câmera de 48 bytes (12 `dword`s), copiada para/de anel.

### Listas de objetos
- `DAT_100fb2fc`: ponteiro base da lista principal de objetos.
- `DAT_100fb300`: ponteiro final da lista principal; contagem = `(end - begin) >> 2`.
- `DAT_100fb2ec`: ponteiro base da lista secundária de objetos.
- `DAT_100fb2f0`: ponteiro final da lista secundária.
- `DAT_100fb2bc`: ponteiro para estrutura/objeto atual ou câmera global; campo `+0x234` é consultado.

### Visibilidade/frustum
- `DAT_100fb32c`: estrutura de frustum/visibilidade passada para `FUN_10058950`.

### Campos de objeto (offsets)
- `obj + 0x230` (`obj[0x8c]`): inteiro; loop continua enquanto `> 0`.
- `obj + 0x234` (`obj[0x8d]`): inteiro/flag; usado para decidir câmera associada.
- `obj + 0x24`: vetor de posição/transformação do objeto (usado no modo estendido).
- `vtable + 0x38`: método virtual chamado com buffer `local_1cc` (460 bytes), provável bounds/transform (inferência).

## Chamadas importantes
- `FUN_10047610`: obtém câmera/objeto ativo (inferência).
- `FUN_100237c0(mode)`: define modo de render.
- `FUN_10023a9f(pass)`: define passagem de render (`0`, `1`, `2`).
- `FUN_10023ab3(matrix)`: define matriz atual.
- `FUN_10023b29(camera)`: define câmera ativa.
- `FUN_1003d270(viewMatrix, target, flag)`: renderiza mundo com matriz de visão.
- `FUN_1004fdf0(flag)`: obtém render target/backbuffer (inferência).
- `FUN_10058950(frustum)`: teste de visibilidade.
- `FUN_10058fb0(flag)`: desenha/processa objeto (inferência).
- `FUN_1003d300(obj, bounds)`: desenha objeto na passagem.
- `FUN_1003d490()`: flush/finalização de passagem.
- `FUN_1003d580()`: iterador/condição de continuação (inferência).
- `FUN_1003d9a0(&obj)`, `FUN_1003daa0()`: processamento/avanço de objetos (inferência).

## Passo a passo

1. Se `param_2 == 0`:
   - Obtém objeto/câmera ativa via `FUN_10047610`.
   - Copia 48 bytes para `DAT_100fb308`.
   - Chama `FUN_100237c0(0)`.

2. Se `param_2 != 0`:
   - Obtém objeto ativo.
   - Registra matriz base em anel (`FUN_1000882f`).
   - Constrói vetores com `FUN_10031070` e matriz com `FUN_1003d220`.
   - Transforma/inverte matrizes com `FUN_10007796`, `FUN_10007bda`, `FUN_10008eb9`.
   - Usa objeto `+0x24` para compor vetor final.
   - Copia resultado para `DAT_100fb308`.
   - Chama `FUN_100237c0(1)`.

3. Código comum:
   - Registra nova entrada no anel com matriz de `FUN_1000882f` e vetor transformado.
   - Define matriz atual com `FUN_10023ab3`.
   - Obtém target com `FUN_1004fdf0(param_2 != 0)`.
   - Chama `FUN_1003d270(DAT_100fb308, target, param_2 != 0)`.

4. Primeira passagem de objetos (`FUN_10023a9f(1)`):
   - Percorre lista principal enquanto houver objetos e `obj+0x230 > 0`.
   - Testa visibilidade com `FUN_10058950`.
   - Se visível:
     - Chama método virtual `+0x38` em buffer de 460 bytes.
     - Processa objeto, ajusta câmera conforme `obj+0x234`.
     - Desenha com `FUN_10058fb0(0)` e `FUN_10058fb0(1)`.
     - Itera com `FUN_1003d580`/`FUN_1003daa0`.

5. Segunda passagem (`FUN_10023a9f(0)`):
   - Percorre lista secundária.
   - Se visível, chama `FUN_1003d300(obj, bounds)`.

6. Terceira passagem (`FUN_10023a9f(2)` + `FUN_1003d490`):
   - Retorna para modo `1`.
   - Percorre restante da lista principal.
   - Se visível, chama `FUN_1003d300` e `FUN_1003d490`.

## Pseudocódigo limpo (inferências marcadas)

```c
// inferência: função de renderização de cena/mundo
void RenderScene(float unusedTween, int mode) {
    if (mode == 0) {
        CameraOrObject* cam = GetActiveCamera(); // FUN_10047610
        g_viewMatrix = *cam; // 48 bytes
        SetRenderMode(0); // FUN_100237c0
    } else {
        Object* obj = GetActiveCamera(); // FUN_10047610
        int i0 = ringIndex++;
        g_xform[i0].matrix = GetBaseMatrix(); // FUN_1000882f
        // ... composição/transformação de matrizes (inferência)
        int i3 = ringIndex++;
        g_viewMatrix = g_xform[i3]; // 48 bytes
        SetRenderMode(1);
    }

    int i = ringIndex++;
    g_xform[i].matrix = GetBaseMatrix(); // FUN_1000882f
    g_xform[i].vector = TransformVector(...); // FUN_10007bda/FUN_10008eb9
    SetCurrentMatrix(&g_xform[i].matrix);

    void* target = GetRenderTarget(mode != 0); // FUN_1004fdf0
    RenderWorld(g_viewMatrix, target, mode != 0); // FUN_1003d270

    SetRenderPass(1); // FUN_10023a9f
    for (uint k = 0; g_objects && k < objectCount && g_objects[k]->field_230 > 0; ) {
        Object* o = g_objects[k++];
        if (IsVisible(g_frustum)) { // FUN_10058950
            o->vtable->GetBounds(bounds460); // offset 0x38
            if (HasMore()) { // FUN_1003d580
                CameraOrObject* c = (o->field_234 == 0) ? GetActiveCamera() : NULL;
                SetActiveCamera(c); // FUN_10023b29
                DrawOrProcess(o, 0); // FUN_10058fb0
            }
            if (HasMore()) {
                ProcessObject(&o); // FUN_1003d9a0
            }
            bool visibleState = true;
            while (HasMore()) {
                if (g_currentCameraOrWorld->field_234 == 0) {
                    SetActiveCamera(GetActiveCamera());
                    visibleState = true;
                } else if (visibleState) {
                    SetActiveCamera(NULL);
                    visibleState = false;
                }
                DrawOrProcess(o, 1); // FUN_10058fb0
                AdvanceObject(); // FUN_1003daa0
            }
        }
    }

    SetRenderPass(0);
    for (uint k = 0; g_secondaryObjects && k < secondaryCount; k++) {
        Object* o = g_secondaryObjects[k];
        if (IsVisible(g_frustum)) {
            DrawObject(o, bounds460); // FUN_1003d300
        }
    }

    SetRenderPass(2);
    FlushPass(); // FUN_1003d490
    SetRenderPass(1);
    while (g_objects && k < objectCount) {
        Object* o = g_objects[k++];
        if (IsVisible(g_frustum)) {
            DrawObject(o, bounds460); // FUN_1003d300
            FlushPass(); // FUN_1003d490
        }
    }
}
```

Observação: nomes de funções/globais são inferidos a partir do padrão de uso; a semântica exata de cada helper pode variar.