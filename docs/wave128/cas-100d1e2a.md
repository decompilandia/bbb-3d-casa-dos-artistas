# Relatório de Análise — `FUN_100d1e2a`

## 1. Identificação provável

| Item | Valor |
|---|---|
| Nome sugerido | `memmove` (implementação própria do runtime) |
| Alternativas plausíveis | `BlitMemMove`, `__memmove`, `b3d_memmove` (inferência) |
| Tipo de rotina | Utilitário de memória, folha (não chama nenhuma função) |
| Endereço | `0x100D1E2A` |

**Justificativa:** a lógica é exatamente a de `memmove` clássico — comparação entre origem e destino para decidir a direção da cópia, precisamente para tolerar **blocos sobrepostos**. `memcpy` não faz essa verificação.

---

## 2. Assinatura reconstruída

```c
void memmove(void *dest, const void *src, size_t n);
```

### Parâmetros

| Parâmetro Ghidra | Nome proposto | Tipo real | Descrição |
|---|---|---|---|
| `param_1` | `dest` | `uint8_t*` | Ponteiro de destino da cópia |
| `param_2` | `src` | `const uint8_t*` | Ponteiro de origem da cópia |
| `param_3` | `n` | `size_t` (tipado como `int` pelo Ghidra) | Quantidade de **bytes** a copiar |

> **Inferência:** `param_3` aparece como `int` apenas por tipagem do descompilador; o laço `while (n != 0)` com decremento indica uso como contador de tamanho (não assinado). Passar valor negativo causaria laço praticamente infinito — ou seja, o contrato exige `n >= 0`.

### Retorno
A função decompilada não retorna valor (`void`). Caso seja usada como `memmove` padrão, o retorno seria `dest` (inferência — o descompilador pode ter descartado o registro de retorno).

---

## 3. Passo a passo

1. **Comparação de direção:** verifica se `src < dest`.
2. **Caminho A — cópia retroativa (`src < dest`):**
   - Avança ambos os ponteiros para o **fim** do bloco (`src + n`, `dest + n`).
   - Se `n != 0`, entra em laço que decrementa os três ponteiros/contador e copia **byte a byte do último para o primeiro**.
   - Isso evita que a escrita em `dest` corrompa bytes de `src` ainda não lidos (caso clássico de sobreposição com destino à frente).
3. **Caminho B — cópia progressiva (`src >= dest`, inclusive `src == dest`):**
   - Se `n != 0`, calcula `delta = src - dest` (distância entre origem e destino).
   - Laço que executa `dest[i] = dest[i + delta]`, ou seja, lê de `src[i]` e escreve em `dest[i]`, avançando `dest` a cada iteração.
   - Quando `src == dest`, `delta == 0` e a cópia é inofensiva (no-op lógico).
4. **Saída:** nenhum dos caminhos faz nada quando `n == 0`.

---

## 4. Globais, estruturas e offsets

- **Nenhum acesso a variáveis globais.**
- **Nenhum acesso a estruturas** — não há offsets de campo; todo o trabalho é aritmética de ponteiros linear.
- Nenhum uso de pilha para buffers locais, nenhum `stack smashing check` visível.

---

## 5. Chamadas relevantes

- **Nenhuma.** A função é uma folha: não chama `memcpy`, `rep movsb`, nem rotinas de SSE/`memcpy` otimizada.
- Isso indica uma implementação **portável e simples**, provavelmente escrita em C puro no runtime do Blitz3D, e não a rotina CRT otimizada do sistema (inferência).

---

## 6. Casos-limite e observações

| Caso | Comportamento |
|---|---|
| `n == 0` | Nada é feito, nenhum acesso à memória (seguro mesmo com ponteiros inválidos) |
| `src == dest` | Cai no caminho B com `delta = 0`; cópia sem efeito prático |
| `dest < src`, sem sobreposição | Caminho B (progressivo) — correto |
| `dest > src`, com sobreposição | Caminho A (retroativo) — correto |
| `n` negativo | Comportamento indefinido/laço quase infinito (inferência) |
| Alinhamento | Cópia **byte a byte**, sem vetorização — lenta para blocos grandes (inferência de performance) |

---

## 7. Pseudocódigo limpo

```c
/*
 * memmove — cópia de bloco tolerante a sobreposição
 * dest : destino
 * src  : origem
 * n    : número de bytes
 */
void memmove(void *dest, const void *src, size_t n)
{
    uint8_t       *d = (uint8_t *)dest;
    const uint8_t *s = (const uint8_t *)src;

    if (s < d) {
        /* Sobreposição com destino à frente: copia de trás para frente */
        d += n;
        s += n;
        while (n != 0) {
            n--;
            d--;
            s--;
            *d = *s;
        }
    }
    else if (n != 0) {
        /* Sem conflito (ou destino antes da origem): copia para frente */
        ptrdiff_t delta = (const uint8_t *)s - d;   /* s - dest */
        while (n != 0) {
            *d = d[delta];                          /* equivale a d[i] = s[i] */
            d++;
            n--;
        }
    }
}
```

### Versão equivalente em uma linha por ramo

```c
if (src < dest) { while (n) *--(uint8_t*)dest_end = *--(uint8_t*)src_end, n--; }
else            { while (n) *dest++ = *(const uint8_t*)src++, n--; }
```

---

## 8. Resumo executivo

`FUN_100d1e2a` é um **`memmove` byte a byte** do runtime do jogo. Escolhe a direção da cópia comparando origem e destino para suportar regiões de memória sobrepostas, sem qualquer acesso a globais, estruturas ou chamadas externas. Não há validação de ponteiros nem tratamento de `n` negativo — a responsabilidade é do chamador.