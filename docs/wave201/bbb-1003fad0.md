## Relatório de Análise: `FUN_1003fad0` (Construtor de Objeto)

### 1. Nome Provável
**`Object_Create`** ou **`CGameObject::CGameObject`** (Construtor de classe base de entidade/objeto do jogo)  
*(inferência: padrão de alocação + inicialização de campos com parâmetros; tamanho 0x1c bytes típico de objeto Blitz3D com vtable ou campos de estado)*

---

### 2. Parâmetros
| Ordem | Tipo (original) | Nome Sugerido | Significado Provável |
|-------|-----------------|---------------|----------------------|
| 1     | `undefined4` (int/ptr) | `param_1` / `typeId` | Identificador de tipo, mesh, ou ponteiro para template de entidade |
| 2     | `undefined4` (int/ptr) | `param_2` / `initData` | Dados de inicialização (posição, flags, ponteiro para próximo, etc.) |

*(inferência: convenção `thiscall`/`cdecl` x86; parâmetros passados via stack/registradores e armazenados em offsets fixos)*

---

### 3. Passo a Passo
1. **Alocação de memória**  
   Chama `operator_new(0x1c)` → reserva **28 bytes** (0x1C) no heap para a instância.
2. **Inicialização do campo +0x4**  
   Armazena `param_1` em `*(int*)(this + 4)`.  
   → Provavelmente: **ID do tipo / ponteiro para vtable secundário / handle de mesh**.
3. **Inicialização do campo +0x18**  
   Armazena `param_2` em `*(int*)(this + 0x18)`.  
   → Provavelmente: **dados de spawn / flags / ponteiro para lista encadeada / user-data**.
4. **Retorno implícito**  
   Embora a assinatura Ghidra mostre `void`, construtores C++ retornam `this` em `EAX`.  
   O ponteiro alocado (`pvVar1`) fica em `EAX` ao final.

---

### 4. Globais / Estruturas (Offsets)
| Offset (hex) | Tamanho | Nome Sugerido | Observação |
|--------------|---------|---------------|------------|
| `+0x00`      | 4 bytes | `vfptr` / `vtable` | *(inferência)* Ponteiro para tabela virtual — **não escrito aqui**, deve ser preenchido pelo chamador ou por `operator_new` se houver placement-new com vtable estática. |
| `+0x04`      | 4 bytes | `m_typeId` / `m_templatePtr` | Recebe `param_1`. |
| `+0x08` .. `+0x14` | 12 bytes | *(campos não inicializados)* | Provavelmente: posição (x,y,z), rotação, escala, flags, ponteiros de lista, etc. Zerados ou preenchidos depois. |
| `+0x18`      | 4 bytes | `m_userData` / `m_spawnInfo` / `m_next` | Recebe `param_2`. |
| `+0x1C`      | — | **Fim da estrutura** | Tamanho total = 0x1C (28 bytes). |

> **Nota:** Offsets `+0x08` a `+0x14` não são tocados nesta função — ficam com lixo de heap até outra rotina (ex.: `Object_Init` / `Entity_SetPosition`) preenchê-los.

---

### 5. Chamadas Importantes
| Endereço / Função | Tipo | Descrição |
|-------------------|------|-----------|
| `operator_new(0x1c)` | **CRT / C++ Runtime** | Alocador global (`new`). Em Blitz3D costuma redirecionar para allocator customizado do engine. |
| *(nenhuma outra chamada direta)* | — | Função “leaf” — apenas aloca e seta dois campos. |

---

### 6. Pseudocódigo Limpo (C++11 style)

```cpp
// Tamanho confirmado: 0x1C (28 bytes)
struct GameObject        // (inferência: nome da struct)
{
    void*   vfptr;       // +0x00  — vtable (não setado aqui)
    int     m_typeId;    // +0x04  — param_1
    // 12 bytes gap (+0x08 .. +0x14) — pos, rot, flags, links, etc.
    int     m_userData;  // +0x18  — param_2
};                       // +0x1C  — fim

// Construtor "raw" chamado pelo engine ao criar entidade
GameObject* __cdecl Object_Create(int typeId, int userData)
{
    // 1. Aloca bloco bruto
    GameObject* obj = static_cast<GameObject*>(operator new(0x1Cu));

    // 2. Inicializa campos conhecidos
    obj->m_typeId   = typeId;   // offset +0x4
    obj->m_userData = userData; // offset +0x18

    // 3. Demais campos ficam indefinidos — engine deve chamar Init() depois
    return obj;                 // (inferência: retorna em EAX embora Ghidra mostre void)
}
```

---

### 7. Observações Finais
- **Padrão Blitz3D**: Objetos costumam ter vtable em `+0x00`; esta função **não escreve** o vtable — ou o `operator_new` faz *placement-new* com vtable estática, ou o chamador corrige depois.  
- **Campos “gap”**: 12 bytes entre `+0x04` e `+0x18` sugerem `Vec3 position` (3×float = 12 bytes) ou `int flags + dois ponteiros`.  
- **Uso típico**:  
  ```cpp
  GameObject* ent = Object_Create(MESH_PLAYER, 0);
  Entity_Init(ent, x, y, z);   // preenche gap +0x08..+0x14
  List_Add(&g_entityList, ent); // usa m_userData como 'next' se for lista
  ```