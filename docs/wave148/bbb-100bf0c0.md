## Relatório de Análise: `FUN_100bf0c0`

### 1. Nome Provável
`ProcessarEntidadeERegistrarDebug` (inferência)  
*Racional: A função invoca um método de atualização/processamento no objeto principal (`param_1`), chama rotinas internas de sistema/gráficos, obtém uma representação em string/buffer de um objeto associado ao endereço de retorno (`unaff_retaddr`) e passa tudo para uma função de formatação/saída (`FUN_100cad43`) com strings globais.*

---

### 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` | Ponteiro para objeto principal (provavelmente uma entidade/ator do jogo). Usado para chamada virtual no offset `+8`. |

> **Nota:** `unaff_retaddr` é um artefato do Ghidra representando o endereço de retorno (registrador `EIP`/`RIP` no x86). Seu uso como `this` (`*unaff_retaddr`) sugere convenção de chamada incomum ou registro de objeto em registrador volátil (inferência).

---

### 3. Variáveis Locais / Stack Frame
| Offset (relativo) | Nome Ghidra | Tamanho | Descrição |
| :--- | :--- | :--- | :--- |
| `-0xD0` | `auStack_d0` | `192` bytes (`0xC0`) | Buffer temporário (provavelmente para string formatada ou dados serializados). |
| `-0x10` | `uStack_10` | `4` bytes | Armazena endereço de instrução `0x100bf0d1` (marcador de fluxo/SEH). |
| `-0xC` | `piStack_c` | `4` bytes | Usado como slot temporário para endereços de código (`0x100bf0cb`, `param_1`, `0x100bf0da`). Padrão de frame de exceção (SEH) ou debug. |

---

### 4. Globais / Estruturas Acessadas
| Endereço | Símbolo Ghidra | Uso Contexto |
| :--- | :--- | :--- |
| `0x100e4e88` | `DAT_100e4e88` | Passado como 1º arg para `FUN_100cad43` (provavelmente string de formato ou label). |
| `0x100f8420` | `DAT_100f8420` | Passado como 2º arg para `FUN_100cad43` (provavelmente string de contexto ou nome de arquivo). |
| `*param_1 + 8` | VTable Offset `+8` | 3º método virtual do objeto `param_1` (índice 2). |
| `*unaff_retaddr + 0xC` | VTable Offset `+0xC` | 4º método virtual do objeto no endereço de retorno (índice 3). Recebe buffer `auStack_d0`. |

---

### 5. Chamadas Importantes (Resolvidas)
| Endereço | Nome / Assinatura Inferida | Argumentos | Observação |
| :--- | :--- | :--- | :--- |
| `*(param_1[0] + 8)` | `Objeto::MetodoOffset8()` | `this=param_1` | Virtual call. Possível `Update()`, `Process()`, ou `PreRender()`. |
| `FUN_100bf21c` | `SubRotina_100bf21c()` | *(nenhum)* | Rotina local próxima. Pode ser setup de estado/render. |
| `FUN_1007b32e` | `SistemaGraficos_Ou_Rede_Tick()` | *(nenhum)* | Endereço distante. Motor gráfico, áudio ou rede. |
| `*(unaff_retaddr[0] + 0xC)` | `ObjetoContexto::PreencherBuffer(this, buffer)` | `this=unaff_retaddr`, `buf=auStack_d0` | Virtual call. Preenche `auStack_d0` (192 bytes). Provável `ToString`, `GetDebugInfo`, `Serialize`. |
| `FUN_100cad43` | `LogFormatado_Ou_Print(fmt, ctx, buf)` | `fmt=&DAT_100e4e88`, `ctx=&DAT_100f8420`, `buf=auStack_d0` | Função de saída final (console, arquivo, HUD). |

---

### 6. Passo a Passo (Fluxo Lógico)
1.  **Guarda marcador de fluxo** (`0x100bf0cb`) em `piStack_c` (setup de frame/SEH).
2.  **Chama método virtual `[param_1 + 8]`** → Processa/Atualiza entidade principal.
3.  **Atualiza `piStack_c` com `param_1`** (rastreamento de objeto ativo).
4.  **Guarda marcador** `0x100bf0d1` em `uStack_10`.
5.  **Chama `FUN_100bf21c`** → Rotina auxiliar local (setup de cena/estado).
6.  **Chama `FUN_1007b32e`** → Tick de sistema global (gráficos/input/rede).
7.  **Guarda marcador** `0x100bf0da` em `piStack_c`.
8.  **Chama método virtual `[unaff_retaddr + 0xC]`** passando buffer local `auStack_d0` → Obtém representação textual/dados do objeto "contexto" (caller/owner).
9.  **Chama `FUN_100cad43`** com duas strings globais (`DAT_100e4e88`, `DAT_100f8420`) e o buffer preenchido → Emite log/debug/hud.
10. **Retorna** (`void`).

---

### 7. Pseudocódigo Limpo (Estilo C)

```c
// Definições de tipos inferidas (inferência)
typedef struct ObjetoBase ObjetoBase;
typedef void (*VFunc_Void)(ObjetoBase*);
typedef void (*VFunc_FillBuffer)(ObjetoBase*, char* buffer); // buffer size 192

// Globals (endereços originais mantidos)
extern char DAT_100e4e88[]; // Formato / Label
extern char DAT_100f8420[]; // Contexto / Arquivo

// Forward declarations
void FUN_100bf21c(void);
void FUN_1007b32e(void);
void FUN_100cad43(const char* fmt, const char* ctx, const char* buffer);

void ProcessarEntidadeERegistrarDebug(ObjetoBase* entidade)
{
    // 1. Virtual Call: Offset +8 (3º método) - Processamento da entidade
    //    Assinatura: void (ObjetoBase*)
    ((VFunc_Void)entidade->vtable[2])(entidade); // *(entidade + 8)

    // 2. Rotinas de sistema/engine
    FUN_100bf21c();   // Local helper
    FUN_1007b32e();   // Engine tick (gráficos/áudio/rede)

    // 3. Obter info de debug do objeto "caller/contexto"
    //    'unaff_retaddr' age como ponteiro 'this' de um objeto associado ao caller (inferência forte)
    ObjetoBase* objContexto = (ObjetoBase*)GET_RETURN_ADDRESS_REGISTER(); // unaff_retaddr
    
    char bufferDebug[192]; // auStack_d0
    
    // Virtual Call: Offset +0xC (4º método) - Preenche buffer
    // Assinatura: void (ObjetoBase*, char* buffer)
    ((VFunc_FillBuffer)objContexto->vtable[3])(objContexto, bufferDebug); // *(objContexto + 0xC)

    // 4. Saída formatada (Log / Console / HUD)
    FUN_100cad43(DAT_100e4e88, DAT_100f8420, bufferDebug);
}
```

---

### 8. Observações Finais & Inferências
*   **Convenção `unaff_retaddr`:** O uso do endereço de retorno como `this` pointer é atípico. Indica que a função pode ser um **thunk**, **hook**, ou callback registrada onde o motor passa o objeto contexto em registrador (ex: `ECX` no `fastcall`/`thiscall` x86) e o Ghidra falhou em rastrear a proveniência, rotulando como `unaff_retaddr`. (Inferência)
*   **Tamanho do Buffer (192 bytes):** Sugere formatação de strings curtas (nomes de entidade, coordenadas, estado).
*   **`FUN_100cad43`:** Assinatura `(fmt, ctx, buf)` lembra `printf`/`fprintf` ou `bbPrint` do Blitz3D. `DAT_100e4e88` provavelmente contém `"%s: %s"` ou similar.
*   **SEH / Debug Markers:** Escrita de endereços de código (`0x100bf0cb`, etc.) em `piStack_c`/`uStack_10` é padrão de **Structured Exception Handling (SEH)** prolog/epilog ou instrumentação de profiler/debug do compilador Blitz3D (BBB3D).