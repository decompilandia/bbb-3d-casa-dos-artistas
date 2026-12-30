# Relatório de Análise de Função Descompilada

### 1. Nome Provável
**`UpdateAnimationSystem`** (Sistema de Atualização de Animações)
*Inferência:* A função itera sobre uma lista global de objetos, manipula offsets de frames (índices), calcula deltas de tempo e trata estados de erro específicos de mídia, comportamento típico de um motor de animação.

### 2. Parâmetros
- **Entrada:** `void` (nenhum parâmetro explícito).
- **Retorno:** `undefined4` ( retorna 0, provavelmente `int` ou `bool` indicando sucesso/fim).

### 3. Passo a Passo da Execução
1.  **Trava/Sinalização:** Seta variável global `DAT_1015875e` para 1 (indica processamento ativo).
2.  **Verificação de Loop:** Só executa se `DAT_1015875d` for 0.
3.  **Primeiro Passo (Coleta e Atualização de Estados):**
    *   Zera contadores locais (arrays `auStack_11c` e `auStack_220` com limite 64, contadores `local_c`, `local_10`).
    *   Itera pela lista global `DAT_101586d4`.
    *   Ignora entradas nulas ou com flags `0x44` ativas. Se flag `0x01` (Active/Enabled) está ativa, ignora também.
    *   **Processamento:**
        *   Atualiza timers internos (chamadas `FUN_100eefeb`).
        *   Limpa flags (`AND 0xffffffe`) e checa visibilidade/atualização (`FUN_100ef2ac`, `FUN_100ef2ce`).
        *   Preenha arrays locais com identificadores de decodificação (`puVar1[3]`) e incrementa contagem.
4.  **Verificação de Atividade:** Se `local_c` (contador total) for 0, chama `FUN_100d6c26(5)` (provavelmente `StopMusic` ou pausa de sistema).
5.  **Segundo Passo (Processamento de Animação):**
    *   Se houverem objetos, tenta selecioná-los (`FUN_100aa314`).
    *   Itera novamente sobre a lista global.
    *   Verifica compatibilidade com os arrays de seleção. Se compatível:
        *   **Decodificação de Áudio/Vídeo:**
            *   Obtém *frame* atual (`puVar1[8]`) e *frame* alvo/fim.
            *   Calcula distância e tenta avançar o frame (`FUN_100aa338`). Atualiza índice `puVar1[8]`.
            *   Se erro de tempo (`0x273d` a `0x276d`), define flag `0x04` (Error/Pause).
        *   **Decodificação de Rosa de Cores (Paleta):**
            *   Similar ao frame, atualiza índices de paleta (`puVar1[0xd]` e offsets).
6.  **Liberação:** Restaura variável global `DAT_1015875e` para 0 e encerra.

### 4. Globais e Estruturas (Inferência)
*   **`DAT_1015875d`**: Sinalizador de "Pausa Global" ou "Música Tocando".
*   **`DAT_1015875e`**: Sinalizador de "Sistema Ocupado" (Lock/Mutex).
*   **`DAT_101586d4`**: Ponteiro para array global de estruturas de animação/mídia.

**Estrutura Inferida do Objeto (`puVar1`):**
| Offset | Uso Provável | Tipo |
| :--- | :--- | :--- |
| `+0x00` | Flags de Estado (1=Ativo, 2=?, 4=Erro, 8=?, 0x40=?, 0x80=?) | uint |
| `+0x03` | Handle/ID externo do canal ou animação | uint |
| `+0x04` | Frame Início | uint |
| `+0x05` | Frame Fim | uint |
| `+0x06` | Loop Point (Reset) | uint |
| `+0x07` | Velocidade/Passo | uint |
| `+0x08` | Frame Atual | uint |
| `+0x09` | Frame Alvo Temporal | uint |
| `+0x0E` | Handle de Recurso/Interface Gráfica | uint |
| `+0x0B` a `+0x0D` | Controle de Paleta/Rosa (Animação de cores) | uint |

### 5. Chamadas Importantes
*   `FUN_100cea24(uint)`: **`LockResource`** (Bloqueia recurso para edição).
*   `FUN_100cea36(uint)`: **`UnlockResource`** (Desbloqueia recurso).
*   `FUN_100eefeb(ptr, ptr, ptr)`: **`UpdateAnimTimer`** (Calcula tempo decorrido para frames).
*   `FUN_100ef2ac(ptr)` / `FUN_100ef2ce(ptr)`: **`IsVisible`** / **`NeedsUpdate`** (Checagens de renderização).
*   `FUN_100aa314(...)`: **`SelectActiveObjects`** (Seleciona vetores de estado para processamento).
*   `FUN_100aa338(handle, frame, delta, flags)`: **`SetVideoFrame`** (Avança frame de vídeo/textura).
*   `FUN_100aa33e(handle, index, delta, flags)`: **`SetColorRose`** (Avança índice de paleta).
*   `thunk_FUN_100fab8e()`: **`GetLastErrorCode`** (Recupera erro da operação anterior).

### 6. Pseudocódigo Limpo
```c
void UpdateAnimationSystem(void) {
    AnimationStruct *anim_ptr;
    uint *iterator;
    int error_code, frame_result;
    int selection_array1[64], selection_array2[64];
    int count1, count2, max_frame, total_active;

    GlobalBusyFlag = 1;
    if (GlobalRunFlag == 0) {
        do {
            // Fase 1: Coleta e Atualização de Timers
            count1 = 0; count2 = 0; total_active = 0; max_frame = 0;
            iterator = &GlobalAnimationList;
            
            while ((int)iterator < GLOBAL_LIST_END) {
                anim_ptr = *iterator;
                
                // Pula se nulo, com erro ou já processado
                if (anim_ptr != NULL && (anim_ptr->flags & 0x44) == 0) {
                    if ((anim_ptr->flags & 1) == 0) {
                        LockResource(anim_ptr->resource_handle);
                        
                        // Atualiza temporizadores
                        UpdateTimer(anim_ptr);
                        
                        // Limpa flags antigas e checa visibilidade
                        anim_ptr->flags &= ~0x0180; // Inferência de máscara
                        if (IsVisibleForUpdate(anim_ptr)) {
                            if (count1 < 64) selection_array1[count1++] = anim_ptr->id;
                            if (anim_ptr->id > max_frame) max_frame = anim_ptr->id;
                        }
                        if (NeedsColorUpdate(anim_ptr)) {
                             if (count2 < 64) selection_array2[count2++] = anim_ptr->id;
                             if (anim_ptr->id > max_frame) max_frame = anim_ptr->id;
                        }
                        UnlockResource(anim_ptr->resource_handle);
                    } else {
                        // Caso especial (Remoção)
                        DestroyObject(anim_ptr);
                        *iterator = NULL;
                    }
                }
                iterator++;
            }

            if (total_active == 0) {
                PauseSystem(5);
            } else {
                // Seleciona baseado na contagem
                if (SelectActiveObjects(0, &count1, &count2, 0, &flags) != -1) {
                    iterator = &GlobalAnimationList;
                    while ((int)iterator < GLOBAL_LIST_END) {
                        anim_ptr = *iterator;
                        if (anim_ptr && !(anim_ptr->flags & 8)) {
                            // Processa Array 1 (Frames)
                            if (IsInSelection(anim_ptr->id, &count1)) {
                                LockResource(anim_ptr->resource_handle);
                                // Calcula шаг (step)
                                int step = CalculateStep(anim_ptr);
                                // Tenta mover frame
                                frame_result = SetFrame(anim_ptr->id, anim_ptr->current_frame, step, 0);
                                
                                if (frame_result < 0) {
                                    error_code = GetError();
                                    if (error_code >= 0x273E && error_code <= 0x276D) {
                                        // Erros de mídia específicos (Buffer underrun/Timeout)
                                        anim_ptr->flags |= 4; // Marca erro
                                    }
                                    frame_result = 0; // Reset incremental
                                }
                                else if (frame_result == 0) {
                                    anim_ptr->flags |= 0x40; // Fim da animação?
                                }
                                // Avança frame
                                anim_ptr->current_frame += frame_result;
                                if (anim_ptr->current_frame >= anim_ptr->total_frames) {
                                    anim_ptr->current_frame = anim_ptr->loop_point;
                                }
                                UnlockResource(anim_ptr->resource_handle);
                            }
                            
                            // Processa Array 2 (Paleta/Rosa) - Lógica similar
                            if (IsInSelection(anim_ptr->id, &count2)) {
                                LockResource(anim_ptr->resource_handle);
                                // Calcula e atualiza índice de paleta
                                int pal_step = anim_ptr->pal_end - anim_ptr->pal_current;
                                int pal_res = SetPalette(anim_ptr->id, anim_ptr->pal_current, pal_step, 0);
                                if (pal_res < 0) {
                                     if (IsMediaError(GetError())) anim_ptr->flags |= 4;
                                     pal_res = 0;
                                }
                                anim_ptr->pal_current += pal_res;
                                if (anim_ptr->pal_current >= anim_ptr->pal_limit)
                                    anim_ptr->pal_current = anim_ptr->pal_start;
                                UnlockResource(anim_ptr->resource_handle);
                            }
                        }
                        iterator++;
                    } // Fim loop interno
                }
            }
        } while (GlobalRunFlag == 0);
    }
    GlobalBusyFlag = 0;
    return 0;
}
```