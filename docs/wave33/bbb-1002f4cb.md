# Relatório de tradução da função `FUN_1002f4cb`

## Nome provável (inferência)

`GerarRotinaDeConversaoDePixel` / `CompilarBlitterDeFormato` — função que monta, em um buffer de código, uma rotina dependente do formato de pixel (bits por pixel e máscaras de canais).

## Assinatura observada

```c
int __thiscall FUN_1002f4cb(
    int *param_1,   // objeto/buffer de código
    int param_2,     // ponteiro base do buffer de código
    int param_3,     // bits por pixel: 0x10, 0x18 ou 0x20
    int param_4,     // máscara/canal 0 (inferência: alfa)
    int param_5,     // máscara/canal 1 (inferência: vermelho)
    int param_6,     // máscara/canal 2 (inferência: verde)
    int param_7      // máscara/canal 3 (inferência: azul)
);
```

## Estrutura de `param_1` (offsets observados)

| Offset | Campo | Uso observado |
|---|---|---|
| `param_1[0]` | ponteiro base do buffer de código | armazena `param_2`; usado para escrita de bytes |
| `param_1[1]` | cursor/posição atual em bytes | zerado no início; incrementado a cada byte emitido; retornado |
| `param_1[2]` | valor auxiliar do canal 0 | usado em `0x1f - param_1[2]` |
| `param_1[3]` | valor auxiliar do canal 1 | usado em `0x17 - param_1[3]` |
| `param_1[4]` | valor auxiliar do canal 2 | usado em `0x0f - param_1[4]` |
| `param_1[5]` | valor auxiliar do canal 3 | usado em `0x07 - param_1[5]` |

Inferência: `param_1[2..5]` são deslocamentos/quantidades de bits dos canais, usados para calcular deslocamentos complementares.

## Passo a passo

1. Armazena `param_2` em `param_1[0]` e zera `param_1[1]`.
2. Chama `FUN_1002f469(param_4, param_5, param_6, param_7)`.
3. Se o buffer existir (`*param_1 != 0`), emite o byte `0x53`.
4. Incrementa o cursor.
5. Trata `param_3`:
   - `0x10`: emite `0x66`, incrementa cursor, chama `FUN_1002f6f1(0, 1, 0)`.
   - `0x18`: emite `0x66`, incrementa cursor, chama `FUN_1002f6f1(0, 1, 1)`, depois `FUN_1002f356(0, 8)`, e ao final do ramo chama `FUN_1002f769(0, 1, 0)`.
   - `0x20`: desvia para a chamada `FUN_1002f6f1(0, 1, 0)` sem emitir `0x66`.
6. Se as máscaras não forem todas padrão, gera código de conversão de canais:
   - emite `0x8b`, incrementa cursor, chama `FUN_1002f26b(0xd8)`;
   - emite `0x8b`, incrementa cursor, chama `FUN_1002f26b(200)`;
   - se `param_4 != 0`: emite `0x8b`, incrementa cursor, chama `FUN_1002f26b(0xd0)`;
   - chama `FUN_1002f3ca(0, param_7)` e `FUN_1002f356(0, 7 - param_1[5])`;
   - chama `FUN_1002f3ca(3, param_6)` e `FUN_1002f356(3, 0x0f - param_1[4])`;
   - chama `FUN_1002f3ca(1, param_5)` e `FUN_1002f356(1, 0x17 - param_1[3])`;
   - se `param_4 != 0`: chama `FUN_1002f3ca(2, param_4)`;
   - chama `FUN_1002f26b(0x0b)` e `FUN_1002f26b(0xc3)`;
   - se `param_4 != 0`: chama `FUN_1002f356(2, 0x1f - param_1[2])`;
   - chama `FUN_1002f26b(0x0b)` e `FUN_1002f26b(0xc1)`;
   - se `param_4 != 0`: chama `FUN_1002f26b(0x0b)` e `FUN_1002f26b(0xc2)`.
7. Se o buffer existir, emite o byte `0x5b`.
8. Incrementa o cursor.
9. Calcula `uVar1` colocando `0xff` nos canais cujo parâmetro correspondente for zero.
10. Se `uVar1 != 0`, chama `FUN_1002f7ce(0, uVar1)`.
11. Chama `FUN_1002f283(0)`.
12. Retorna `param_1[1]`.

## Condição de geração do bloco de conversão (inferência)

O bloco de conversão é executado quando as máscaras não são todas iguais ao padrão:

```text
param_4 não é 0 nem -0x1000000
OU param_5 != 0xff0000
OU param_6 != 0xff00
OU param_7 != 0xff
```

Inferência: valores padrão correspondem a máscaras típicas de canais 8 bits.

## Chamadas importantes

- `FUN_1002f469(param_4, param_5, param_6, param_7)` — inicialização/validação das máscaras de canais.
- `FUN_1002f6f1(0, 1, 0/1)` — configuração de formato, dependente da profundidade.
- `FUN_1002f356(reg, valor)` — emissão/ajuste de deslocamento para um canal.
- `FUN_1002f769(0, 1, 0)` — chamada adicional no ramo de 24 bits.
- `FUN_1002f26b(byte)` — emissão de byte literal.
- `FUN_1002f3ca(reg, valor)` — emissão de operação associada a um canal/máscara.
- `FUN_1002f7ce(0, uVar1)` — aplicação de valor padrão para canais zerados.
- `FUN_1002f283(0)` — finalização da rotina gerada.

## Pseudocódigo limpo

```c
int GerarRotinaDeConversaoDePixel(
    CodigoBuffer *self,
    void *bufferBase,
    int bitsPorPixel,
    int mascara0,
    int mascara1,
    int mascara2,
    int mascara3
) {
    self->base = bufferBase;
    self->pos = 0;

    InicializarCanais(mascara0, mascara1, mascara2, mascara3);

    EmitirSeBuffer(0x53);          // push ebx (inferência)
    self->pos++;

    if (bitsPorPixel == 0x10) {
        EmitirSeBuffer(0x66);      // prefixo de tamanho de operando (inferência)
        self->pos++;
        ConfigurarFormato(0, 1, 0);
    } else if (bitsPorPixel == 0x18) {
        EmitirSeBuffer(0x66);
        self->pos++;
        ConfigurarFormato(0, 1, 1);
        AjustarDeslocamento(0, 8);
        FinalizarFormato(0, 1, 0);
    } else if (bitsPorPixel == 0x20) {
        ConfigurarFormato(0, 1, 0);
    }

    int mascarasNaoPadrao =
        ((mascara0 != 0 && mascara0 != -0x1000000) ||
         (mascara1 != 0xff0000) ||
         (mascara2 != 0xff00) ||
         (mascara3 != 0xff));

    if (mascarasNaoPadrao) {
        EmitirSeBuffer(0x8b); self->pos++;
        EmitirByte(0xd8);

        EmitirSeBuffer(0x8b); self->pos++;
        EmitirByte(200);

        if (mascara0 != 0) {
            EmitirSeBuffer(0x8b); self->pos++;
            EmitirByte(0xd0);
        }

        EmitirOperacaoCanal(0, mascara3);
        AjustarDeslocamento(0, 7 - self->aux[5]);

        EmitirOperacaoCanal(3, mascara2);
        AjustarDeslocamento(3, 0x0f - self->aux[4]);

        EmitirOperacaoCanal(1, mascara1);
        AjustarDeslocamento(1, 0x17 - self->aux[3]);

        if (mascara0 != 0) {
            EmitirOperacaoCanal(2, mascara0);
        }

        EmitirByte(0x0b);
        EmitirByte(0xc3);

        if (mascara0 != 0) {
            AjustarDeslocamento(2, 0x1f - self->aux[2]);
        }

        EmitirByte(0x0b);
        EmitirByte(0xc1);

        if (mascara0 != 0) {
            EmitirByte(0x0b);
            EmitirByte(0xc2);
        }
    }

    EmitirSeBuffer(0x5b);          // pop ebx (inferência)
    self->pos++;

    uint valorPadrao = 0;
    if (mascara0 == 0) valorPadrao |= 0xff000000;
    if (mascara1 == 0) valorPadrao |= 0x00ff0000;
    if (mascara2 == 0) valorPadrao = (valorPadrao & 0xffff0000) | 0x0000ff00;
    if (mascara3 == 0) valorPadrao = (valorPadrao & 0xffffff00) | 0x000000ff;

    if (valorPadrao != 0) {
        AplicarValorPadrao(0, valorPadrao);
    }

    FinalizarRotina(0);
    return self->pos;
}
```