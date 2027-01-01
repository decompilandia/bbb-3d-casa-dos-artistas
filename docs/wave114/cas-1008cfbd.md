# Relatório de tradução — `FUN_1008cfbd`

## Nome provável
Rotina de carregamento/validação de recurso indexado por `param_2` (inferência). O nome original não está disponível no decompilado.

## Assinatura observada
```c
int FUN_1008cfbd(undefined4 param_1, uint param_2)
```

## Parâmetros
- `param_1`: entrada opaca, provavelmente ponteiro/identificador de arquivo ou string de caminho (inferência).
- `param_2`: valor de seleção/opções (`uint`); o bit 2 (`0x4`) é tratado separadamente do restante.

## Retorno
- `int`: handle/ponteiro do recurso carregado em sucesso; `0` em falha ou descarte.

## Passo a passo
1. Inicializa `iVar4 = 0`.
2. Se `DAT_10100e4c != 0`, percorre o array global começando em `DAT_10100e4c`.
3. Compara cada entrada com `param_2 & 0xfffffffb`, ou seja, `param_2` com o bit 2 limpo.
4. Se encontrar correspondência, interrompe a busca; caso contrário, avança até encontrar terminador `0`.
5. Se a entrada encontrada for diferente de zero, chama `FUN_1009cc11(param_1, valor_paralelo[iVar4])`.
6. Se o resultado for diferente de zero:
   - Se `param_2 & 4 == 0`, retorna o recurso.
   - Caso contrário, chama `FUN_1009b2b5(recurso, 0, 2)`.
   - Se essa chamada retornar `0`, retorna o recurso.
   - Se retornar diferente de zero, chama `FUN_1009afda(recurso)` e retorna `0`.
7. Se não houver entrada válida ou o carregamento falhar, retorna `0`.

## Globais / estruturas e offsets
- `DAT_10100e4c`: array de `uint`, terminado em `0`, usado como lista de chaves/valores aceitos para seleção.
- `(&DAT_10100e4c)[iVar4]`: entrada selecionada do array acima.
- `0x10113710`: array paralelo de `undefined4`, acessado por `iVar4 * 4 + 0x10113710`; fornece o segundo argumento para `FUN_1009cc11`.
- `iVar4`: índice usado em ambos os arrays.

## Chamadas importantes
- `FUN_1009cc11(param_1, *(undefined4 *)(iVar4 * 4 + 0x10113710))`: provável rotina de criação/carregamento do recurso (inferência).
- `FUN_1009b2b5(iVar4, 0, 2)`: provável validação/ajuste pós-carregamento quando o bit 2 está ativo (inferência).
- `FUN_1009afda(iVar4)`: provável liberação/destruição do recurso em caso de falha/validação (inferência).

## Pseudocódigo limpo
```c
int carregar_recurso(void *entrada, uint opcoes)
{
    int indice = 0;

    if (DAT_10100e4c != 0) {
        uint *p = &DAT_10100e4c;
        uint valor = DAT_10100e4c;

        do {
            if (valor == (opcoes & 0xfffffffb)) {
                break;
            }
            valor = p[1];
            p++;
            indice++;
        } while (valor != 0);
    }

    if ((&DAT_10100e4c)[indice] != 0) {
        int recurso = FUN_1009cc11(
            entrada,
            *(int *)(indice * 4 + 0x10113710)
        );

        if (recurso != 0) {
            if ((opcoes & 4) == 0) {
                return recurso;
            }

            int resultado = FUN_1009b2b5(recurso, 0, 2);
            if (resultado == 0) {
                return recurso;
            }

            FUN_1009afda(recurso);
        }
    }

    return 0;
}
```