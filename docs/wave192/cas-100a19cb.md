# Relatório de Análise: `__ctrandisp1`

## 1. Identificação
*   **Nome Original:** `__ctrandisp1`
*   **Nome Provável (inferência):** `RenderCurrentTextureStage1` ou `DrawTextureStage1`
*   **Convenção de Chamada:** `__cdecl` (padrão Visual Studio x86)
*   **Arquitetura:** x86 (32-bit)
*   **Contexto:** Biblioteca de runtime Blitz3D (BBB3D / Casa dos Artistas)

## 2. Assinatura e Parâmetros
```c
void __ctrandisp1(undefined4 param_1, undefined4 param_2);
```
| Parâmetro | Tipo Original | Tipo Provável (inferência) | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` | `float*` ou `BBVertex*` | Ponteiro para dados de vértice/textura a serem carregados (provavelmente coordenadas UV ou buffer de vértices). |
| `param_2` | `undefined4` | `int` ou `DWORD` | Contagem de vértices, stride, ou flags de formatação para o carregamento. |

> **Nota:** `undefined4` indica um inteiro de 32 bits sem tipo definido pelo descompilador. Em Blitz3D, rotinas de "trandisp" (Triangle Display) geralmente recebem ponteiros para arrays de floats (vértices/UVs) e contagens.

## 3. Análise Passo a Passo
1.  **Carregamento de Dados (`__fload`):** Prepara o estado interno da pipeline de renderização (provavelmente copiando vértices/UVs para buffers internos ou registradores de hardware) usando os parâmetros recebidos.
2.  **Dispatch de Triângulos (`__trandisp1`):** Executa a submissão da geometria (Draw Call) para o estágio de textura 1 (Multi-texturing). O sufixo `1` sugere fortemente o manuseio do **Texture Stage 1** (segunda textura em multitextura).
3.  **Limpeza/Finalização (`FUN_100a1893`):** Realiza tarefas pós-renderização (ex: desligar estados, liberar buffers temporários, restaurar ponteiros). Endereço fixo `0x100a1893` indica função interna da engine não exportada pelo nome.

## 4. Globais, Estruturas e Offsets
*   **Nenhum acesso direto a globais/offsets visível** no corpo da função.
*   O estado global (dispositivo D3D, buffers de vértices ativos, texturas ligadas) é manipulado implicitamente pelas funções chamadas (`__fload`, `__trandisp1`).

## 5. Chamadas Importantes (Call Graph)
| Endereço / Nome | Tipo | Descrição Provável (inferência) |
| :--- | :--- | :--- |
| `__fload` | **Library Export** | *Float Load*: Carrega dados de vértice/UV no buffer de comando ou vertex buffer dinâmico. |
| `__trandisp1` | **Library Export** | *Triangle Display Stage 1*: Submete primitivas (triângulos) usando o Texture Stage 1. |
| `FUN_100a1893` | **Internal (0x100a1893)** | *Cleanup/PostDraw*: Rotina interna de finalização de frame/desenho. |

## 6. Pseudocódigo Limpo (Reconstruído)

```c
// Inferência: Função wrapper para desenhar um lote de triângulos no Estágio de Textura 1.
// Comum em pipelines de Multi-Texturing (ex: Lightmap + BaseTexture, ou Detail Mapping).
void RenderTextureStage1(void* pVertexData, DWORD dwVertexCountOrFlags)
{
    // 1. Prepara buffers internos com os dados geométricos/UVs do estágio 1
    LoadVertexBufferStage1(pVertexData, dwVertexCountOrFlags); // __fload

    // 2. Emite o Draw Call para a API gráfica (Direct3D 7/8) no Texture Stage 1
    DrawTrianglesStage1(); // __trandisp1

    // 3. Limpeza de estado temporário (unbind buffers, reset pointers, etc.)
    CleanupDrawState();    // FUN_100a1893
}
```

## 7. Observações Finais (Inferências)
*   **Contexto Multi-Texturing:** A existência de `__trandisp1` (vs `__trandisp0` ou base) implica que a engine Blitz3D desta versão suporta **Multi-Texturing** (provavelmente 2 estágios: Stage 0 Base + Stage 1 Lightmap/Detail).
*   **Otimização:** Esta função aparenta ser um "fast path" hardcoded para o Stage 1, evitando verificações de estado genéricas presentes no renderizador principal.
*   **`FUN_100a1893`:** Por ser um endereço bruto, é provável que seja uma função `static` do arquivo de objeto C++ original, inlinada ou não exportada na tabela de símbolos da DLL/EXE.