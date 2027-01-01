## Relatório de Análise: `FUN_1002ae8f`

### 1. Nome Provável
`CopyObjectAndInitialize` / `ClonarObjetoEInicializar` (inferência)
*Base: A função copia dados de um objeto fonte para um destino e chama rotinas de inicialização/limpeza associadas.*

---

### 2. Parâmetros (Inferidos da Pilha)
A assinatura `void` no decompilador está incorreta; a função acessa argumentos via `EBP`.

| Offset (EBP) | Tipo Provável | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x8` | `void*` / `Object*` | `pDest` | Ponteiro para o objeto de destino (onde copiar). |
| `+0xC` | `void*` / `Object*` | `pSrc` | Ponteiro para o objeto fonte (de onde copiar). |

**Convenção de Chamada:** `__cdecl` ou `__stdcall` (limpeza da pilha pelo chamador, prólogo/epílogo SEH manual).

---

### 3. Variáveis Locais (Stack Frame)

| Offset (EBP) | Tamanho | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| `-0x10` | 4 bytes | `void*` | `saved_dest` | Cópia do ponteiro `pDest` (preservação). |
| `-0xC` | 4 bytes | `EXCEPTION_REGISTRATION*` | `prev_seh` | Ponteiro para o registro SEH anterior (padrão prólogo MSVC). |
| `-0x4` | 4 bytes | `int` | `seh_cookie` | Cookie/estado do manipulador SEH (inicializado com 0). |

---

### 4. Globais e Estruturas Acessadas

| Endereço / Símbolo | Tipo | Descrição |
| :--- | :--- | :--- |
| `DAT_100d1420` | `int` / `size_t` / `flags` | Parâmetro passado para `FUN_10001e5b`. Provavelmente tamanho da estrutura, flags de tipo ou ID de classe (inferência). |
| `ExceptionList` (FS:[0]) | `EXCEPTION_REGISTRATION*` | Cabeça da lista de exceções da thread (escrita no epílogo para restaurar SEH). |

---

### 5. Chamadas Importantes

| Endereço | Nome Provável | Assinatura Inferida | Função Presumida |
| :--- | :--- | :--- | :--- |
| `FUN_1007622c` | `__SEH_prolog4` / `SetupSEH` | `void()` | Prólogo de tratamento de exceção estruturada (SEH). Configura `ExceptionList` e variáveis locais `-0xC`, `-0x4`. |
| `FUN_10001fd7` | `ResetObjectState` / `ClearObject` | `void(int flag)` | Limpa/inicializa estado interno do objeto destino. Recebe `0` como argumento. |
| `FUN_10001e5b` | `CopyMemory` / `MemCopy` / `BlitzCopy` | `void(void* src, int offset, int size_or_type)` | Copia `size_or_type` bytes de `src` (com `offset`) para o destino implícito (provavelmente `pDest` salvo em `-0x10` ou registrador). |

---

### 6. Passo a Passo (Lógica de Alto Nível)

1.  **Prólogo SEH:** Chama `FUN_1007622c` para configurar o frame de exceção (salva `ExceptionList` antigo em `[EBP-0xC]`, zera `[EBP-0x4]`).
2.  **Validação do Destino:** Carrega `pDest` (`[EBP+8]`) em `EAX` e salva em `[EBP-0x10]`. Se `pDest` for `NULL`, pula a lógica principal e vai para o epílogo.
3.  **Cópia do Primeiro Byte/DWord:** Dereferencia `pSrc` (`[EBP+0xC]`) e copia o valor apontado (primeiro membro, ex: vtable pointer ou flag) para `*pDest`.
4.  **Inicialização do Destino:** Chama `FUN_10001fd7(0)` para resetar/limpar o estado do objeto recém-criado em `pDest`.
5.  **Cópia do Corpo do Objeto:** Chama `FUN_10001e5b(pSrc, 0, DAT_100d1420)` para copiar o restante dos dados da estrutura (tamanho/tipo definido em `DAT_100d1420`) da fonte para o destino.
6.  **Epílogo SEH:** Restaura `ExceptionList` (FS:[0]) com o valor salvo em `[EBP-0xC]`.
7.  **Retorno:** `RETN`.

---

### 7. Pseudocódigo Limpo (C)

```c
// Estrutura genérica inferida para o objeto (inferência)
typedef struct {
    void* vtable_or_first_member; // Offset 0
    // ... outros membros (tamanho total = DAT_100d1420)
} GameObject;

// Globais
extern int DAT_100d1420; // Tamanho da estrutura ou ID de tipo (inferência)

// Protótipos das chamadas internas (inferência)
void __SEH_prolog4(void);                 // FUN_1007622c
void ResetObjectState(GameObject* obj, int flag); // FUN_10001fd7
void CopyObjectData(GameObject* src, int offset, int size_or_type); // FUN_10001e5b - Assume destino implícito (EAX/EDI) ou global

void CopyObjectAndInitialize(GameObject* pDest, GameObject* pSrc)
{
    // --- Prólogo SEH (FUN_1007622c) ---
    // Salva ExceptionList antigo em [EBP-0xC], zera [EBP-0x4]
    __SEH_prolog4(); 

    // Salva ponteiro destino localmente ([EBP-0x10])
    GameObject* saved_dest = pDest;

    if (pDest != NULL)
    {
        // 1. Copia o primeiro membro (geralmente ponteiro vtable ou tipo)
        *pDest = *pSrc; 

        // 2. Inicializa/Reseta estado específico do destino (flag = 0)
        ResetObjectState(pDest, 0);

        // 3. Copia o restante dos dados (memcpy customizada)
        // Nota: FUN_10001e5b provavelmente usa 'saved_dest' (em registrador ou stack) como destino implícito
        CopyObjectData(pSrc, 0, DAT_100d1420);
    }

    // --- Epílogo SEH ---
    // Restaura ExceptionList (FS:[0]) = [EBP-0xC]
    // (Implícito no epílogo da função naked/asm ou __SEH_epilog4)
    // ExceptionList = saved_exception_list; 
    return;
}
```

---

### 8. Observações Finais
*   **SEH Naked:** A função manipula `ExceptionList` diretamente e chama prólogo manual, indicando que foi compilada como `naked` ou otimizada agressivamente pelo Blitz3D (BBB3D) / MSVC antigo.
*   **Destino Implícito em `CopyObjectData`:** A chamada `FUN_10001e5b(pSrc, 0, DAT_100d1420)` **não** passa `pDest` explicitamente. Em Blitz3D/BBB3D, rotinas de cópia de memória (`MemCopy`, `CopyMemory`) frequentemente esperam o destino em `EDI` ou `EAX` (definido antes da chamada). Aqui, `pDest` estava em `EAX`/`[EBP-0x10]` antes da chamada `ResetObjectState`.
*   **`DAT_100d1420`:** Valor constante global. Se for tamanho, a cópia é `memcpy(dest, src, DAT_100d1420)`. Se for ID de tipo, a função consulta uma tabela de tamanhos interna.