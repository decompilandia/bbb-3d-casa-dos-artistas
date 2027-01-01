# Relatório de Análise: `__fassign` (Blitz3D / BBB3D)

## 1. Identificação da Função
| Item | Detalhes |
| :--- | :--- |
| **Nome Original** | `__fassign` |
| **Convenção de Chamada** | `__cdecl` |
| **Arquitetura** | x86 (32-bit) |
| **Provável Nome Semântico** | `VariantAssignFloatOrString` / `AssignVariableValue` |
| **Biblioteca/Origem** | Runtime Blitz3D (Visual Studio 2003 Release) |

---

## 2. Assinatura Reconstruída (C)

```c
// Inferência: 'argument' é um slot de variável variante (8 bytes: tipo/valor ou ponteiro).
// Inferência: 'number' é um buffer de string de entrada (fonte).
// Inferência: 'flag' determina o modo: 0 = String, !=0 = Numérico (Float/Double).
void __cdecl VariantAssignFloatOrString(int flag, BBVar* argument, char* number);
```

**Estrutura Alvo Inferida (`BBVar` - 8 bytes):**
```c
struct BBVar {
    union {
        double  float_val;   // Modo Numérico (flag != 0) - ocupa 8 bytes
        void*   str_ptr;     // Modo String (flag == 0)   - ocupa 4 bytes (primeira metade)
        struct { int type; void* data; } obj; // Possível layout genérico
    };
};
```

---

## 3. Parâmetros

| Ordem | Nome Original | Tipo Inferido | Sentido | Descrição |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `flag` | `int` | `IN` | **Seletor de Tipo**. `0` = Atribuição de String; `!= 0` = Atribuição Numérica (Float/Double). |
| 2 | `argument` | `BBVar*` | `OUT` | **Destino**. Ponteiro para slot de variável variante (8 bytes) onde o valor será escrito. |
| 3 | `number` | `char*` | `IN/OUT` | **Fonte String**. Ponteiro para buffer de string. No modo string (`flag=0`), é passado por referência para `FUN_100850ae` e pode ser alterado (ex: alocação de objeto string). |

---

## 4. Análise Passo a Passo

1.  **Verificação do Modo (`flag`)**:
    *   Testa se `flag` é diferente de zero.
    *   **Caminho Verdadeiro (Numérico)**: Executa bloco de conversão/obtenção de float.
    *   **Caminho Falso (String)**: Executa bloco de processamento de string.

2.  **Caminho Numérico (`flag != 0`)**:
    1.  Chama `FUN_10085081(&local_c)`.
        *   *Inferência*: Função interna que popula 8 bytes (dois `undefined4` / `dword`) no endereço passado. Provavelmente **converte um valor da pilha de expressão ou registrador FPU para `double` (IEEE 754)**.
    2.  Copia `local_c` (bytes 0-3) para `argument[0]`.
    3.  Copia `local_8` (bytes 4-7) para `argument[4]`.
    4.  **Resultado**: `argument` recebe um `double` de 8 bytes brutos.
    5.  Retorna.

3.  **Caminho String (`flag == 0`)**:
    1.  Chama `FUN_100850ae(&number, number)`.
        *   *Inferência*: Função de **gerenciamento de string Blitz3D** (`__bbStrConst` ou similar). Recebe o ponteiro do buffer bruto (`number`), processa (conta refs, aloca `BBString*`, copia dados) e **atualiza o ponteiro `number` para apontar para o objeto string gerenciado** (cabeçalho + dados).
    2.  Armazena o ponteiro resultante (`number`) nos primeiros 4 bytes de `argument` (`*(char**)argument = number`).
    3.  *Observação*: Os bytes 4-7 de `argument` não são explicitamente zerados aqui (podem conter lixo ou tag de tipo pré-existente), mas o runtime Blitz3D geralmente usa o ponteiro não-nulo na primeira palavra como indicador de string.
    4.  Retorna.

---

## 5. Globais, Estruturas e Offsets

| Endereço / Símbolo | Tipo | Descrição / Uso |
| :--- | :--- | :--- |
| `FUN_10085081` | `void (*)(uint64_t* out)` | **(Inferência)** `GetFloatResult` / `PopFloatToMem`. Converte valor interno (FPU stack ou registrador) para `double` em memória. |
| `FUN_100850ae` | `void (*)(char** out_ptr, char* in_str)` | **(Inferência)** `CreateManagedString` / `__bbStrFromCStr`. Converte `char*` C-style para objeto `BBString*` gerenciado pelo GC/RefCount do Blitz3D. Atualiza `out_ptr`. |
| `local_c` / `local_8` | `uint32_t` (stack) | Buffer temporário de 8 bytes (`double`) no stack frame da função atual. Offset `EBP-0xC` e `EBP-0x8`. |
| `argument` + 0x0 | `uint32_t` / `void*` | Offset 0: Parte baixa do double **OU** Ponteiro para `BBString`. |
| `argument` + 0x4 | `uint32_t` | Offset 4: Parte alta do double **OU** (Provavelmente Tag de Tipo / Contador Ref / Lixo). |

---

## 6. Chamadas Importantes (Call Graph)

```mermaid
graph TD
    __fassign -->|flag != 0| FUN_10085081[FUN_10085081<br/>(Float to Double Mem)]
    __fassign -->|flag == 0| FUN_100850ae[FUN_100850ae<br/>(Raw Str to BBString*)]
```

*   **`FUN_10085081`**: Crítico para o caminho numérico. Provavelmente lê `ST(0)` da FPU ou um registrador global de resultado de expressão.
*   **`FUN_100850ae`**: Crítico para o caminho string. Implementa a semântica de strings do Blitz3D (Copy-on-Write, RefCount, GC).

---

## 7. Pseudocódigo Limpo (C Anotado)

```c
// Tipos inferidos para clareza
typedef struct BBString BBString; // Opaco, gerenciado pelo runtime
typedef union BBVarValue {
    double  f64;      // Modo Numérico
    BBString* str;    // Modo String (apenas 4 bytes usados no pointer)
    void*   raw_ptr;
} BBVarValue;

typedef struct BBVar {
    BBVarValue value; // 8 bytes totais
} BBVar;

// Protótipos das internas (Endereços fixos do runtime)
void __cdecl RT_GetFloatResult(double* out_double);          // 0x10085081
void __cdecl RT_CreateManagedString(BBString** out_str, const char* c_str); // 0x100850AE

/**
 * Atribui valor a uma variável variante (Slot de 8 bytes).
 * Usado pelo compilador Blitz3D para implementar 'Var = <expr>' onde <expr> pode ser float ou string.
 *
 * @param is_numeric  Flag de tipo (0=String, 1=Numérico). Provém da análise semântica do compilador.
 * @param dest_var    Ponteiro para o slot da variável destino (l-value).
 * @param src_str     Buffer de string fonte (apenas usado se is_numeric==0).
 */
void __cdecl VariantAssignFloatOrString(int is_numeric, BBVar* dest_var, char* src_str)
{
    if (is_numeric != 0)
    {
        // --- CAMINHO NUMÉRICO (FLOAT/DOUBLE) ---
        // Obtém o resultado da expressão float (vindo da FPU ou registrador temporário)
        // e armazena como double (8 bytes) no slot da variável.
        double float_result;
        RT_GetFloatResult(&float_result);          // FUN_10085081(&local_c)
        
        // Cópia bruta de 8 bytes (equivalente a *(double*)dest_var = float_result)
        dest_var->value.f64 = float_result;        // *(uint32_t*)dest = local_c; *(uint32_t*)(dest+4) = local_8;
        return;
    }

    // --- CAMINHO STRING ---
    // Converte string C (char*) para objeto BBString gerenciado (ref-counted/GC).
    // A função interna atualiza 'src_str' para apontar para o novo objeto BBString*.
    BBString* managed_str = (BBString*)src_str;    // Cast inicial para satisfazer protótipo
    RT_CreateManagedString(&managed_str, src_str); // FUN_100850ae(&number, number)
    
    // Armazena apenas o ponteiro (4 bytes) no slot da variável.
    // O runtime Blitz3D identifica strings por ponteiro não-nulo na primeira palavra do variant.
    dest_var->value.str = managed_str;             // *(char**)argument = number;
    
    // Nota: Os 4 bytes superiores (dest_var->value.f64 high part) não são zerados explicitamente.
    // Assumimos que o runtime lida com isso via tag de tipo separada ou convenção de ponteiro alinhado.
}
```

---

## 8. Observações Finais & Inferências Críticas

1.  **Nome `__fassign`**: Provavelmente **"Float Assign"** ou **"Fast Assign"**. O nome engana pois lida com strings também; pode ser a rotina genérica de atribuição de *expressão* (RHS) para *variável* (LHS) onde o compilador sabe o tipo estático da expressão.
2.  **Layout `BBVar`**: A escrita de 8 bytes no modo float e 4 bytes no modo string confirma o layout de **Variant de 8 bytes** típico do Blitz3D (compatível com `double` ou ponteiro + tag).
3.  **`FUN_100850ae` (String)**: A passagem de `&number` (ponteiro para ponteiro) é a assinatura clássica de **factory de string** do Blitz3D (`__bbStrConst`, `__bbStrLoad`, etc.), que resolve literais ou buffers temporários para objetos heap gerenciados.
4.  **Ausência de Limpeza (String)**: O modo string não zera a metade superior do `double`. Isso implica que:
    *   Ou a variável já foi zerada anteriormente (`VarClear`).
    *   Ou o GC/TypeSystem usa uma **tabela de tipos separada** (não inline no variant).
    *   Ou ponteiros `BBString*` têm alinhamento/bit-tag que os distingue de `double` NaN-boxing (menos provável em VS2003 x86).
5.  **Contexto de Jogo (BBB3D/Casa dos Artistas)**: Esta função é parte do **VM/Runtime core**, chamada massivamente por bytecode compilado (`*.bbc` ou exe standalone) sempre que há atribuição `a = 1.5` ou `a$ = "texto"`.