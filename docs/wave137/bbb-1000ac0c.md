# Relatório de Análise — `FUN_1000ac0c`

## 1. Identificação

| Campo | Valor |
|---|---|
| Endereço | `0x1000AC0C` |
| Nome atual (Ghidra) | `FUN_1000ac0c` |
| Nome provável | `Math_DeltaCiclicoNormalizado` — *(inferência)* variantes: `AngleDelta`, `AnguloMaisCurto`, `WrapDelta` |
| Assinatura sugerida | `float64 FUN_1000AC0C(void)` |
| Tipo de retorno real | `float10` (x87, 80 bits em `ST(0)`) |
| Parâmetros | **Nenhum** (função sem argumentos, chamada `void`) |
| Efeitos colaterais | Sim — realiza 3 chamadas a `FUN_100449F0` e 2 a `FUN_1000A688` |

**Natureza da função (inferência):** é um utilitário matemático puro do lado do jogo que calcula a **diferença entre duas leituras sucessivas de uma mesma grandeza cíclica**, reduzindo essa diferença para o intervalo simétrico `[-L, +L)` e, em seguida, aplicando um fator de escala. O padrão "diferença → redução para o intervalo simétrico → escala" é típico de:

- diferença angular mais curta (rotação/`AngleDiff`), ou
- diferença cíclica normalizada (contador que dá a volta, fase, tempo de ciclo).

---

## 2. Dependências externas (chamadas)

| Alvo | Nº de chamadas | Papel provável |
|---|---|---|
| `FUN_100449F0` | 3× (antes da 1ª leitura, e 2× entre as leituras) | Rotina de **sincronização/atualização de estado** — *(inferência)* pode ser "avança seed", "consome evento", "atualiza tick" ou "trava/lock" do gerador. O fato de ser chamada **uma vez antes** e **duas vezes entre** as leituras sugere que ela **consome/avança uma sequência** entre amostras. |
| `FUN_1000A688` | 2× | **Fonte dos valores** — *(inferência)* gerador de número pseudoaleatório (`Rnd`) ou leitura de um contador/timer. O retorno é convertido para `float` antes de ser ampliado para `float10`, o que indica que o valor original **não é nativamente de ponto flutuante de 80 bits** (provavelmente `int` ou `float` de 32 bits). |

> Observação: a alternância `SYNC → LER → SYNC → SYNC → LER` é irregular (2 sincronizações de um lado, 1 do outro). Isso reforça a hipótese de que `FUN_100449F0` **avança um estado interno** e que a assimetria é intencional (ou artefato de *inlining* removido pelo decompilador).

---

## 3. Globais / estruturas utilizadas (offsets)

Nenhum offset de struct é acessado — a função **não** opera sobre um ponteiro de entidade. Usa apenas três globais escalares:

| Símbolo | Endereço | Tamanho provável | Papel |
|---|---|---|---|
| `DAT_100D147C` | `0x100D147C` | 80-bit (`float10`) *(inferência, pelo uso direto em comparação sem conversão)* | **LIMITE** — metade do período / fronteira do intervalo simétrico |
| `_DAT_100FA95C` | `0x100FA95C` | 32-bit (`float`) *(inferência)* | **PERÍODO** — módulo da grandeza cíclica |
| `_DAT_100FA90C` | `0x100FA90C` | 32-bit (`float`) *(inferência)* | **ESCALA** — fator multiplicativo final |

### Alerta do decompilador
```
WARNING: Globals starting with '_' overlap smaller symbols at the same address
```
Isso significa que `_DAT_100FA95C` e `_DAT_100FA90C` são **símbolos menores** (tipicamente `float`/`int` de 4 bytes) que **coincidem em endereço** com símbolos maiores declarados no binário. Consequência prática:

- Ao renomear, **não** criar dois símbolos distintos no mesmo endereço;
- O tamanho real lido pela instrução (`fld dword ptr` vs `fld qword ptr`) precisa ser confirmado no *listing* desmontado — a tipagem `float` acima é **inferida**, não confirmada.

### Distância entre os globais
`0x100FA95C − 0x100FA90C = 0x50` (80 bytes). Dois escalares separados por 80 bytes **não** formam um par de constantes adjacente — *(inferência)* pertencem a uma **tabela/struct de configuração** maior, e não a um par de literais. Já `DAT_100D147C` está em região de endereço bem distinta (`0x100D14xx`), sugerindo **seção/seção de dados diferente** (possivelmente `.rdata` de constantes vs `.data` de variáveis mutáveis).

---

## 4. Passo a passo

1. **`FUN_100449F0()`** — primeira sincronização/atualização de estado.
2. **`fVar1 = FUN_1000A688()`** — lê o **valor de origem** (`a`), convertido para `float10`.
3. **`FUN_100449F0()`** — segunda sincronização.
4. **`FUN_100449F0()`** — terceira sincronização.
5. **`fVar2 = FUN_1000A688()`** — lê o **valor de destino** (`b`), convertido para `float10`.
6. **`delta = b − a`** — diferença bruta (sem módulo).
7. **Redução para o intervalo simétrico** (ramificação em dois níveis):
   - Se `delta < −LIMITE` → `delta = delta + PERÍODO`
   - Senão, se `delta ≥ LIMITE` → `delta = delta − PERÍODO`
   - Caso contrário (`−LIMITE ≤ delta < LIMITE`) → nada é feito.
8. **`return delta × ESCALA`** — aplica o fator de escala e devolve em `ST(0)`.

### Detalhe crítico da redução
A correção é **única (não é um laço nem um `%`)**. Isso só é matematicamente correto se:

```
|b − a| < PERÍODO      (e portanto |delta| < 2·LIMITE)
```

Ou seja, a função **pressupõe** que as duas leituras estejam dentro de uma mesma volta do ciclo. Se `a` e `b` puderem estar a mais de um período de distância, o resultado sai fora do intervalo — *(inferência)* isso é aceitável no contexto de uso (ex.: ângulos já normalizados entre frames consecutivos), mas é uma **pós-condição implícita** que deve ser respeitada ao reescrever.

### Detalhe de precisão
O decompilado mostra `fVar2 = fVar2 - (float10)(float)fVar1;` — um **vai-e-vem `float10 → float → float10`** aplicado apenas a `fVar1`. Isso indica truncamento de precisão em um dos operandos (provavelmente porque `a` foi armazenado em memória como `float` de 32 bits). *(Inferência)* o cálculo real é feito em precisão estendida x87, mas com `a` já degradado para 32 bits.

---

## 5. Pseudocódigo limpo

```c
/*
 * FUN_1000AC0C — Diferença cíclica normalizada
 *
 * Calcula (b - a), reduz o resultado para o intervalo [-LIMITE, +LIMITE)
 * e multiplica por ESCALA.
 *
 * Pós-condição implícita: |b - a| < PERIODO  (correção única, não é módulo).
 * Retorno em ST(0) com precisão x87 de 80 bits.
 */

#define LIMITE   (*(long double *)0x100D147C)   /* metade do período  (inferência) */
#define PERIODO  (*(float        *)0x100FA95C)  /* módulo da grandeza (inferência) */
#define ESCALA   (*(float        *)0x100FA90C)  /* fator de escala    (inferência) */

long double FUN_1000AC0C(void)
{
    long double a;
    long double b;
    long double delta;

    FUN_100449F0();                 /* sincroniza/avança estado (1/3) */
    a = (long double)(float)FUN_1000A688();   /* valor de origem  */

    FUN_100449F0();                 /* sincroniza/avança estado (2/3) */
    FUN_100449F0();                 /* sincroniza/avança estado (3/3) */
    b = (long double)(float)FUN_1000A688();   /* valor de destino */

    delta = b - a;

    /* Redução para o intervalo simétrico — correção ÚNICA */
    if (delta < -LIMITE) {
        delta += PERIODO;           /* estava logo abaixo do limite inferior */
    }
    else if (delta >= LIMITE) {
        delta -= PERIODO;           /* estava logo acima do limite superior  */
    }

    return delta * ESCALA;
}
```

### Versão comentada em termos de domínio (inferência)

```c
/* Se LIMITE == PI e PERIODO == 2*PI, a função equivale a:
 *
 *   return AnguloMaisCurto(b, a) * ESCALA;
 *
 * onde ESCALA converte radianos para a unidade desejada
 * (ex.: 180/PI para graus, ou 1/(2*PI) para normalizar em [-0.5, 0.5)).
 */
```

---

## 6. Hipóteses sobre os valores dos globais

| Hipótese | `LIMITE` | `PERÍODO` | `ESCALA` | Resultado |
|---|---|---|---|---|
| **A — angular (mais provável)** | `π` ≈ 3.14159 | `2π` ≈ 6.28318 | `180/π` ou `1/(2π)` | ângulo mais curto em graus ou normalizado |
| **B — cíclica genérica** | `P/2` | `P` | constante de calibração | delta de contador/fase normalizado |

Não é possível confirmar os valores numéricos apenas pelo código descompilado — seria necessário **ler a memória do executável** nos endereços `0x100D147C`, `0x100FA95C` e `0x100FA90C`. **Esses valores não foram inventados aqui.**

---

## 7. Riscos e pontos a verificar

1. **Tipagem dos globais** — confirmar no desmontado se as leituras são `fld dword` (32 bits) ou `fld tbyte/qword` (64/80 bits). Afeta diretamente os valores obtidos.
2. **Overload de símbolos** — resolver o aviso de sobreposição antes de renomear, para não corromper a análise em `0x100FA90C` / `0x100FA95C`.
3. **Natureza de `FUN_100449F0`** — se for uma função com efeito colateral observável (I/O, seed, lock), a ordem das 3 chamadas **não é livre** e não pode ser reordenada nem eliminada.
4. **Pós-condição `|b−a| < PERÍODO`** — ao portar para outra linguagem, usar `fmod`/laço em vez de correção única **muda a semântica** para entradas fora do domínio esperado.
5. **Retorno em `float10`** — o chamador provavelmente consome apenas 32/64 bits; verificar se há truncamento adicional no call site.

---

## 8. Resumo executivo

`FUN_1000AC0C` é uma **função sem parâmetros** que obtém duas amostras de uma grandeza cíclica (via `FUN_1000A688`, com `FUN_100449F0` intermediando), calcula a diferença entre elas, **reduz essa diferença para o intervalo simétrico `[-LIMITE, +LIMITE)`** somando ou subtraindo `PERÍODO`, e devolve o resultado **multiplicado por `ESCALA`**. O padrão é característico de um cálculo de **diferença angular mais curta** ou de **delta cíclico normalizado** em motor 3D. Todos os três operandos escalares são globais lidos em tempo de execução, e não literais embutidos.