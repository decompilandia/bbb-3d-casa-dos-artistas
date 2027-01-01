# Relatório de Função Decompilada

## Nome provável
`GetFloatField_270` / getter de campo float no offset `0x270` (inferência: nome real desconhecido; função é um accessor puro).

## Assinatura
```c
float __fastcall GetField270(void *obj);   // retorna float (long double no ABI)
```
- Convenção: `__fastcall` (primeiro argumento em registrador, tipicamente ECX).
- Parâmetro: `param_1` — ponteiro para estrutura/objeto (inferência: entidade/objeto Blitz3D).
- Retorno: valor `float` lido do campo, promovido a `float10` (long double) pelo ABI.

## Passo a passo
1. Recebe ponteiro `param_1` (objeto).
2. Calcula endereço `param_1 + 0x270` (offset 624 bytes).
3. Lê 4 bytes como `float`.
4. Converte/promove para `float10` (long double) e retorna.
5. Nenhuma chamada, alocação ou efeito colateral — função folha (leaf).

## Globais / Estruturas
- Estrutura apontada por `param_1`: campo em offset `0x270` (624) do tipo `float` (4 bytes). Sem nome conhecido (inferência: pode ser posição X, escala, rotação, cor, etc. em entidades Blitz3D).
- Nenhuma global acessada.

## Chamadas importantes
- Nenhuma (função leaf).

## Pseudocódigo limpo
```c
float GetField_0x270(void *obj)
{
    return *(float *)((char *)obj + 0x270);
}
```