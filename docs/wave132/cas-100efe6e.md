# Relatório de Análise: `FUN_100efe6e`

## 1. Informações Gerais
*   **Endereço:** `0x100efe6e`
*   **Convenção de Chamada:** Provavelmente `__thiscall` (ECX/primeiro argumento = `this`) ou `__cdecl` com ponteiro explícito.
*   **Nome Provável:** `Entity_ClearState` / `Object_Reset` / `InitEntityMembers` (inferência)
*   **Retorno:** `int` (sempre retorna `0`)

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` (ptr) | Ponteiro para a estrutura do objeto/entidade (`this`). |

## 3. Análise Passo a Passo
A função zera uma série de campos (offsets) dentro da estrutura apontada por `param_1`. Não há chamadas externas, loops ou lógica condicional. É uma rotina de inicialização ou reset de estado.

1.  Define offset `0x154` como `-1` (`0xFFFFFFFF`). Provavelmente um **ID inválido**, **índice de array não inicializado** ou **handle nulo** (inferência).
2.  Zera offsets `0x158`, `0x160` (possivelmente contadores, timers, flags ou ponteiros).
3.  Zera offsets `0x8`, `0xC` (início da estrutura, possivelmente ponteiros para próximo/anterior em lista ligada, ou vtable/base).
4.  Zera offsets `0x1C`, `0x20`, `0x24` (bloco de 3 DWORDs, possivelmente vetor de posição/rotação/escala ou flags de física).
5.  Zera offsets `0x144`, `0x148`, `0x14C` (bloco de 3 DWORDs, possivelmente vetor de velocidade/aceleração ou bounding box).
6.  Zera offsets `0x15C`, `0x164` (campos finais próximos ao offset `0x154`).

## 4. Globais, Estruturas e Offsets Mapeados
**Estrutura Base:** `Entity` / `GameObject` (inferência)
**Tamanho Mínimo:** `0x168` bytes (360 bytes) — baseado no maior offset acessado (`0x164`).

| Offset | Tipo | Valor Inicial | Hipótese de Uso (inferência) |
| :--- | :--- | :--- | :--- |
| `+0x008` | `DWORD*` | `NULL` | Ponteiro `next` (lista ligada) / Componente / VTable secundária |
| `+0x00C` | `DWORD*` | `NULL` | Ponteiro `prev` / Dados de usuário |
| `+0x01C` | `DWORD` | `0` | Float X / Flag Física / Timer |
| `+0x020` | `DWORD` | `0` | Float Y / Flag Render / Contador |
| `+0x024` | `DWORD` | `0` | Float Z / Flag IA / Estado |
| `+0x144` | `DWORD` | `0` | Vel X / MinX BB / Target ID |
| `+0x148` | `DWORD` | `0` | Vel Y / MinY BB / Target Ptr |
| `+0x14C` | `DWORD` | `0` | Vel Z / MinZ BB / Target Offset |
| `+0x154` | `DWORD` | `-1` | **ID Único / Index / Handle** (Inicializado como inválido) |
| `+0x158` | `DWORD` | `0` | RefCount / FrameCount / StateFlag |
| `+0x15C` | `DWORD` | `0` | Timer / Delay / Cooldown |
| `+0x160` | `DWORD` | `0` | Ptr Script / AI State / Anim Frame |
| `+0x164` | `DWORD` | `0` | Checksum / Flags Finais / Padding |

> **Nota:** Offsets `0x8`, `0xC`, `0x1C`, `0x20`, `0x24` sugerem uma estrutura com cabeçalho de lista ligada seguido por 3 vetores (pos/rot/scale) ou 9 floats/DWORDs contíguos. Offsets `0x144` a `0x164` formam um bloco final de estado dinâmico.

## 5. Chamadas Importantes
*   **Nenhuma.** Função puramente de manipulação de memória (memset manual).

## 6. Pseudocódigo Limpo

```c
// Zera o estado dinâmico de uma entidade/objeto de jogo.
// Provavelmente chamado na criação (construtor) ou reciclagem (pool).
int __thiscall Entity_ResetState(Entity* this)
{
    // ID/Handle inválido (-1) indica "não registrado" ou "não alocado"
    this->field_154_id = -1;        // Offset 0x154

    // Zera blocos de estado (físico, gráfico, IA, timers, ponteiros)
    this->field_158 = 0;            // Offset 0x158
    this->field_160 = 0;            // Offset 0x160
    this->field_164 = 0;            // Offset 0x164

    // Cabeçalho / Lista Ligada (Offsets 0x8, 0xC)
    this->next = NULL;              // Offset 0x008
    this->prev = NULL;              // Offset 0x00C

    // Vetor Principal 1 (Offsets 0x1C, 0x20, 0x24) - Pos/Rot/Scale ou Vel/Acc/Force
    this->vec_main.x = 0;           // Offset 0x01C
    this->vec_main.y = 0;           // Offset 0x020
    this->vec_main.z = 0;           // Offset 0x024

    // Vetor Secundário (Offsets 0x144, 0x148, 0x14C) - Vel/BB/Target
    this->vec_secondary.x = 0;      // Offset 0x144
    this->vec_secondary.y = 0;      // Offset 0x148
    this->vec_secondary.z = 0;      // Offset 0x14C

    // Timers / Flags Finais
    this->field_15C = 0;            // Offset 0x15C

    return 0; // Sucesso / Status nulo
}
```