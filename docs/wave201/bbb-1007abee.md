# Relatório de Análise: `FUN_1007abee`

## 1. Informações Gerais
*   **Endereço:** `0x1007ABEE`
*   **Convenção de Chamada:** `cdecl` (padrão Blitz3D/BB3D), sem parâmetros, sem retorno (`void`).
*   **Nome Provável:** `CleanupEntities` ou `ReleaseEntityList` (inferência) — libera uma lista de objetos/entidades registrados em ponteiros globais.
*   **Contexto:** Jogo Blitz3D (BBB3D / Casa dos Artistas). Função típica de *shutdown* ou troca de nível para liberar recursos de entidades.

---

## 2. Parâmetros
*   **Nenhum.** A função opera exclusivamente sobre variáveis globais.

---

## 3. Variáveis Globais e Estruturas (Offsets)

| Símbolo (Ghidra) | Endereço | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `DAT_100d1128` | `0x100D1128` | `void (*)(void *)` | **Função de liberação/desalocação** (ex: `bbFreeEntity`, `FreeObject` ou `delete`). Armazenada em global para chamada indireta. |
| `PTR_DAT_100e5414` | `0x100E5414` | `void *` | Ponteiro para **Entidade/Objeto 1** (provavelmente a entidade principal, câmera ou mundo). |
| `PTR_DAT_100e5404` | `0x100E5404` | `void *` | Ponteiro para **Entidade/Objeto 2**. |
| `PTR_DAT_100e53f4` | `0x100E53F4` | `void *` | Ponteiro para **Entidade/Objeto 3**. |
| `PTR_DAT_100e53d4` | `0x100E53D4` | `void *` | Ponteiro para **Entidade/Objeto 4**. |

> **Nota:** Os endereços `0x100E53D4` a `0x100E5414` formam um bloco contíguo de 4 ponteiros (16 bytes em x86), sugerindo um **array estático de 4 entidades** ou slots fixos (inferência).

---

## 4. Chamadas Importantes
1.  **`(*DAT_100d1128)(ptr)`** — Chamada indireta da função de cleanup para cada um dos 4 ponteiros globais.
    *   A mesma função (`DAT_100d1128`) é reaproveitada para todos os objetos.
    *   Provavelmente verifica `NULL` internamente (padrão Blitz3D) ou assume ponteiros válidos.

---

## 5. Passo a Passo (Lógica Reconstruída)

1.  **Carrega função de liberação**  
    `pcVar1 = DAT_100d1128` — obtém o endereço da rotina de `Free`/destruição.
2.  **Libera Entidade 1**  
    Chama `pcVar1(PTR_DAT_100e5414)` — passa o ponteiro do slot 0 (offset mais alto).
3.  **Libera Entidade 2**  
    Chama `pcVar1(PTR_DAT_100e5404)` — slot 1.
4.  **Libera Entidade 3**  
    Chama `pcVar1(PTR_DAT_100e53f4)` — slot 2.
5.  **Libera Entidade 4**  
    Chama `pcVar1(PTR_DAT_100e53d4)` — slot 3 (offset base do array).
6.  **Retorno** — `void`, sem código de erro.

---

## 6. Pseudocódigo Limpo (C Anotado)

```c
// Endereço: 0x1007ABEE
// Provável: CleanupEntitySlots / ShutdownEntities
void CleanupEntitySlots(void)
{
    // Ponteiro para função de liberação global (ex: bbFreeEntity)
    // Offset: 0x100D1128
    void (*FreeEntityFunc)(void *entity) = (void (*)(void *))DAT_100d1128;

    // Array implícito de 4 slots de entidade (offsets decrescentes: 0x14, 0x10, 0xC, 0x8 relativos a base 0x100E53D4)
    // Slot 0: 0x100E5414
    // Slot 1: 0x100E5404
    // Slot 2: 0x100E53F4
    // Slot 3: 0x100E53D4

    FreeEntityFunc((void *)PTR_DAT_100e5414); // Entidade 1
    FreeEntityFunc((void *)PTR_DAT_100e5404); // Entidade 2
    FreeEntityFunc((void *)PTR_DAT_100e53f4); // Entidade 3
    FreeEntityFunc((void *)PTR_DAT_100e53d4); // Entidade 4

    // Não zera os ponteiros globais após liberar (inferência: responsabilidade do caller ou FreeEntityFunc faz isso)
}
```

---

## 7. Observações Finais
*   A função **não zera** os ponteiros globais após a liberação — se `FreeEntityFunc` não fizer isso, restarão *dangling pointers* (inferência de risco).
*   A ordem de liberação é **decrescente de endereço** (slot 3 → slot 0), o que pode importar se houver dependência hierárquica (pai/filho) entre as entidades (inferência).
*   `DAT_100d1128` costuma ser resolvido em tempo de execução (importação de `blitz3d.dll` ou similar) e patchado no `.data` pelo loader do Blitz3D.