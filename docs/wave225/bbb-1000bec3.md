## Relatório de Análise: `FUN_1000bec3`

### 1. Nome Provável
**`InicializarSistemaParticulas`** ou **`ResetarGerenciadorEfeitos`** (inferência)
*   *Justificativa:* A função zera três variáveis globais sequenciais (provavelmente contadores, índices ou ponteiros de estado) e retorna sucesso (1). Padrão típico de inicialização de subsistemas (partículas, decals, pool de entidades) em engines Blitz3D.

---

### 2. Parâmetros
**Nenhum** (`void`).

---

### 3. Passo a Passo
1.  Define `DAT_100fa94c` como `0`.
2.  Define `DAT_100fa950` como `0`.
3.  Define `DAT_100fa948` como `0`.
4.  Retorna `1` (sucesso/verdadeiro).

---

### 4. Globais / Estruturas (Offsets)
| Endereço | Nome Genérico | Tamanho (inf.) | Descrição Provável |
| :--- | :--- | :--- | :--- |
| `0x100FA948` | `g_EfeitoPool_Head` / `g_ContadorAtivos` | 4 bytes (int) | Início da lista/pool ou contador principal. Zera primeiro (base). |
| `0x100FA94C` | `g_EfeitoPool_Tail` / `g_ProximoIndiceLivre` | 4 bytes (int) | Fim da lista ou índice de alocação. Offset +4 em relação à base. |
| `0x100FA950` | `g_EfeitoPool_Count` / `g_FlagsSistema` | 4 bytes (int) | Contador de elementos ativos ou flags de estado. Offset +8 em relação à base. |

*   **Observação:** Os três endereços formam um bloco contíguo de 12 bytes (`0x100FA948` a `0x100FA953`), fortemente sugerindo uma **estrutura de controle de pool/lista ligada** (Head, Tail, Count) ou vetor de estado (Índice, Capacidade, Tamanho).

---

### 5. Chamadas Importantes
**Nenhuma.** Função *leaf* (apenas escrita em memória global).

---

### 6. Pseudocódigo Limpo

```c
// Inicializa/Reseta o gerenciador de efeitos visuais (partículas, decals, etc.)
// Retorna: TRUE (1) se bem-sucedido.
int InicializarSistemaEfeitos(void)
{
    // Zera estrutura de controle do pool (Head, Tail, Count) - (inferência de layout)
    g_Pool_Efeitos.Head       = 0; // 0x100FA948
    g_Pool_Efeitos.Tail       = 0; // 0x100FA94C
    g_Pool_Efeitos.Count      = 0; // 0x100FA950

    return TRUE;
}

// Definição da estrutura inferida (12 bytes em 0x100FA948)
struct PoolEfeitos_t {
    int Head;   // 0x00 - Índice/Ponteiro do primeiro elemento ativo
    int Tail;   // 0x04 - Índice/Ponteiro do último elemento ou próximo livre
    int Count;  // 0x08 - Quantidade de elementos ativos no pool
} g_Pool_Efeitos; // Endereço base: 0x100FA948
```