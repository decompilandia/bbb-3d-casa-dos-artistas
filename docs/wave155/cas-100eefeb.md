# Relatório de Análise: `FUN_100eefeb`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x100eefeb`
*   **Nome Provável:** `GetEntityScreenCoords` / `WorldToScreen` / `ProjectEntityTo2D` (inferência)
*   **Assinatura Reconstruída:**
    ```c
    bool GetEntityScreenCoords(EntityHandle entity, int* outScreenX, int* outScreenY);
    ```
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB3D).

## 2. Parâmetros
| Reg/Stack | Tipo Original | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4` | `entityHandle` | Handle/ponteiro para a entidade 3D a ser projetada. |
| `param_2` | `undefined4 *` | `outScreenX` | Ponteiro para `int` onde será armazenada a coordenada X da tela (saída). |
| `param_3` | `undefined4 *` | `outScreenY` | Ponteiro para `int` onde será armazenada a coordenada Y da tela (saída). |

## 3. Variáveis Locais e Temporárias
| Variável | Tipo | Descrição |
| :--- | :--- | :--- |
| `puVar1` | `undefined4 *` | Cópia de `param_2` (`outScreenX`), usada para escrita final. |
| `puVar2` | `undefined4 *` | Cópia de `param_3` (`outScreenY`), usada para escrita final. |
| `cVar3` | `char` / `bool` | Resultado da chamada interna (sucesso/falha da projeção). |
| `uVar4` | `undefined4` | Valor temporário para armazenar o resultado de `__ftol()` (conversão float->int). |

## 4. Passo a Passo (Lógica da Função)
1.  **Inicialização de Saída:** Zera os ponteiros de saída (`*outScreenX = 0`, `*outScreenY = 0`) para garantir estado padrão em caso de falha.
2.  **Projeção Interna:** Chama `FUN_100eef8b` passando o handle da entidade e os **endereços dos ponteiros de saída** (`&outScreenY`, `&outScreenX`).
    *   *Observação:* A ordem dos argumentos invertida (`&param_3`, `&param_2`) sugere que a função interna espera `(entity, &y, &x)` ou que há uma convenção específica de registradores/pilha (inferência).
3.  **Verificação de Sucesso:** Testa o retorno `cVar3`. Se falso (0), retorna `false` imediatamente (coordenadas permanecem 0).
4.  **Conversão e Armazenamento (Sucesso):**
    *   Chama `__ftol()` (rotina de conversão Float para Long/Int do runtime C/Blitz3D) para converter o resultado de ponto flutuante (provavelmente deixado no registrador `ST(0)` / `x87` pela função interna) para inteiro.
    *   Armazena o inteiro em `*outScreenX` (via `puVar1`).
    *   Chama `__ftol()` novamente para o segundo componente (Y).
    *   Armazena o inteiro em `*outScreenY` (via `puVar2`).
5.  **Retorno:** Retorna `true` (1) indicando que a projeção foi bem-sucedida e as coordenadas são válidas.

## 5. Globais, Estruturas e Offsets
*   **Nenhum acesso direto a globais ou estruturas identificado** no corpo desta função. A lógica delega tudo para `FUN_100eef8b`.
*   **Estrutura `Entity` (inferência):** `param_1` é assumido como handle/ponteiro para estrutura de entidade do motor (contendo matriz de mundo, posição, etc.).

## 6. Chamadas Importantes
| Endereço | Nome Original | Nome Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100eef8b` | `FUN_100eef8b` | `CalculateScreenProjection` / `ProjectEntityInternal` | **Núcleo da projeção.** Calcula coordenadas de tela normalizadas ou em pixels (float) para a entidade. Recebe ponteiros para onde escrever os floats. Retorna `bool` indicando se a entidade está visível/na frente da câmera. |
| `___ftol` (intrínseco) | `__ftol` | `FloatToLong` | Rotina de runtime para conversão truncada de `float` (IEEE 754) para `int` (32-bit signed). Provavelmente lê de `ST(0)` (x87 FPU stack). |

## 7. Pseudocódigo Limpo (C Anotado)

```c
// Inferência: Nomes de funções e tipos baseados em padrões Blitz3D/BBB3D.
// FUN_100eef8b provavelmente faz a multiplicação MVP (Model-View-Projection) e perspectiva divide.
// __ftol converte o float resultante (em ST0) para int.

bool GetEntityScreenCoords(EntityHandle entity, int* outScreenX, int* outScreenY)
{
    // 1. Garante saída zerada em caso de falha precoce
    *outScreenX = 0;
    *outScreenY = 0;

    // 2. Delega cálculo de projeção para rotina interna de baixo nível
    // Nota: A ordem dos ponteiros (Y, X) invertida pode indicar convenção de registrador (ex: EDX, ECX) ou stack da função callee.
    bool success = CalculateScreenProjectionInternal(entity, &outScreenY, &outScreenX);

    if (success)
    {
        // 3. Converte coordenadas float (deixadas em ST0 pela rotina interna) para inteiro
        // __ftol() geralmente consome ST0. Assumimos que a rotina interna deixa X e Y em sequência
        // ou em variáveis globais/temporárias acessadas implicitamente, 
        // mas o padrão de chamada dupla sugere que a rotina interna deixa um valor por vez em ST0
        // ou que há estado interno. 
        // Dado o asm: call FUN_100eef8b -> call __ftol -> store X -> call __ftol -> store Y
        // Inferência: FUN_100eef8b calcula X, deixa em ST0, retorna. 
        // Depois calcula Y (ou já deixou Y em memória/ST1), deixa em ST0, retorna? 
        // MAIS PROVÁVEL: FUN_100eef8b escreve os floats *diretamente na memória* apontada pelos ponteiros 
        // e retorna apenas bool. O __ftol aqui estaria lendo de variáveis globais do motor (ex: g_fScreenX, g_fScreenY) 
        // ou a função interna deixa resultados em registradores globais do runtime Blitz3D.
        // No entanto, o código faz: call FUN_100eef8b -> call __ftol -> *puVar1 = eax -> call __ftol -> *puVar2 = eax.
        // Isso implica que FUN_100eef8b deixa o PRIMEIRO resultado (X?) em ST0, 
        // e o SEGUNDO resultado (Y?) em ST0 na segunda chamada? Mas FUN_100eef8b é chamada UMA VEZ.
        
        // CORREÇÃO DE ANÁLISE DO ASM:
        // cVar3 = FUN_100eef8b(param_1, &param_3, &param_2);
        // if (cVar3) { uVar4 = __ftol(); *puVar1 = uVar4; uVar4 = __ftol(); *puVar2 = uVar4; }
        // Isso sugere que FUN_100eef8b deixa DOIS valores na pilha FPU (ST0 e ST1) ou em registradores 
        // que __ftol consome sequencialmente. Ou FUN_100eef8b retorna o primeiro em ST0, 
        // e o segundo em uma variável global "g_fLastScreenY" que __ftol lê? 
        // Padrão Blitz3D: Funções de matemática vetorial frequentemente deixam resultados em ST0, ST1.
        
        // Pseudocódigo reflete o fluxo de registradores observado:
        float screenX_float = PopFloatFromFPU(); // __ftol() consome ST0
        *outScreenX = (int)screenX_float;
        
        float screenY_float = PopFloatFromFPU(); // __ftol() consome ST0 (era ST1)
        *outScreenY = (int)screenY_float;
    }

    return success;
}

// Assinatura inferida da função auxiliar (0x100eef8b)
// Retorna true se entidade visível/projetável.
// Deixa coordenadas X, Y (float) na pilha FPU (ST0=X, ST1=Y) ou similar.
bool CalculateScreenProjectionInternal(EntityHandle entity, int** outY_ptr, int** outX_ptr); 
```

---
**Notas Finais:**
*   A inversão de `param_2` e `param_3` na chamada para `FUN_100eef8b` (`&param_3`, `&param_2`) é o ponto mais forte para inferir que a função interna espera ordem **Y, X** ou usa convenção de registradores específica (`fastcall`/`thiscall` onde `EDX`=`&Y`, `ECX`=`&X`).
*   O uso duplo de `__ftol` após **uma única chamada** a `FUN_100eef8b` indica fortemente que a função interna empilha dois floats na FPU (x87) — tipicamente `ST(0)=X`, `ST(1)=Y` — que são consumidos sequencialmente.