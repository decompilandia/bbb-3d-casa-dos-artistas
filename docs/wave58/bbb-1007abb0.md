# Relatório de função

## Nome provável (inferência)
`strcspn` / busca do primeiro caractere de `param_1` pertencente ao conjunto de caracteres de `param_2`.

## Assinatura provável
```c
int FUN_1007abb0(const unsigned char *param_1, const unsigned char *param_2);
```

## Parâmetros
- `param_1`: ponteiro para string terminada em `0` a ser percorrida.
- `param_2`: ponteiro para string terminada em `0` contendo os caracteres de rejeição/busca.

## Retorno
- `int`: quantidade de bytes iniciais de `param_1` que **não** pertencem ao conjunto de `param_2`.
- Se nenhum caractere de `param_1` estiver no conjunto, retorna o comprimento de `param_1`.
- Se o primeiro caractere já estiver no conjunto, retorna `0`.

## Passo a passo
1. Aloca na pilha um vetor local de 32 bytes (`abStack_28`), inicializado com zeros.
2. Esse vetor funciona como um bitmap de 256 bits, um bit para cada valor possível de byte.
3. Percorre `param_2` até o terminador nulo.
4. Para cada byte lido de `param_2`, calcula:
   - índice do byte no bitmap: `bVar1 >> 3`;
   - posição do bit: `bVar1 & 7`;
   - seta o bit correspondente.
5. Inicializa `iVar2 = -1`.
6. Percorre `param_1` até o terminador nulo:
   - incrementa `iVar2`;
   - lê o byte atual;
   - se for `0`, retorna `iVar2`;
   - avança `param_1`;
   - se o bit correspondente ao byte estiver setado no bitmap, retorna `iVar2`.
7. Se a string terminar sem encontrar caractere do conjunto, retorna o comprimento total.

## Globais / estruturas / offsets
- Nenhuma global identificada.
- Nenhuma estrutura nomeada identificada.
- Apenas variável local na pilha: `abStack_28[32]`, usada como bitmap de 256 bits.
- Offsets relevantes são apenas índices internos do bitmap:
  - byte do bitmap: `bVar1 >> 3`;
  - bit dentro do byte: `bVar1 & 7`.

## Chamadas importantes
- Nenhuma chamada de função externa identificada.
- A função é autocontida.

## Pseudocódigo limpo
```c
int strcspn_like(const unsigned char *s, const unsigned char *reject)
{
    unsigned char bitmap[32] = {0};

    /* Marca os caracteres presentes em reject */
    while (*reject != 0) {
        unsigned char c = *reject++;
        bitmap[c >> 3] |= (unsigned char)(1 << (c & 7));
    }

    /* Conta bytes iniciais de s que não estão no conjunto */
    int count = -1;
    while (1) {
        count++;
        unsigned char c = *s;
        if (c == 0) {
            return count;
        }
        s++;
        if ((bitmap[c >> 3] >> (c & 7)) & 1) {
            return count;
        }
    }
}
```