# Relatório de Análise — `FUN_100b00bc`

**Endereço:** `0x100B00BC`
**Tipo:** função folha (não realiza nenhuma chamada a outras funções)
**Origem:** binário Blitz3D (BBB3D / Casa dos Artistas)

---

## 1. Nome provável

`ConverteIndicesParaRGB` / `ExpandeTabelaIndexada` *(inferência)*

O nome deriva puramente do padrão observado: uma lista de **índices de 1 byte** é usada para buscar entradas numa **tabela de passo 4 bytes**, e cada entrada é copiada (parcialmente, 3 dos 4 bytes) para um **buffer de saída de passo 3 bytes**. Esse padrão é típico de conversão de dados indexados (paleta / cor indexada) para representação RGB empacotada. *(inferência)*

---

## 2. Assinatura reconstruída

```c
void FUN_100B00BC(uint8_t *dst,          // param_1
                  const uint8_t *indices,// param_2
                  int count,             // param_3
                  const uint8_t *table); // param_4
```

> Observação: o Ghidra tipou `param_1` como `undefined1 *`, mas o incremento `param_1 = param_1 + 3` dentro do laço prova que ele é tratado como **ponteiro de bytes com avanço de 3 em 3**, ou seja, um buffer linear de saída. *(inferência a partir do próprio código)*

---

## 3. Parâmetros

| Parâmetro | Tipo real | Papel | Observações |
|---|---|---|---|
| `param_1` | `uint8_t *` | **Ponteiro de saída** (buffer destino) | Avança 3 bytes por iteração; deve ter `count * 3` bytes livres |
| `param_2` | `const uint8_t *` | **Vetor de índices** (1 byte cada) | Cada byte é tratado como **sem sinal** (`0..255`) |
| `param_3` | `int` | **Contagem** de elementos a converter | Laço só executa se `count > 0` |
| `param_4` | `const uint8_t *` | **Tabela de origem** (stride = 4 bytes) | Apenas os 3 primeiros bytes de cada entrada são copiados |

---

## 4. Passo a passo

1. Inicializa o contador `iVar1 = 0`.
2. Testa `param_3 > 0`. Se for falso (zero ou negativo), a função retorna imediatamente sem tocar em nada — **não há laço `do/while` executado nem escrita no buffer**.
3. Entra em laço `do/while` executado `param_3` vezes:
   1. Lê o índice `idx = (uint8_t)param_2[iVar1]` — **zero-extendido** para inteiro (o compilador usa `*(byte*)` + conversão para `uint`).
   2. Calcula o endereço da entrada na tabela: `base = param_4 + idx * 4`.
   3. Copia **3 bytes** de `base` para o destino:
      * `dst[0] = base[0]`
      * `dst[1] = base[1]`
      * `dst[2] = base[2]`
   4. Avança o ponteiro de saída em 3 bytes (`param_1 += 3`).
   5. Incrementa `iVar1`.
4. Repete enquanto `iVar1 < param_3`.
5. Retorna `void`.

---

## 5. Globais e estruturas

**Variáveis globais:** nenhuma. A função não referencia nenhum símbolo global nem segmento de dados estático — todo o estado vem dos parâmetros. *(verificado no código descompilado)*

### Estruturas de memória inferidas

**Tabela de origem (`param_4`) — stride 4 bytes** *(inferência)*

| Offset | Conteúdo |
|---|---|
| `+0` | byte 0 da entrada (copiado) |
| `+1` | byte 1 da entrada (copiado) |
| `+2` | byte 2 da entrada (copiado) |
| `+3` | **descartado** (não lido) |

Se a tabela for uma paleta, o layout mais provável é `R,G,B,A` ou `R,G,B,padding/flags` — o 4º byte é intencionalmente ignorado. *(inferência)*

**Buffer de destino (`param_1`) — stride 3 bytes** *(inferência)*

| Offset | Conteúdo |
|---|---|
| `+0` | byte 0 (vindo de `entrada+0`) |
| `+1` | byte 1 (vindo de `entrada+1`) |
| `+2` | byte 2 (vindo de `entrada+2`) |

### Limites de memória derivados

* Índice máximo possível: `255` → deslocamento máximo lido = `255 * 4 + 2 = 1022`.
* Portanto, `param_4` precisa ter **pelo menos 1023 bytes** (praticamente 1024 = 256 entradas × 4) para a função ser segura. *(inferência)*
* `param_1` precisa de `count * 3` bytes; `param_2` de `count` bytes.
* **Não há nenhuma validação** de limites em nenhum dos buffers — a segurança depende inteiramente do chamador.

---

## 6. Chamadas importantes

**Nenhuma.** A função é uma folha: não há `CALL`, nem leitura de globals, nem tratamento de erro. Isso indica uma rotina utilitária de baixo nível (memcpy-like especializada), provavelmente chamada dentro de loops quentes de carregamento/conversão de texturas, paletas ou vértices. *(inferência)*

---

## 7. Observações técnicas

* **Desempenho:** a cópia é feita byte a byte (3 loads/stores separados) em vez de `memcpy` de 3 bytes — típico de código gerado/otimizado manualmente para tamanhos não alinhados.
* **Sinalização do índice:** o índice é lido como `byte` e convertido para `uint` antes da multiplicação por 4, o que garante aritmética sem sinal (sem risco de índice negativo).
* **Aliasing:** não há proteção contra `dst` sobreposto a `table` ou `indices`; se houver sobreposição, o resultado é indefinido.
* **`count <= 0`:** tratado com segurança (laço não executa), graças à estrutura `if (0 < param_3) { do { ... } while (...); }`.

---

## 8. Pseudocódigo limpo

```c
// Converte 'count' índices de 1 byte em entradas de uma tabela
// (stride 4) para um buffer de saída compactado (stride 3).
// O 4º byte de cada entrada da tabela é descartado.
void FUN_100B00BC(uint8_t *dst, const uint8_t *indices,
                  int count, const uint8_t *table)
{
    for (int i = 0; i < count; i++) {
        uint32_t idx = (uint32_t)indices[i];   // 0..255
        const uint8_t *src = table + (idx * 4);

        dst[0] = src[0];
        dst[1] = src[1];
        dst[2] = src[2];                       // src[3] ignorado

        dst += 3;
    }
}
```

### Versão equivalente em termos de "mapeamento"

```
para i de 0 até count-1:
    dst[i*3 + 0] <- table[ indices[i]*4 + 0 ]
    dst[i*3 + 1] <- table[ indices[i]*4 + 1 ]
    dst[i*3 + 2] <- table[ indices[i]*4 + 2 ]
```

---

## 9. Resumo executivo

Rotina utilitária de **gather/expansão indexada**: transforma `count` índices de 1 byte em `count` registros de 3 bytes, consultando uma tabela de registros de 4 bytes e descartando o último byte de cada registro. Sem globals, sem chamadas, sem validação de limites. O uso mais provável é **conversão de paleta/cor indexada para RGB empacotado** durante o carregamento ou bloqueio de superfícies/texturas. *(inferência)*