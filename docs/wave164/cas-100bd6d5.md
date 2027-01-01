## Relatório de Análise: `FUN_100bd6d5`

### 1. Nome Provável
`Entity_SetPhysicsState` ou `Physics_ConfigureEntity` (inferência)
*Baseado na manipulação de flags (bit 0x40) e ponteiros de dados (offsets 0xE0, 0xE8) típicos de estruturas de entidade/física em engines Blitz3D.*

---

### 2. Parâmetros
| Registro/Stack | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` (ptr) | `entityPtr` | Ponteiro para a estrutura da entidade/objeto (validação de existência). |
| `param_2` | `int` (ptr) | `physicsDataPtr` | Ponteiro para a subestrutura de dados de física/colisão (alvo das escritas). |
| `param_3` | `undefined1` (byte) | `physicsFlags` | Byte de flags/configuração de física (escrito em `+0xDC`). |
| `param_4` | `undefined8` (ptr/float64) | `physicsParam1` | Ponteiro ou valor de 64 bits (escrito em `+0xE0`). |
| `param_5` | `undefined8` (ptr/float64) | `physicsParam2` | Ponteiro ou valor de 64 bits (escrito em `+0xE8`). |

*Convenção de chamada: `__cdecl` / `__stdcall` (comum em BBB3D), 5 argumentos.*

---

### 3. Passo a Passo
1.  **Validação de Ponteiros**: Verifica se `param_1` (entidade) e `param_2` (dados de física) **não são nulos**.
2.  **Set Flag de Física**: Realiza `OR` bit a bit no byte no offset `+0x9` de `physicsDataPtr` com `0x40` (bit 6). Indica ativação de estado específico (ex: "HasPhysics", "Collidable", "Dynamic").
3.  **Armazenar Parâmetro 1**: Escreve `param_4` (8 bytes) no offset `+0xE0` de `physicsDataPtr`.
4.  **Armazenar Flag Byte**: Escreve `param_3` (1 byte) no offset `+0xDC` de `physicsDataPtr`.
5.  **Armazenar Parâmetro 2**: Escreve `param_5` (8 bytes) no offset `+0xE8` de `physicsDataPtr`.
6.  **Retorno**: `void`.

---

### 4. Globais / Estruturas (Offsets)
*Nenhuma variável global acessada diretamente. Acessos relativos a `param_2` (Estrutura `PhysicsData` inferida).*

| Offset | Tamanho | Tipo | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `+0x09` | 1 Byte | `uint8_t` | **Flags Gerais**. Bit `0x40` setado aqui. |
| `+0xDC` | 1 Byte | `uint8_t` | **Config/Flag Específica**. Recebe `param_3`. |
| `+0xE0` | 8 Bytes | `uint64_t` / `void*` / `double` | **Dado Físico Primário**. Recebe `param_4`. |
| `+0xE8` | 8 Bytes | `uint64_t` / `void*` / `double` | **Dado Físico Secundário**. Recebe `param_5`. |

*Nota: Offsets altos (`0xDC`, `0xE0`, `0xE8`) sugerem struct grande (~232+ bytes), típica de `TEntity` estendido ou `TPhysicsBody` customizado no BBB3D.*

---

### 5. Chamadas Importantes
*Nenhuma chamada de função externa (`CALL`) identificada no corpo da função. Operação puramente de escrita de memória (inline).*

---

### 6. Pseudocódigo Limpo

```c
// Estrutura inferida para o bloco de dados de física (param_2)
struct PhysicsData {
    // ... 0x00 - 0x08 desconhecido ...
    uint8_t  flags_general;       // +0x09
    // ... 0x0A - 0xDB desconhecido ...
    uint8_t  physics_config_byte; // +0xDC
    uint64_t physics_ptr_or_val_1; // +0xE0
    uint64_t physics_ptr_or_val_2; // +0xE8
    // ...
};

// Função original: FUN_100bd6d5
void Entity_SetupPhysics(Entity* entity, PhysicsData* physData, uint8_t configByte, uint64_t paramA, uint64_t paramB)
{
    // Validação de segurança padrão BBB3D
    if (entity != NULL && physData != NULL) 
    {
        // Ativa bit 0x40 (bit 6) nas flags gerais da física
        // (inferência: marca entidade como 'ativa na simulação' ou 'possui corpo rígido')
        physData->flags_general |= 0x40;

        // Armazena parâmetros de configuração (ponteiros para shapes, massas, ou matrizes)
        physData->physics_ptr_or_val_1 = paramA; // Offset +0xE0
        physData->physics_config_byte  = configByte; // Offset +0xDC
        physData->physics_ptr_or_val_2 = paramB; // Offset +0xE8
    }
}
```