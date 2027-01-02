# Relatório de Análise: `FUN_1004dde0`

## 1. Informações Gerais
- **Endereço:** `0x1004DDE0`
- **Convenção de Chamada:** `__thiscall` (método de instância, `this` em `ECX`/`param_1`)
- **Tamanho Aproximado:** ~30 bytes (lógica simples, sem loops)
- **Contexto:** Jogo Blitz3D (BBB3D / Casa dos Artistas)

---

## 2. Nome Provável
`Entity_ResetMovementState` ou `Physics_ResetVelocityAndCounters` (inferência)
> **Justificativa:** A função zera campos de deslocamento/velocidade (offsets `0x40`, `0x44`) e copia valores de "estado anterior" ou "base" (`0x1c`->`0x20`, `0x2c`->`0x30`) condicionalmente, além de incrementar um contador em um objeto referenciado no offset `0x48`. Típico de reset de física/entidade por frame.

---

## 3. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
|-----------|------|------|-----------|
| `ECX` / `param_1` | `this` | `Entity*` / `PhysicsComponent*` | Ponteiro para a estrutura da entidade/componente (inferência). |
| `AL` / `param_2` | `resetHorizontal` | `bool` / `char` | Flag para resetar estado horizontal (offsets `0x1C`/`0x20`/`0x40`). |
| `DL` / `param_3` | `resetVertical` | `bool` / `char` | Flag para resetar estado vertical/profundidade (offsets `0x2C`/`0x30`/`0x44`). |

---

## 4. Análise Passo a Passo
1.  **Verifica `param_2` (Horizontal):**
    *   Se verdadeiro (non-zero):
        *   Copia valor do offset `0x1C` para `0x20` (ex: `oldPosX` -> `posX` ou `baseSpeedX` -> `currentSpeedX`).
        *   Zera o offset `0x40` (ex: `velocityX` ou `deltaX`).
2.  **Verifica `param_3` (Vertical/Outro Eixo):**
    *   Se verdadeiro (non-zero):
        *   Copia valor do offset `0x2C` para `0x30` (ex: `oldPosY` -> `posY` ou `baseSpeedY` -> `currentSpeedY`).
        *   Zera o offset `0x44` (ex: `velocityY` ou `deltaY`).
3.  **Incrementa Contador Externo:**
    *   Acessa ponteiro no offset `0x48` (provavelmente um gerenciador de cena, mundo ou contador de frames).
    *   Incrementa o `int` localizado no offset `+4` desse ponteiro (`*(int*)(ptr + 4)++`).
    *   *Nota:* Não há verificação de nulo (`null check`) no ponteiro `0x48` (assume válido).
4.  **Retorno:** `void`.

---

## 5. Globais, Estruturas e Offsets (Mapeamento de Memória)
Offsets relativos a `param_1` (`this`):

| Offset | Tipo Provável | Uso na Função | Significado Inferido |
| :--- | :--- | :--- | :--- |
| `+0x1C` | `int` / `float` (inferência) | **Leitura** (src p/ `0x20`) | Estado base/anterior eixo X (ex: `lastX`, `baseSpeedX`). |
| `+0x20` | `int` / `float` | **Escrita** (dest de `0x1C`) | Estado atual eixo X (ex: `posX`, `currentSpeedX`). |
| `+0x2C` | `int` / `float` | **Leitura** (src p/ `0x30`) | Estado base/anterior eixo Y/Z (ex: `lastY`, `baseSpeedY`). |
| `+0x30` | `int` / `float` | **Escrita** (dest de `0x2C`) | Estado atual eixo Y/Z (ex: `posY`, `currentSpeedY`). |
| `+0x40` | `int` / `float` | **Escrita** (Zero) | Velocidade/Delta acumulado eixo X (zerado no reset). |
| `+0x44` | `int` / `float` | **Escrita** (Zero) | Velocidade/Delta acumulado eixo Y/Z (zerado no reset). |
| `+0x48` | `void*` / `struct*` | **Leitura** (Ponteiro) | Referência a objeto externo (ex: `World`, `GameContext`, `FrameCounter`). |
| `+0x4` (relativo a `0x48`) | `int` | **Leitura/Escrita** (Incremento) | Contador no objeto externo (ex: `frameCount`, `entityUpdateCount`, `physicsSteps`). |

> **Atenção:** Tipos `int` vs `float` são indistinguíveis na assembly x86 (mov `dword ptr`). Blitz3D usa `float` para coordenadas, mas contadores são `int`. A cópia `0x1C->0x20` sugere mesmo tamanho (4 bytes).

---

## 6. Chamadas Importantes (Call Sites)
**Nenhuma chamada de função externa (`CALL`) identificada no corpo.**
A função é *leaf* (apenas manipulação de memória e aritmética simples).

---

## 7. Pseudocódigo Limpo (C Style)

```c
// Estrutura inferida para o objeto 'this' (param_1)
typedef struct EntityPhysics_s {
    // ... outros campos (0x0 - 0x1B) ...
    int  field_1C;      // Fonte para reset horizontal (ex: basePosX / lastPosX)
    int  field_20;      // Destino reset horizontal (ex: posX / currentSpeedX)
    // ... gap 0x24 - 0x2B ...
    int  field_2C;      // Fonte para reset vertical (ex: basePosY / lastPosY)
    int  field_30;      // Destino reset vertical (ex: posY / currentSpeedY)
    // ... gap 0x34 - 0x3F ...
    int  velocityX;     // Offset 0x40: Zerado se resetHorizontal
    int  velocityY;     // Offset 0x44: Zerado se resetVertical
    void* pExternalRef; // Offset 0x48: Ponteiro para contexto global/mundo
    // ...
} EntityPhysics;

// Estrutura inferida para o objeto no offset 0x48
typedef struct ExternalContext_s {
    int  field_0;       // Desconhecido
    int  updateCounter; // Offset +4: Incrementado a cada chamada
    // ...
} ExternalContext;

// Assinatura Original: void __thiscall FUN_1004dde0(EntityPhysics* this, char resetHorizontal, char resetVertical)
void Entity_ResetMovementState(EntityPhysics* this, bool resetHorizontal, bool resetVertical)
{
    // 1. Reset Horizontal (Eixo X)
    if (resetHorizontal) {
        this->field_20 = this->field_1C; // Restaura posição/velocidade base
        this->velocityX = 0;             // Zera velocidade/delta acumulado
    }

    // 2. Reset Vertical (Eixo Y/Z)
    if (resetVertical) {
        this->field_30 = this->field_2C; // Restaura posição/velocidade base
        this->velocityY = 0;             // Zera velocidade/delta acumulado
    }

    // 3. Incrementa contador global de updates/frames no contexto externo
    // PRECONDITION: this->pExternalRef != NULL (inferência, sem check no asm)
    ExternalContext* ctx = (ExternalContext*)this->pExternalRef;
    ctx->updateCounter++;
}
```

---

## 8. Observações Finais
- **Padrão Blitz3D:** Uso intensivo de offsets fixos em structs planas (`TYPE`/`FIELD`).
- **Semântica dos Flags:** Permite reset seletivo por eixo (ex: colisão lateral reseta X, colisão chão/teto reseta Y).
- **Side Effect:** O incremento do contador em `0x48+4` sugere que esta função é chamada uma vez por entidade por *tick* de física/lógica, servindo para estatísticas ou sincronização.
- **Risco:** Dereferência cega de `this->pExternalRef` (offset `0x48`). Se a entidade não estiver ligada a um mundo válido, causa *Access Violation*.