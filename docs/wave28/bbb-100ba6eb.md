# Relatório da função `FUN_100ba6eb`

## Nome provável (inferência)
`ConverterFormatoPixels` / rotina de expansão de pixels para um formato maior, possivelmente usada em conversão/máscara de imagem.

## Assinatura observada
```c
void FUN_100ba6eb(uint *param_1, int param_2, uint param_3, uint param_4);
```

## Parâmetros
- `param_1`: ponteiro para descritor/estrutura de imagem ou buffer (`uint *`).
- `param_2`: ponteiro para os dados de pixels de origem/destino, processados in-place.
- `param_3`: valor cujos bytes baixo e alto são inseridos durante a expansão (inferência: constante de formato/cor/alfa).
- `param_4`: flags de processamento; o bit `0x80` altera a ordem de inserção/cópia dos bytes (inferência).

## Estrutura acessada em `param_1` (offsets)
| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x00` | `uint` | Quantidade inicial de elementos/pixels de origem (`uVar1 = *param_1`). |
| `+0x04` | `uint` | Atualizado ao final com a nova quantidade/tamanho (`param_1[1] = uVar1`). |
| `+0x08` | `uint`/`char` | Estado/formato de origem; apenas valores `0` ou `2` são aceitos. |
| `+0x09` | `char` | Bits por pixel de origem; apenas `8` ou `16` são aceitos. |
| `+0x0A` | `char` | Atualizado para `2` ou `4` (inferência: bytes por pixel de destino ou fator de expansão). |
| `+0x0B` | `char` | Atualizado para `0x10`, `0x20` ou `0x40` (inferência: máscara/flags do formato de destino). |

## Passo a passo
1. Lê `uVar1 = *param_1`, a quantidade inicial de elementos.
2. Extrai de `param_3`:
   - `uVar3 = (byte)param_3` (byte baixo);
   - `bVar4 = (byte)(param_3 >> 8)` (byte alto).
3. Verifica o estado em `param_1[2]`:
   - Se for `0`, trata origem no primeiro formato.
   - Se for `2`, trata origem em formato intermediário.
   - Outros valores causam retorno imediato.
4. Verifica os bits por pixel em `param_1 + 9`:
   - `8`: expansão de 1 byte para 2 bytes ou de 3 bytes para 4 bytes.
   - `16`: expansão de 2 bytes para 4 bytes ou de 6 bytes para 8 bytes.
   - Outros valores causam retorno imediato.
5. Processa os pixels in-place, copiando os bytes de origem e inserindo `uVar3` e/ou `bVar4`.
6. O bit `0x80` de `param_4` seleciona a variante de cópia/inserção dos bytes (inferência: ordem de bytes ou variante de formato).
7. Atualiza os campos do descritor:
   - `param_1 + 10` recebe `2` ou `4`;
   - `param_1 + 11` recebe `0x10`, `0x20` ou `0x40`;
   - `param_1[1]` recebe a nova quantidade/tamanho.
8. Não há chamadas externas importantes dentro da função.

## Chamadas importantes
- Nenhuma chamada de função externa observada no código decompilado.

## Pseudocódigo limpo
```c
void ConverterFormatoPixels(uint *desc, int pixels, uint valor, uint flags)
{
    uint quantidade = desc[0];
    byte baixo = (byte)valor;
    byte alto  = (byte)(valor >> 8);

    if ((char)desc[2] == 0) {
        if (*(char *)((char *)desc + 9) == 8) {
            if ((flags & 0x80) == 0) {
                pixels += quantidade;
                byte *dst = (byte *)(pixels +