# Relatório de Tradução — `FUN_1000F0AD`

## 1. Identificação

| Campo | Valor |
|---|---|
| Endereço | `0x1000F0AD` |
| Símbolo original (Ghidra) | `FUN_1000f0ad` |
| Nome provável | `Lista_AvancarCursor` **(inferência)** |
| Alternativas plausíveis | `AVANCAR_NO`, `Lista_ProximoItem`, `Iterador_Avancar`, `Lista_RetrocederAteInicioDoGrupo` **(inferência)** |
| Convenção | `__fastcall` (x86 32-bit) → `param_1` chega em **ECX** |
| Retorno | `void` — todo o efeito é a escrita em `*param_1` |
| Chamadas externas | **Nenhuma.** Função folha: apenas comparações e saltos indiretos por ponteiro |

> Não há importações, alocações nem chamadas a funções de engine. Isso indica um *helper* de estrutura de dados muito quente (provavelmente inlinado em vários pontos ou usado em laços de iteração). **(inferência)**

---

## 2. Assinatura provável

```c
// Interpretação A (mais provável): cursor passado por referência
void Lista_AvancarCursor(void **ppNo);

// Interpretação B: param_1 é "this" e o cursor é o membro de offset 0x00  (inferência)
void TLista_Avancar(TLista *this);   // this->cursor  ==  *(int**)this
```

Em ambos os casos, `param_1` é um **ponteiro para ponteiro de nó** (o "cursor"/iterador da lista). A função **não devolve** o novo nó: ela apenas o grava de volta em `*param_1`.

---

## 3. Estruturas e offsets inferidos

A partir do uso (`piVar2[0]`, `piVar2[1]`, `piVar2[2]`, `piVar2[4]`), o nó tem no mínimo 20 bytes usados:

| Offset | Tipo lido | Nome de trabalho | Papel observado |
|---|---|---|---|
| `+0x00` | `ptr` | `campo00` / `chave` | Comparado com o sentinela global; **desreferenciado como nó** no ramo `else` |
| `+0x04` | `ptr` | `campo04` | Percorrido no laço "para trás"; também desreferenciado no teste de guarda |
| `+0x08` | `ptr` | `campo08` | Percorrido no laço "para frente" |
| `+0x10` | `int`/`ptr` | `campo10` | Testado contra `0` **e** contra um ponteiro de nó |

**Observação importante:** `campo10` é comparado tanto com `0` quanto com um ponteiro (`campo04->campo10 == no`). Isso só é coerente se `campo10` for um **ponteiro** (ou um campo inteiro usado como *tag*/marca). **(inferência)**

### Global

| Símbolo | Papel |
|---|---|
| `DAT_100fa980` | **Sentinela / cabeçalho de lista circular** ou **marcador de "fim"/"vazio"** **(inferência)**. Está em seção de dados globais do executável (`0x100F A980`), logo é uma variável estática única, não um campo de estrutura. |

---

## 4. Passo a passo

1. **Lê o nó atual:** `no = *param_1`.
   *(Não há verificação de `NULL` — a função pressupõe cursor válido.)*

2. **Teste de guarda (caso especial):**
   ```c
   if (no->campo10 == 0 && no->campo04->campo10 == no)
   ```
   Duas condições combinadas:
   - o nó **não tem** `campo10` (está "sem dono"/"sem marca"/"órfão"); **e**
   - o vizinho apontado por `campo04` **aponta de volta** para este nó (`campo04->campo10 == no`), ou seja, o encadeamento é consistente/recíproco.

   Se ambas valerem → `no = no->campo08` (avança **um único elo**) e pula direto para o passo 6. **(inferência: isso parece um "pulo de nó isolado/solto" ou a detecção de um nó-terminal de lista dupla)**

3. **Caso contrário**, lê `p = no->campo00`.

4. **Ramo A — `no->campo00 == DAT_100fa980`** (o nó está "colado" no sentinela):
   ```c
   while ((no = no->campo04), *param_1 == *no) {
       *param_1 = no;
   }
   ```
   Traduzindo: anda **na direção de `campo04`** repetidamente, aceitando cada passo