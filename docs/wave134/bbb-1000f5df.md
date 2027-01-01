# Relatório de Análise — `FUN_1000f5df`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x1000F5DF` |
| Nome atual (Ghidra) | `FUN_1000f5df` |
| Nome provável | `Lista_AvancarCursor` / `AvancarIterador` **(inferência)** |
| Tipo | Função folha (não realiza nenhuma chamada externa) |
| Efeito colateral | Escreve em memória através de `param_1` |

A função não faz chamadas a bibliotecas nem a outras funções: é um laço/ramificação pura sobre ponteiros, típica de código de iteração de lista embutido no runtime (candidato natural a *inline*).

---

## 2. Assinatura e parâmetros

```c
void __fastcall FUN_1000f5df(int *param_1);
```

* **`param_1`** — na prática é um `int **`: ponteiro para o **campo que armazena o nó corrente** de um iterador/cursor (ex.: campo `Atual` de uma estrutura de enumeração). **(inferência)**
  * A função **lê** `*param_1` como nó atual e **sobrescreve** `*param_1` com o novo nó.
  * Não há valor de retorno (`void`); o resultado é devolvido por referência.

---

## 3. Estrutura do nó (offsets observados)

Offsets em bytes, derivados dos índices do descompilador (`n[0]`, `n[1]`, `n[2]`, `n[0x13]`).

| Offset | Índice Ghidra | Uso observado | Significado provável **(inferência)** |
|---|---|---|---|
| `0x00` | `n[0]` | Lido e comparado com a sentinela; usado como ponto de partida no ramo C | Ponteiro para "cabeça/chave/dono" da cadeia à qual o nó pertence |
| `0x04` | `n[1]` | Percorrido em retrocesso; alvo da verificação de consistência | Ligação **anterior / bloco-pai** |
| `0x08` | `n[2]` | Percorrido em avanço; comparado com a sentinela | Ligação **próximo** (sucessor na cadeia) |
| `0x4C` | `n[0x13]` | Testado contra `0` | Bandeira (flag) inteira — ex.: "nó especial / removido / folha" **(inferência)** |

> Nenhum outro offset é tocado pela função.

---

## 4. Globais envolvidos

| Símbolo | Endereço | Papel |
|---|---|---|
| `DAT_100fa990` | `0x100FA990` | **Sentinela / marca de fim de cadeia** **(inferência)**. Comparada com `campo_00` (ramo de decisão) e com `campo_08` (terminador do laço do ramo C). |

É um ponteiro global (dados), não um nó da pilha — coerente com o papel de "cabeça/vazio" de uma lista encadeada.

---

## 5. Passo a passo

### 5.0 Ponto de entrada
```
no = *param_1;          // nó corrente
```

### 5.1 Caminho rápido (ramo A)
Condição (com **curto-circuito** — `campo_04` só é desreferenciado se a flag for 0):

```
no->campo_4C == 0   &&   *(int**)(no->campo_04 + 0x04) == no
```

* A segunda comparação verifica que o objeto apontado por `campo_04` **aponta de volta** para `no` no mesmo offset `+0x04`. Isso é uma **verificação de consistência do encadeamento** (o nó está corretamente registrado no seu bloco/anterior). **(inferência)**
* Se ambos valem: `no = no->campo_08` — simples avanço para o sucessor.

### 5.2 Ramo alternativo — preparação
```
aux = no->campo_00;
```
> **Observação:** no ramo B (abaixo) `aux` é atribuído mas **nunca lido** — *dead store* preservado pelo compilador.

### 5.3 Ramo B — `no->campo_00 == DAT_100fa990`
```
while ( (no = no->campo_04),  *param_1 == *no )
    *param_1 = no;
```
* Retrocede por `campo_04`.
* **Detalhe importante:** `*param_1` é **relido a cada iteração** e é atualizado no corpo do laço. Portanto a comparação é sempre entre o **nó corrente do laço** e o **nó imediatamente anterior a ele**, e não com o nó original.
* Como a entrada garante que o nó original tem `campo_00 == sentinela`, o laço percorre a **sequência contígua de nós com o mesmo `campo_00`** e para no primeiro nó anterior cujo `campo_00` difere.
* Ao sair, `*param_1` fica no **último nó válido da sequência** (o anterior ao nó que falhou na comparação **não** é gravado).

### 5.4 Ramo C — `no->campo_00 != DAT_100fa990`
```
do {
    no  = aux;
    aux = no->campo_08;
} while ( no->campo_08 != DAT_100fa990 );
```
* É um **do-while**: executa no mínimo uma vez, então `no` é forçosamente substituído por `aux` (o antigo `campo_00`).
* Caminha para a frente por `campo_08` a partir de `no->campo_00` até encontrar o nó cujo sucessor é a sentinela.
* Resultado: `no` passa a ser o **último nó da cadeia** iniciada em `no->campo_00`. **(inferência)**

### 5.5 Saída
```
*param_1 = no;
```
Grava o nó escolhido (A, B ou C) de volta no cursor.

---

## 6. Chamadas importantes

**Nenhuma.** A função não invoca sub-rotinas, não acessa I/O, não aloca nem libera memória. Toda a lógica é manipulação de ponteiros sobre a estrutura de nós e sobre `DAT_100fa990`.

---

## 7. Pontos de atenção / riscos

1. **Sem guarda de `NULL`** em `no->campo_04` no caminho rápido: a segurança depende inteiramente da flag `campo_4C == 0` implicar "encadeamento válido". **(inferência)**
2. **Ramo C é um `do-while` sem teste de terminação defensivo**: se a cadeia iniciada em `campo_00` não alcançar `DAT_100fa990`, há loop infinito / estouro de ponteiro.
3. **Ramo B depende de terminação natural**: para no primeiro nó cujo `campo_00` for diferente; se todos forem iguais até um ponteiro inválido, o laço não termina.
4. **`aux` morto no ramo B** — resíduo de compilação, não tem efeito semântico.
5. A comparação do ramo B usa `*param_1` **mutável**, o que é fácil de ler erroneamente como "comparar sempre com o nó original".

---

## 8. Pseudocódigo limpo

```c
/* ---------------------------------------------------------------------------
 * AvancarCursor   (nome provável — inferência)
 *
 *   cursor -> campo que guarda o nó corrente de uma iteração sobre
 *              uma cadeia encadeada terminada em DAT_100FA990.
 *
 * Layout do nó (inferido):
 *   +0x00  campo_00 : cabeça/chave/dono da cadeia
 *   +0x04  campo_04 : ligação anterior / bloco (com back-pointer em +0x04)
 *   +0x08  campo_08 : ligação para o próximo
 *   +0x4C  campo_4C : flag inteira
 * ------------------------------------------------------------------------ */
void AvancarCursor(int **cursor)
{
    int *no  = *cursor;   /* nó corrente                    */
    int *aux;             /* apoio — usado só no ramo C    */

    /* ---------- Caminho rápido: nó comum, encadeamento íntegro ---------- */
    if (no->campo_4C == 0 &&
        *(int **)((char *)no->campo_04 + 0x04) == no)
    {
        no = no->campo_08;                       /* avança ao sucessor */
    }
    else
    {
        aux = no->campo_00;                      /* morto no ramo B     */

        if (no->campo_00 == DAT_100FA990)
        {
            /* ---------- Ramo B: recua enquanto campo_00 se manter ----------
             * *cursor é re lido a cada volta, logo compara nós consecutivos.
             * Para no último nó da sequência; o nó que falhou NÃO é gravado. */
            while ((no = no->campo_04), *cursor == *no)
                *cursor = no;
        }
        else
        {
            /* ---------- Ramo C: vai até o fim da cadeia de campo_00 ------- */
            do {
                no  = aux;
                aux = no->campo_08;
            } while (no->campo_08 != DAT_100FA990);
            /* no = último nó antes da sentinela */
        }
    }

    *cursor = no;
}
```

---

## 9. Resumo executivo

Rotina de **movimentação de cursor** sobre uma estrutura encadeada. Possui três saídas possíveis:

* **A (rápida):** nó "normal" com encadeamento verificado → avança um passo (`campo_08`).
* **B:** nó cujo `campo_00` é a sentinela → **recua** por `campo_04` enquanto o `campo_00` não mudar.
* **C:** qualquer outro caso → salta para `campo_00` e **avança até o último nó** da cadeia (sucessor == sentinela).

Toda a semântica de negócio (o que representa "nó", "cadeia" e a sentinela) é **inferida** a partir do padrão de ponteiros; os offsets listados, por outro lado, são diretamente observáveis no código descompilado.