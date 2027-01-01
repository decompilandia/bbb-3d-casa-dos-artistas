# Relatório de tradução — `FUN_100A2ECC`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x100A2ECC` |
| Convenção de chamada | `__thiscall` (ponteiro `this` em ECX) |
| Assinatura bruta (Ghidra) | `undefined4 FUN_100A2ECC(undefined4 param_1, double param_2)` |
| Nome provável | `ChecarChance` / `RolagemDeChance` **(inferência)** |
| Nomes alternativos plausíveis | `TestarProbabilidadeDupla`, `RolagemRaridade` **(inferência)** |

**Justificativa do nome (inferência):** a função devolve `0`, `1` ou `2` a partir de duas consultas a um gerador pseudoaleatório do runtime (`__frnd`, correspondente ao `Rnd` do Blitz3D) e de um limiar de ponto flutuante. Esse padrão — limiar + sorteio + retorno escalonado — é típico de testes de probabilidade (chance de evento, crítico, chance de drop/raridade).

---

## 2. Parâmetros

| Parâmetro | Tipo no Ghidra | Registro provável | Papel |
|---|---|---|---|
| `param_1` | `undefined4` | ECX (`this`) | Ponteiro de contexto/objeto. **Nenhum offset é lido diretamente nesta função** — ele apenas é repassado a `FUN_100A88C6`. |
| `param_2` | `double` | pilha (x87/FPU) | Limiar/valor de referência. É **sobrescrito** no meio da função (recebe `param_2 / _DAT_10101AD8`). |

> Observação: `param_1` é declarado como inteiro de 32 bits, mas por ser o `this` de uma `__thiscall` trata-se quase certamente de um ponteiro (32 bits em binário x86). **(inferência)**

---

## 3. Passo a passo

1. **Consulta externa de validação/flags**
   `uVar1 = FUN_100A88C6(param_2, param_1, param_1);`
   A função é chamada com três argumentos, sendo `param_2` o primeiro e `param_1` repetido nos dois últimos. O retorno é tratado como palavra de *flags*.

2. **Filtro de bits de bloqueio**
   `if ((uVar1 & 0x90) == 0) { ... }`
   São testados os bits `0x10` (bit 4) e `0x80` (bit 7). Se **qualquer um** deles estiver ligado, o bloco é pulado e a função retorna `0`.
   Ou seja: `0x90` funciona como máscara de "estado inválido / não aplicável / bloqueado". **(inferência — o significado semântico dos bits não é verificável neste trecho isolado)**

3. **Primeiro sorteio**
   `fVar2 = (float10)__frnd(param_2);`
   Chama o gerador aleatório do runtime passando `param_2`. O tipo `float10` indica valor de 80 bits do x87 (ST(0)), típico do runtime Blitz3D/BlitzBasic.
   **Ambiguidade relevante:** no Blitz3D, `Rnd s` **semeia** o gerador, enquanto `Rnd` sem argumento **devolve** um float em `[0,1)`. Ghidra capturou a forma com argumento, mas não é possível afirmar aqui se o valor retornado é usado como dado ou se a chamada tem efeito colateral de semeadura. **(inferência)**

4. **Comparação com o limiar**
   `if ((double)fVar2 == param_2) { ... }`
   Se o resultado do sorteio **não** for igual a `param_2`, a função cai no `return 0` final.

5. **Reescala do limiar**
   `param_2 = param_2 / _DAT_10101AD8;`
   O limiar original é dividido por uma constante global de ponto flutuante e o resultado substitui `param_2`.

6. **Segundo sorteio**
   `fVar2 = (float10)__frnd();`
   Nova chamada ao gerador, agora **sem argumento visível** (o protótipo pode estar incompleto no binário).

7. **Resultado escalonado**
   - Se `fVar2 == param_2` → `uVar3 = 2`
   - Caso contrário → `uVar3 = 1`
   - Retorna `uVar3`.

8. **Caminho de falha**
   Qualquer desvio nos passos 2 ou 4 → `return 0`.

### Tabela de retorno

| Valor | Condição | Leitura provável **(inferência)** |
|---|---|---|
| `0` | flags com bit `0x10`/`0x80`, ou 1º sorteio ≠ limiar | Falhou / não aplicável / bloqueado |
| `1` | 1º sorteio OK e 2º sorteio ≠ limiar escalado | Sucesso simples |
| `2` | 1º sorteio OK **e** 2º sorteio == limiar escalado | Sucesso reforçado / caso raro |

---

## 4. Globais e estruturas

| Símbolo | Endereço | Tipo declarado | Uso |
|---|---|---|---|
| `_DAT_10101AD8` | `0x10101AD8` | `double` (conforme Ghidra) | Divisor do limiar no passo 5. |

**Avisos importantes:**

- O cabeçalho do descompilador alerta: *"Globals starting with `_` overlap smaller symbols at the same address"*. Isso significa que em `0x10101AD8` pode existir também um símbolo menor (por exemplo um `float` de 4 bytes ou um `int`). Se o valor real for lido como 32 bits, a interpretação de `param_2 / _DAT_10101AD8` muda por completo. **(limitação — não determinável sem o binário)**
- O valor numérico da constante **não é conhecido** a partir do código. Pelo padrão (divisor aplicado a um limiar antes de comparar com um float em `[0,1)`), a hipótese mais provável é um fator de escala como `100.0`. **(inferência — não confirmar)**

**Estruturas:** nenhum offset de estrutura é acessado nesta função. `param_1` (`this`) é apenas repassado opacadamente a `FUN_100A88C6`, portanto **não é possível derivar nenhum layout de struct** a partir deste trecho.

---

## 5. Chamadas importantes

| Função | Endereço | Papel |
|---|---|---|
| `FUN_100A88C6` | `0x100A88C6` | Consulta/validação que devolve uma palavra de *flags*. Assinatura incerta: Ghidra mostra 3 argumentos, mas em `__thiscall` o `this` normalmente vai em ECX, o que sugere que a lista real pode ser `(self, self, limite)` ou similar. **(inferência)** |
| `__frnd` | (runtime Blitz3D) | Wrapper do `Rnd` do BlitzBasic/Blitz3D. Com argumento: semeadura; sem argumento: devolve float em `[0,1)`. **(inferência)** |

---

## 6. Ambiguidades e limitações registradas

1. **Igualdade exata de ponto flutuante.** Testes `==` contra saída de gerador aleatório são atípicos; um teste de probabilidade usual usaria `<` ou `<=`. Três explicações possíveis, nenhuma confirmável aqui:
   - o código realmente compara igualdade (ex.: verificação de *seed*/deduplicação, não probabilidade);
   - Ghidra propagou mal ST(0) entre as chamadas x87 e o `comisd`/`setcc` real era uma comparação de magnitude;
   - `__frnd` não é `Rnd`, e sim outra rotina (hash/conversão) renomeada automaticamente. **(inferência)**
2. **`param_2` com dupla função.** Recebe o limiar de entrada e depois o limiar reescalado. Isso é apenas artefato de reuso de registrador/pilha do compilador, não uma semântica nova.
3. **Protótipo de `__frnd` incompleto.** A segunda chamada aparece sem argumento; pode haver um argumento não capturado.
4. **Máscara `0x90`.** Os bits 4 e 7 não têm significado documentado neste trecho isolado.

---

## 7. Pseudocódigo limpo

```c
/* 0x100A2ECC — __thiscall (this em ECX)
 * Tradução legível. Nomes marcados como (inferência) não constam no binário.
 */

int FUN_100A2ECC(void *self, double limiar)   /* (inferência) nome: ChecarChance */
{
    uint flags;

    /* Passo 1-2: consulta externa; bits 0x10 e 0x80 indicam bloqueio */
    flags = FUN_100A88C6(limiar, self, self);   /* assinatura incerta */

    if (flags & 0x00000090)
        return 0;                               /* não aplicável / bloqueado */

    /* Passo 3-4: primeiro sorteio contra o limiar */
    if ((double)__frnd(limiar) != limiar)       /* (inferência) Rnd semeador? */
        return 0;

    /* Passo 5: reescala do limiar pela constante global */
    limiar = limiar / _DAT_10101AD8;            /* valor da constante desconhecido */

    /* Passo 6-7: segundo sorteio contra o limiar reescalado */
    if ((double)__frnd() == limiar)
        return 2;                               /* (inferência) caso raro/reforçado */

    return 1;                                   /* (inferência) caso simples */
}
```

### Versão em linguagem natural

> A função primeiro pergunta a `FUN_100A88C6` se o contexto é válido; se as flags retornadas tiverm o bit 4 ou o bit 7 ligados, aborta devolvendo `0`. Em seguida faz um sorteio no gerador aleatório do runtime e o compara com o valor de entrada; se não coincidir, devolve `0`. Se coincidir, divide o valor de entrada pela constante global `_DAT_10101AD8`, faz um segundo sorteio e devolve `2` quando o segundo sorteio bate com o valor reescalado, ou `1` caso contrário.