# Relatório de Análise: `FUN_100cda9d`

## 1. Informações Gerais
*   **Endereço:** `0x100cda9d`
*   **Convenção de Chamada:** `__cdecl` (padrão x86, parâmetros na pilha, limpeza pelo chamador)
*   **Nome Provável:** `InicializarContextoRenderizacao` ou `PrepararFrameInicial` (inferência)
*   **Retorno:** `void`

## 2. Parâmetros
| Nome (Ghidra) | Tipo | Uso Observado | Significado Provável |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` (provavelmente `int` ou `float*`) | Passado para `FUN_100cdb38` | Contexto do dispositivo/motor gráfico ou parâmetros de configuração de viewport (inferência) |
| `param_2` | `undefined4` (provavelmente `int` ou `float*`) | Passado para `FUN_100cdb38` | Parâmetros adicionais de configuração (ex: resolução, flags) (inferência) |

## 3. Variáveis Locais & Estruturas (Stack Frame)
Tamanho total do frame: **~0x98 bytes (152 bytes)**.

| Offset (EBP) | Nome (Ghidra) | Tamanho | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `-0x98` | `local_98` | **0x94 (148 bytes)** | `struct ContextoRender` / `BB3D_FrameState` | Buffer principal zerado via `memset`. Provavelmente estado do frame ou estrutura de comando de draw. |
| `-0x04` | `local_68` | **4 bytes** | `int` / `enum RenderMode` | Recebe valor `3` se `FUN_100e83a7` falhar. Possível *fallback* de modo de renderização ou flag de erro. |
| `-0x14` | `local_78` | **16 bytes** | `struct Vec4` / `Matrix4x4` (parcial) / `Rect` | Argumento de saída (ptr) para `FUN_100e83a7`. |
| `-0x24` | `local_80` | **8 bytes** | `struct Vec2` / `Rect` / `float[2]` | Argumento de saída (ptr) para `FUN_100e83a7`. |

> **Nota:** Offsets são relativos ao `EBP` (base pointer). `local_68` está em `EBP-0x4`.

## 4. Chamadas Importantes (Callees)

| Endereço | Nome (Ghidra) | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100e83a7` | `FUN_100e83a7` | `int FUN_100e83a7(void* outParam1, void* outParam2)` | Consulta capacidades do dispositivo, modo de vídeo ou estado do driver. Retorna `0` em falha/indisponível. |
| `0x100cdb38` | `FUN_100cdb38` | `void FUN_100cdb38(void* contexto, int p1, int p2)` | Função principal de configuração do pipeline de renderização para o frame. Consome a struct zerada em `local_98`. |

## 5. Análise Passo a Passo

1.  **Limpeza de Estado (`memset`):**
    Zera **148 bytes** (`0x94`) no buffer `local_98`. Garante que a estrutura de estado do frame comece limpa (ponteiros nulos, contadores zerados, matrizes identidade implícitas).

2.  **Consulta de Ambiente/Capacidades (`FUN_100e83a7`):**
    Chama `FUN_100e83a7` passando endereços de `local_78` (16 bytes) e `local_80` (8 bytes) para receber dados de saída.
    *   **Se retorno == 0 (Falha):** Define `local_68 = 3`. Indica um modo de *fallback* (ex: *Software Rendering*, *Wireframe*, ou *Safe Mode*) (inferência).
    *   **Se retorno != 0 (Sucesso):** `local_68` mantém valor indeterminado/lixo da pilha (não inicializado explicitamente no `else`), mas a struct `local_98` será populada na próxima etapa com base nos parâmetros originais.

3.  **Configuração do Pipeline (`FUN_100cdb38`):**
    Chama a função de processamento principal passando:
    *   O buffer de estado limpo (`local_98`).
    *   Os parâmetros originais da função (`param_1`, `param_2`).
    Esta função provavelmente preenche `local_98` com comandos de draw, matrizes de view/projection e estados de textura/shader.

4.  **Retorno:**
    A função retorna `void`. O resultado (estado configurado em `local_98`) é provavelmente copiado para uma variável global ou passado adiante via registrador/ponteiro oculto não visível nesta assinatura, ou `FUN_100cdb38` possui side-effects globais.

## 6. Globais / Estruturas de Dados Referenciadas
*   **Nenhum acesso direto a endereços globais absolutos** (ex: `DAT_10xxxxxx`) identificado no corpo desta função.
*   Toda manipulação de estado ocorre via **pilha (stack)** e **parâmetros**.
*   `FUN_100cdb38` é o principal candidato a escrever em globais do motor (ex: `g_CurrentFrameContext`, `g_RenderDevice`).

## 7. Pseudocódigo Limpo (C Style)

```c
// Tipos inferidos para legibilidade (inferência)
typedef struct { char data[148]; } RenderFrameState; // local_98
typedef struct { char data[16]; } QueryOut1;         // local_78
typedef struct { char data[8];  } QueryOut2;         // local_80
typedef int RenderFallbackMode;                      // local_68

void InicializarContextoRenderizacao(void* param_1, void* param_2)
{
    RenderFrameState frameState; // [EBP-0x98]
    QueryOut1        queryOut1;  // [EBP-0x14]
    QueryOut2        queryOut2;  // [EBP-0x24]
    RenderFallbackMode fallbackMode; // [EBP-0x4]

    // 1. Zera estrutura de estado do frame (148 bytes)
    memset(&frameState, 0, sizeof(RenderFrameState));

    // 2. Tenta obter capacidades/configuração do dispositivo
    //    FUN_100e83a7 preenche queryOut1 e queryOut2 se bem sucedido.
    if (FUN_100e83a7(&queryOut1, &queryOut2) == 0)
    {
        // 3. Falha na consulta: Ativa modo de fallback (valor 3)
        //    Ex: RENDER_MODE_SAFE / SOFTWARE_RASTERIZER (inferência)
        fallbackMode = 3;
    }
    // else: fallbackMode não inicializado explicitamente (lixo de pilha),
    //       mas frameState será configurado normalmente a seguir.

    // 4. Configura pipeline de renderização com params originais
    //    Provavelmente aplica matrizes, viewports, estados de textura em 'frameState'
    FUN_100cdb38(&frameState, param_1, param_2);

    // Retorno implícito (void)
    // Nota: 'frameState' morre no escopo salvo se FUN_100cdb38 copiar para global/static.
}
```