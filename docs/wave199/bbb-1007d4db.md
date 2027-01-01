# Relatório de Análise: `__ctrandisp1`

## 1. Identificação
| Item | Detalhe |
| :--- | :--- |
| **Nome Original** | `__ctrandisp1` |
| **Nome Provável** | `LoadAndSetTransformDispatch1` (inferência) |
| **Tipo** | Função de Biblioteca (Visual Studio Runtime / Blitz3D Internal) |
| **Convenção de Chamada** | `__cdecl` (padrão x86) |

## 2. Assinatura e Parâmetros
```c
void __ctrandisp1(undefined4 param_1, undefined4 param_2);
```
| Parâmetro | Tipo | Nome Sugerido | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| `param_1` | `void*` / `int` | `srcPtr` | Ponteiro para dados de origem (ex: matriz, vetor, mesh) a ser carregado. |
| `param_2` | `void*` / `int` | `dstPtr` / `context` | Ponteiro de destino ou contexto de renderização/estado. |

> **Nota:** `undefined4` indica inteiro de 32 bits sem tipo definido (ponteiro ou `int` em x86).

## 3. Análise Passo a Passo
1.  **Carregamento de Dados (`__fload`)**
    *   Chama `__fload(param_1, param_2)`.
    *   Provavelmente copia dados de transformação (matriz 4x4, posição/rotação/escala) da origem (`param_1`) para um registrador interno, pilha de matrizes ou estrutura de destino (`param_2`).
    *   O prefixo `__f` sugere operação com **ponto flutuante** (Float Load).

2.  **Dispatch de Transformação (`__trandisp1`)**
    *   Chama `__trandisp1()` sem argumentos.
    *   Provavelmente processa os dados carregados no passo anterior e os envia para o pipeline de renderização (ex: `SetTransform` do DirectX 7 / OpenGL) ou atualiza a matriz de modelo/mundo ativa.
    *   O sufixo `1` sugere uma variação específica (ex: Matriz Mundo, View, Projection, ou tipo de entidade).

3.  **Finalização / Limpeza (`FUN_1007d3a3`)**
    *   Chama função interna `FUN_1007d3a3()`.
    *   Provável: limpeza de registradores FPU, desbloqueio de pipeline, ou atualização de *dirty flags* de cena.

## 4. Globais, Estruturas e Offsets
*Nenhum acesso direto a globais ou estruturas com offsets visível no corpo desta função.* O estado é passado via parâmetros ou mantido em estado global implícito pelas funções chamadas (`__fload`, `__trandisp1`).

## 5. Chamadas Importantes (Call Graph)
| Endereço / Nome | Tipo | Propósito Provável |
| :--- | :--- | :--- |
| `__fload` | **Runtime / Intrínseco** | Carrega valores float (matriz/vetor) da memória para registradores FPU/SSE ou estado interno. |
| `__trandisp1` | **Engine Internal** | Aplica a transformação carregada no dispositivo gráfico (D3D7 `SetTransform`) ou estado da engine. |
| `FUN_1007d3a3` | **Engine Internal (0x1007D3A3)** | Rotina de pós-processamento / housekeeping (inferência). |

## 6. Pseudocódigo Limpo (Reconstruído)

```c
// Inferência: Configura uma transformação específica (provavelmente World Matrix) no dispositivo gráfico.
void LoadAndSetTransformDispatch1(void* pSrcTransformData, void* pRenderContextOrDest)
{
    // 1. Carrega dados de transformação (matriz 4x4 floats) para registradores/estado interno
    // __fload sugere "Float Load" - move 16 floats (matriz 4x4) ou vetores para FPU/SSE
    InternalFloatLoad(pSrcTransformData, pRenderContextOrDest);

    // 2. Envia transformação para o pipeline gráfico (Direct3D 7 / OpenGL)
    // __trandisp1 -> "Transform Dispatch 1" (ex: D3DTRANSFORMSTATE_WORLD)
    DispatchTransformStage1();

    // 3. Housekeeping: sincroniza pipeline, limpa flags, ou desbloqueia estado
    RenderPipelinePostTransformHook(); // FUN_1007d3a3
}
```

## 7. Observações Finais
*   **Origem:** Função de biblioteca do Visual Studio (provavelmente `MSVCRT` ou lib estática do Blitz3D linkada), usada internamente pela engine para abstração de hardware (DirectX 7).
*   **Contexto Blitz3D:** O Blitz3D gerencia matrizes (World, View, Proj) em uma pilha interna. Esta função parece ser o *setter* otimizado para um slot específico (`1`).
*   **Perigo:** `FUN_1007d3a3` é um endereço relativo à imagem base (`0x10000000` base padrão). Se houver ASLR/Rebase, o offset `0x7D3A3` é o valor estável para análise estática.