## Relatório de Análise: `FUN_100a82ce`

### 1. Informações Gerais
| Atributo | Detalhe |
| :--- | :--- |
| **Endereço** | `0x100a82ce` |
| **Convenção de Chamada** | `__cdecl` (padrão Blitz3D/BBB3D x86) |
| **Nome Provável** | `EntityApplyForce` ou `Physics_AddForceToEntity` **(inferência)** |
| **Tipo de Retorno** | `void` |

---

### 2. Parâmetros
| Registro/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `[esp+4]` | `Entity*` / `int` | `entity` | Handle/ponteiro da entidade alvo (provavelmente um `TEntity` ou `TBody` do motor de física). |
| `[esp+8]` | `Vector3*` / `float*` | `forceVec` | Ponteiro para uma estrutura de 3 floats (x, y, z) representando o vetor de força/impulso. |

> **Nota:** O segundo parâmetro é passado por referência (`&param_2`) para `FUN_100a8304`, sugerindo fortemente que é uma struct `Vector3` (12 bytes) alocada no stack do chamador.

---

### 3. Análise Passo a Passo
1.  **Reserva de Stack:** Aloca 12 bytes (`local_10`) no stack frame. Tamanho compatível com `Vector3` (3x `float`).
2.  **Construção de Vetor Local (`FUN_100a8304`):**
    *   Chama `FUN_100a8304(local_10, &param_2, param_2, 0, 0, 0, 0)`.
    *   **Comportamento Provável:** Copia o vetor de força passado em `param_2` para o buffer local `local_10`. Os zeros finais sugerem inicialização de componentes extras (ex: `w=0` para vetor direcional, ou padding) ou chamada genérica de "SetVector".
3.  **Aplicação na Entidade (`FUN_100a828b`):**
    *   Chama `FUN_100a828b(local_10, param_1)`.
    *   Passa o vetor local (força) e o handle da entidade (`param_1`).
    *   **Comportamento Provável:** Adiciona a força/impulso ao corpo físico (`RigidBody`) da entidade.
4.  **Retorno:** Limpa stack e retorna.

---

### 4. Globais, Estruturas e Offsets
Nenhum acesso a globais diretos identificado nesta função. Acesso indireto via `param_1` (entidade).

**Estrutura Inferida: `Vector3` (12 bytes)**
| Offset | Tipo | Campo |
| :--- | :--- | :--- |
| `+0x0` | `float` | `x` |
| `+0x4` | `float` | `y` |
| `+0x8` | `float` | `z` |

**Estrutura Relacionada: `TEntity` / `TBody` (Opaca)**
*   `param_1` é passado opaco para `FUN_100a828b`. Provavelmente aponta para uma estrutura que contém ponteiro para corpo físico (Newton/ODE/Bullet wrapper do BBB3D).

---

### 5. Chamadas Importantes (Callees)
| Endereço | Nome Sugerido | Assinatura Inferida | Papel |
| :--- | :--- | :--- | :--- |
| `0x100a8304` | `Vector3_Copy` / `Math_Vec3Set` | `void (Vector3* dst, Vector3* src, ...)` | Copia/Inicializa vetor local a partir do parâmetro. |
| `0x100a828b` | `Body_AddForce` / `Entity_AddForceInternal` | `void (Vector3* force, Entity* entity)` | Aplica a força no motor de física da entidade. |

---

### 6. Pseudocódigo Limpo (C)

```c
// Tipos inferidos
typedef struct { float x, y, z; } Vector3;
typedef void* EntityHandle; // Handle opaco do Blitz3D (TEntity)

// Protótipos das chamadas internas (inferência)
void Vector3_Copy(Vector3* dst, const Vector3* src); // FUN_100a8304 simplificado
void Body_AddForce(EntityHandle entity, const Vector3* force); // FUN_100a828b

/**
 * Aplica um vetor de força instantâneo a uma entidade física.
 * 
 * @param entity   Handle da entidade (corpo rígido).
 * @param forceVec Ponteiro para vetor força (x, y, z) no stack do chamador.
 */
void Entity_ApplyForce(EntityHandle entity, const Vector3* forceVec)
{
    Vector3 localForce; // local_10 [12 bytes]

    // 1. Copia vetor de entrada para variável local (garante alinhamento/vida útil)
    // FUN_100a8304(&localForce, &forceVec, forceVec, 0,0,0,0);
    Vector3_Copy(&localForce, forceVec); 

    // 2. Delega para rotina interna do motor de física
    // FUN_100a828b(&localForce, entity);
    Body_AddForce(entity, &localForce);
}
```

---

### 7. Observações Finais
*   **Padrão Blitz3D/BBB3D:** Uso de buffer local (`local_10`) para `Vector3` é padrão para passar structs por valor para rotinas internas que esperam ponteiros alinhados no stack.
*   **FUN_100a8304:** A assinatura completa com 7 argumentos (`dst, &src, src, 0,0,0,0`) sugere uma função genérica de matemática vetorial (`Vec3Set` ou `Vec3Assign`) que aceita parâmetros escalares opcionais (x,y,z,w), mas aqui é usada apenas para cópia de struct.
*   **FUN_100a828b:** Provavelmente valida se `entity` possui corpo físico ativo antes de chamar `BodyAddForce` do wrapper de física (Newton/ODE).