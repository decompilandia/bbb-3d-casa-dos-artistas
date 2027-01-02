# Relatório de Função Decompilada

## Nome provável
`IsFlagBit0Set` / `GetBit0Flag` (inferência) — função de consulta de bit 0 de um campo de flags em estrutura de objeto/entidade.

## Assinatura
```c
byte FUN_100ef6a9(int *param_1);
```
- **param_1**: ponteiro para um ponteiro/inteiro que aponta para uma estrutura/objeto (inferência: handle/instância de entidade Blitz3D).
- **retorno**: `byte` — valor 0 ou 1 (bit 0 do byte lido).

## Passo a passo
1. Desreferencia `param_1`, obtendo um inteiro tratado como ponteiro para a estrutura base (`*param_1`).
2. Avança 5 bytes a partir dessa base (`+ 5`), acessando um campo de 1 byte (offset 5 da estrutura).
3. Lê o byte nessa posição.
4. Aplica máscara `& 1`, isolando o bit menos significativo.
5. Retorna o resultado (0 ou 1).

## Globais / Estruturas (offsets)
- **Offset +5** da estrutura apontada por `*param_1`: campo de 1 byte interpretado como flags/status, cujo bit 0 é consultado.
- Não há globais explícitas; acesso indireto via ponteiro duplo (inferência: handle/objeto Blitz3D).

## Chamadas importantes
- Nenhuma chamada de função interna; operação puramente de leitura de memória + máscara de bits.

## Pseudocódigo limpo
```c
byte IsBit0FlagSet(int *handle) {
    // handle aponta para um ponteiro para a estrutura do objeto
    unsigned char *obj = (unsigned char *)(*handle);
    return obj[5] & 1;  // retorna 1 se bit 0 estiver setado
}
```

## Observações
- A função é um getter booleano de um flag de 1 bit (inferência: pode representar visibilidade, ativação, habilitação, etc., dependendo da estrutura Blitz3D associada).
- O uso de ponteiro duplo (`int *`) sugere que `param_1` é um handle/indireção típica de objetos gerenciados pelo runtime Blitz3D (inferência).