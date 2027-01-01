## Relatório de Análise: `FUN_100bdd7b`

### 1. Nome Provável
`SetEntityTypeAndUpdate` ou `ConfigureEntityTypeAndCallVTable0` (inferência)

### 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int *` | Ponteiro para um objeto/entidade (provavelmente uma estrutura de entidade Blitz3D). O primeiro DWORD (`*param_1`) aponta para a **tabela de funções virtuais (vtable)**. |

### 3. Passo a Passo
1.  **Acesso à VTable:** Dereferencia `param_1` para obter o endereço da vtable (`*param_1`).
2.  **Escrita em Offset `0x14`:** Escreve o valor constante `0x31` (decimal 49) no offset `0x14` relativo ao ponteiro da vtable.
    *   *Nota:* Como `*param_1` é a vtable, `*param_1 + 0x14` aponta para o **5º entrada da vtable** (índice 5, já que cada entrada tem 4 bytes). Isso sugere **patch/runtime hook de uma função virtual** ou escrita em um campo de dados adjacente à vtable (inferência).
3.  **Chamada Virtual (Índice 0):** Chama a função apontada pela **primeira entrada da vtable** (`**(code **)*param_1`), passando `param_1` (ponteiro `this`) como argumento.
    *   Convenção: `thiscall` / `cdecl` com `this` explícito.
4.  **Retorno:** Finaliza a função.

### 4. Globais / Estruturas (Offsets)
| Offset | Contexto | Tamanho | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x00` | `*param_1` (VTable) | 4 bytes | Ponteiro para a tabela de métodos virtuais. |
| `+0x14` | VTable + 0x14 | 4 bytes | **Alvo da escrita** (Valor `0x31`). Correspondente ao **índice 5 da vtable** (inferência: `vtable[5]`). |
| `+0x00` | VTable[0] | 4 bytes | Ponteiro para a função chamada no final (`vtable[0]`). |

### 5. Chamadas Importantes
| Endereço / Expressão | Convenção | Descrição |
| :--- | :--- | :--- |
| `**(code **)*param_1` | `thiscall` (inferência) | Chamada ao **método virtual índice 0** (geralmente construtor, inicializador, `Update`, ou `Release` dependendo da engine). Recebe `param_1` como `this`. |

### 6. Pseudocódigo Limpo
```c
// Inferência: param_1 é ponteiro para objeto com vtable padrão (primeiro campo = vtable)
// Inferência: Escrita em vtable[5] (offset 0x14) modifica comportamento polimórfico ou flag de tipo.
// Inferência: Chamada vtable[0] executa lógica principal do objeto (ex: Init/Update).

void SetEntityTypeAndCallVTable0(Entity *this) 
{
    // 1. Modifica a 5ª entrada da vtable (offset 0x14) para 0x31 (Tipo/ID 49?)
    // ATENÇÃO: Escrita direta na VTable é atípica; pode ser campo de dados adjacente à vtable 
    // ou hook dinâmico intencional da engine BBB3D.
    *(DWORD *)(this->vtable + 0x14) = 0x31; 

    // 2. Chama o primeiro método virtual (índice 0)
    // Equivalente a: this->vtable[0](this);
    this->vtable[0](this); 
}
```

---
**Observações Finais:**
*   A escrita em `vtable + 0x14` é **altamente suspeita** em C++ padrão (vtables são geralmente `const`/read-only). Em engines Blitz3D/BlitzMax compiladas ou modded, isso pode indicar: (a) Estrutura onde dados do objeto seguem o ponteiro da vtable (layout: `vptr | data...`), tornando `vptr+0x14` um campo de dado real (ex: `entity->type`), ou (b) Hot-patching de método virtual em runtime. **Verificar layout da struct `Entity` no IDA/Ghidra para confirmar se `+0x14` é dado ou código.** (inferência forte).
*   O valor `0x31` (49) pode ser um `EntityType` enum (ex: `ENTITY_PLAYER`, `ENTITY_CAMERA`, etc.).