# Relatório de Análise: `FUN_1001dbd9`

## 1. Informações Gerais
*   **Endereço:** `0x1001DBD9`
*   **Convenção de Chamada:** `__cdecl` (limpeza de stack pelo chamador, `EBP` usado como frame pointer).
*   **Parâmetros:** Nenhum detectado (assinatura `void`).
*   **Retorno:** `void`.
*   **Nome Provável:** `CreateFormattedEntity` ou `LoadEntityFromTemplate` (inferência). A função aloca um bloco de 0x18 bytes, formata uma string em um buffer local e passa esse buffer para uma rotina de inicialização do objeto alocado.

---

## 2. Análise Passo a Passo

1.  **`FUN_1007622c()`**: Chamada de inicialização/verificação de sistema (possivelmente runtime Blitz3D ou gerenciamento de memória/erro).
2.  **`FUN_10078dc7(unaff_EBP - 0x10)`**: Inicializa uma estrutura temporária (provavelmente `std::string` ou `BBString` customizado) no offset `-0x10` do frame.
3.  **`uVar1 = FUN_10078c67(unaff_EBP - 0x10)`**: Obtém um ponteiro/referência para o buffer interno da string inicializada no passo anterior. Retorna em `uVar1`.
4.  **`FUN_100783b5(unaff_EBP - 0x114, 0x100, s__d__b__Y_100e2474, uVar1)`**:
    *   Formata uma string no buffer local `unaff_EBP - 0x114` (tamanho 0x100 bytes).
    *   **String de Formato:** `s__d__b__Y_100e2474` ("%d_%b_%Y" - inferência baseada no padrão de data).
    *   Argumento variável: `uVar1` (resultado do passo 3).
5.  **`iVar2 = FUN_10003eea(0x18)`**: Aloca **24 bytes (0x18)** de memória (heap). Provavelmente `new Entity` ou `malloc(sizeof(Entity))`.
6.  **`*(int *)(unaff_EBP - 0x14) = iVar2`**: Salva o ponteiro do objeto alocado na variável local `var_14`.
7.  **`*(undefined4 *)(unaff_EBP - 4) = 0`**: Define *state* do escopo de exceção/SEH para `0` (início de bloco `try` / construção do objeto).
8.  **Bloco Condicional `if (iVar2 != 0)`**:
    *   **`FUN_10003fd6(unaff_EBP - 0x114)`**: Chama construtor/inicializador no objeto alocado (`iVar2`/`this` implícito via `ECX` ou stack), passando o buffer formatado (`var_114`) como argumento.
9.  **`ExceptionList = *(void **)(unaff_EBP - 0xC)`**: Epílogo padrão de SEH (`__except_handler3`): restaura a lista de exceções da thread (FS:[0]).
10. **Retorno**: Função termina sem retornar valor explícito (o ponteiro do objeto fica em `var_14`/EAX, mas não é propagado como retorno formal no protótipo `void`).

---

## 3. Globais, Estruturas e Offsets

| Offset (EBP) | Tamanho | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `-0x114` | `0x100` (256) | `char[]` | Buffer de string formatada (ex: data formatada). |
| `-0x14` | `4` | `void*` | Ponteiro para o objeto alocado (`Entity*`). |
| `-0x10` | `?` | `BBString*` | Objeto string temporário (Blitz3D string object). |
| `-0xC` | `4` | `EXCEPTION_REGISTRATION*` | Ponteiro para registro SEH anterior (padrão prolog/epilog MSVC). |
| `-0x4` | `4` | `int` | *Scope state* SEH (0 = dentro do bloco `try`/construção). |

**Globais/Endereços Fixos:**
*   **`0x100E2474`**: String de formato `"%d_%b_%Y"` (inferência: dia_mês_ano).
*   **`ExceptionList` (FS:[0])**: Head da lista de exceções da thread (escrita no epílogo).

---

## 4. Chamadas Importantes (Importadas/Outras Funções)

| Endereço | Nome Provável / Descrição | Convenção / Notas |
| :--- | :--- | :--- |
| `FUN_1007622c` | `Runtime_CheckInit` / `BBSystem_Init` | Sem args. Inicialização global. |
| `FUN_10078dc7` | `BBString_Construct` / `std::string::string` | `this` em `EBP-0x10`. Constrói string vazia/temp. |
| `FUN_10078c67` | `BBString_GetBuffer` / `c_str` | `this` em `EBP-0x10`. Ret `char*` em `EAX`. |
| `FUN_100783b5` | `BBString_Format` / `vsprintf_s` | `dest, size, fmt, args...`. Formata data no buffer `EBP-0x114`. |
| `FUN_10003eea` | `operator new` / `BB_Malloc` | Arg: `size_t` (0x18). Ret: `void*` em `EAX`. |
| `FUN_10003fd6` | `Entity_Constructor` / `InitEntity` | `this` (implícito `ECX` ou stack `EBP-0x14`), `char* formattedStr`. Inicializa entidade com a string. |

---

## 5. Pseudocódigo Limpo (C-style)

```c
// Inferência: Tipos e nomes baseados no uso padrão Blitz3D/BB3D
typedef struct BBString BBString; // Estrutura opaca de string do Blitz
typedef struct Entity Entity;     // Estrutura da entidade (24 bytes)

// Protótipos das funções auxiliares (inferência)
void        Runtime_Init(void);
void        BBString_Construct(BBString* this);
const char* BBString_GetBuffer(BBString* this);
void        BBString_Format(char* dest, int size, const char* fmt, ...);
void*       BB_Malloc(size_t size);           // FUN_10003eea
void        Entity_Construct(Entity* this, const char* formattedName); // FUN_10003fd6

// String de formato global @ 0x100E2474
extern const char g_DateFormat[]; // "%d_%b_%Y"

void CreateFormattedEntity(void)
{
    BBString tempStr;        // EBP-0x10
    char     formattedBuf[256]; // EBP-0x114
    Entity*  pEntity;           // EBP-0x14

    // 1. Inicialização do Runtime
    Runtime_Init();

    // 2. Prepara string temporária (provavelmente pega data atual do sistema)
    BBString_Construct(&tempStr);
    const char* pStrData = BBString_GetBuffer(&tempStr);

    // 3. Formata no buffer local: "DD_MMM_YYYY" (ex: "15_Jun_2024")
    BBString_Format(formattedBuf, sizeof(formattedBuf), g_DateFormat, pStrData);

    // 4. Aloca memória para a Entidade (24 bytes)
    pEntity = (Entity*)BB_Malloc(0x18);

    // 5. Bloco Try/SEH Implícito (Scope State = 0)
    if (pEntity != NULL)
    {
        // Constrói a entidade passando a string formatada
        Entity_Construct(pEntity, formattedBuf);
    }

    // 6. Limpeza SEH / Destrutor de tempStr (omitido no decompilado bruto, mas implícito no epílogo)
    // ExceptionList restaurado automaticamente.
    return; // pEntity não é retornado (possível vazamento ou registro global interno em Entity_Construct)
}
```

---

## 6. Observações Finais
*   **Vazamento de Memória (inferência):** A função aloca `pEntity` mas não a retorna nem armazena em global visível neste snippet. Provavelmente `Entity_Construct` registra a entidade em um gerenciador de cena/lista global (`g_EntityList`).
*   **String Temporária:** `tempStr` (`EBP-0x10`) parece ser usada para obter a data/hora atual (via `BBString_GetBuffer` que pode chamar `time/localtime` internamente) antes de formatar.
*   **SEH:** O código usa `__try`/`__finally` ou escopo de construtor C++ (MSVC) para garantir destrutores/limpeza se `Entity_Construct` lançar exceção. O estado `-4` = 0 indica "dentro do try".