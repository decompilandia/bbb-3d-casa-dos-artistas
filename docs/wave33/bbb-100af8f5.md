# Relatório de tradução — `FUN_100af8f5`

## Nome provável
`AcumularComponentesRegistro` / acumulador de floats de registros indexados (inferência).

## Assinatura provável
```c
int FUN_100af8f5(int *obj, float *acumulador, undefined4 chave, int total_floats);
```

## Parâmetros
- `obj` (`int *`): ponteiro para estrutura/objeto contendo metadados e dados float.
- `acumulador` (`float *`): ponteiro para array de floats de saída, atualizado in-place por soma.
- `chave` (`undefined4`): valor passado à função auxiliar `FUN_100af6cb`; provavelmente índice/chave de busca (inferência).
- `total_floats` (`int`): limite total de floats a acumular; o processamento ocorre em blocos de `obj[0]` floats.

## Campos/offsets observados em `obj`
- Offset `0` (`*obj` / `obj[0]`): número de floats por registro, usado como stride e como quantidade de componentes acumulados por iteração.
- Offset `16` (`obj[4]`): ponteiro base para os dados float. O endereço de um registro é calculado como `obj[4] + obj[0] * indice * 4`.

## Chamadas importantes
- `FUN_100af6cb(obj, chave)`: obtém o índice do registro a partir da chave. Retorna `-1` (`0xffffffff`) em caso de falha, fazendo a função retornar `-1`.

## Comportamento passo a passo
1. Inicializa `feitos = 0`.
2. Se `obj[0] < 9`, usa caminho com `switch` sem `break`, causando fallthrough para acumular `obj[0]` componentes por registro.
3. Se `obj[0] >= 9`, usa laço genérico para acumular `obj[0]` componentes por registro.
4. Enquanto `feitos < total_floats`:
   - chama `FUN_100af6cb(obj, chave)`;
   - se retornar `-1`, retorna `-1`;
   - calcula o ponteiro do registro selecionado;
   - soma cada float do registro ao acumulador, avançando o ponteiro de saída;
   - incrementa `feitos` em `obj[0]`.
5. Ao concluir, retorna `0`.

## Observações
- A acumulação é feita por registro completo; se `total_floats` não for múltiplo de `obj[0]`, a última iteração pode ultrapassar o limite (inferência).
- O `switch` com fallthrough é intencional no código decompilado e equivale a um desenrolamento manual para dimensões de 1 a 8 (inferência).
- Se `obj[0]` for `0` e `total_floats > 0`, o laço pode não progredir; assume-se que `obj[0]` é positivo (inferência).

## Pseudocódigo limpo
```c
int AcumularComponentesRegistro(int *obj, float *acumulador,
                               undefined4 chave, int total_floats)
{
    int feitos = 0;

    if (obj[0] < 9) {
        while (feitos < total_floats) {
            int indice = FUN_100af6cb(obj, chave);
            if (indice == -1) {
                return -1;
            }

            float *registro = (float *)(obj[4] + obj[0] * indice * sizeof(float));
            int i = 0;

            switch (obj[0]) {
                case 8:
                    feitos++;
                    i = 1;
                    *acumulador = *registro + *acumulador;
                    acumulador++;
                case 7:
                    feitos++;
                    *acumulador = registro[i] + *acumulador;
                    i++;
                    acumulador++;
                case 6:
                    feitos++;
                    *acumulador = registro[i] + *acumulador;
                    i++;
                    acumulador++;
                case 5:
                    feitos++;
                    *acumulador = registro[i] + *acumulador;
                    i++;
                    acumulador++;
                case 4:
                    feitos++;
                    *acumulador = registro[i] + *acumulador;
                    i++;
                    acumulador++;
                case 3:
                    feitos++;
                    *acumulador = registro[i] + *acumulador;
                    i++;
                    acumulador++;
                case 2:
                    feitos++;
                    *acumulador = registro[i] + *acumulador;
                    i++;
                    acumulador++;
                case 1:
                    feitos++;
                    *acumulador = registro[i] + *acumulador;
                    acumulador++;
            }
        }
    } else {
        while (feitos < total_floats) {
            int indice = FUN_100af6cb(obj, chave);
            if (indice == -1) {
                return -1;
            }

            float *registro = (float *)(obj[4] + obj[0] * indice * sizeof(float));
            int i = 0;

            while (i < obj[0]) {
                float valor = *registro;
                i++;
                registro++;
                feitos++;
                *acumulador = *acumulador + valor;
                acumulador++;
            }
        }
    }

    return 0;
}
```