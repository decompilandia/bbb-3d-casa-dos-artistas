# Relatório de tradução — `FUN_1008d1ab`

## Nome provável (inferência)
Carregador de malha/modelo 3D (equivalente interno a `LoadMesh`/`LoadAnimMesh`), com tentativa sequencial de vários formatos/parsers.

## Assinatura observada
```c
int FUN_1008d1ab(undefined4 param_1, undefined4 param_2, undefined4 param_3)
```
- Retorno: ponteiro para objeto/malha carregada, ou `0` em falha.
- Parâmetros: três valores opacos (`undefined4`), provavelmente nome/caminho, flags/contexto e objeto pai (inferência).

## Comportamento passo a passo
1. Verifica flag em `PTR_DAT_100e885c + 0x20`.
   - Se for `'\0'`, define `DAT_100feaf4 = 2` e retorna `0`.
2. Caso contrário, chama `FUN_10092077(param_1, param_2, param_3)` para abrir/ler/preparar os dados de entrada.
   - Se retornar `0`, define `DAT_100feaf4 = 9` e retorna `0`.
3. Aloca/cria objeto base com `FUN_1008cedb()`.
   - Se retornar `0`, define `DAT_100feaf4 = 0xc` e retorna `0`.
4. Define `DAT_100feaf4 = 10`.
5. Tenta carregar usando parsers em cascata:
   - `FUN_1009e725(obj, dados)`
   - se falhar e status ainda `10`: `FUN_1009d2d9(obj, dados)`
   - se falhar e status ainda `10`: `FUN_1009ba27(obj, dados)`
   - se falhar e status ainda `10`: `FUN_10099545(obj, dados)`
   - se falhar e status ainda `10`: `FUN_10092a46(obj, param_1, dados)`
6. Libera os dados de entrada com `FUN_100921f4(dados)`.
7. Salva o status atual em variável local (`iVar3 = DAT_100feaf4`).
8. Se nenhum parser teve sucesso (`cVar2 == '\0'`):
   - destrói o objeto com `FUN_1008d301(obj)`;
   - retorna `0` com `DAT_100feaf4` restaurado.
9. Se houve sucesso:
   - se `obj + 0x118 == 0`, retorna `obj`;
   - se `obj + 0x13c < 1`, retorna `obj`;
   - caso contrário, percorre o array apontado por `obj + 0x118`, com quantidade em `obj + 0x13c`, e para cada elemento não nulo define byte em `elemento + 0x140 = 1`.
10. Restaura `DAT_100feaf4` e retorna `obj` ou `0`.

## Globais / estruturas observadas
- `PTR_DAT_100e885c`: ponteiro global para contexto/estado do engine (inferência).
  - offset `+0x20`: `char` de prontidão/inicialização gráfica (inferência). Se zero, erro `2`.
- `DAT_100feaf4`: global de status/código de erro ou estado da operação (inferência).
  - valores observados: `2`, `9`, `10`, `0xc`.
- Objeto retornado (`iVar4`):
  - offset `+0x118`: ponteiro para array de subobjetos/children (inferência).
  - offset `+0x13c`: quantidade de elementos desse array (inferência).
  - cada elemento do array:
    - offset `+0x140`: byte de flag, definido como `1` após carga bem-sucedida (inferência).

## Chamadas importantes
- `FUN_10092077(param_1, param_2, param_3)`: abertura/leitura/preparação dos dados de entrada; retorna handle/dados ou `0`.
- `FUN_1008cedb()`: criação/alocação do objeto base; retorna objeto ou `0`.
- `FUN_1009e725(obj, dados)`: parser/formato 1.
- `FUN_1009d2d9(obj, dados)`: parser/formato 2.
- `FUN_1009ba27(obj, dados)`: parser/formato 3.
- `FUN_10099545(obj, dados)`: parser/formato 4.
- `FUN_10092a46(obj, param_1, dados)`: parser/formato 5, usa também `param_1`.
- `FUN_100921f4(dados)`: liberação/fechamento dos dados de entrada.
- `FUN_1008d301(obj)`: destruição/liberação do objeto em caso de falha.

## Pseudocódigo limpo
```c
int carregar_modelo(undefined4 param_1, undefined4 param_2, undefined4 param_3)
{
    if (PTR_DAT_100e885c[0x20] == '\0') {
        DAT_100feaf4 = 2;
        return 0;
    }

    void *dados = FUN_10092077(param_1, param_2, param_3);
    if (dados == 0) {
        DAT_100feaf4 = 9;
        return 0;
    }

    void *obj = FUN_1008cedb();
    if (obj == 0) {
        DAT_100feaf4 = 0xc;
        return 0;
    }

    DAT_100feaf4 = 10;

    char ok = FUN_1009e725(obj, dados);
    if (!ok && DAT_100feaf4 == 10) {
        ok = FUN_1009d2d9(obj, dados);
    }
    if (!ok && DAT_100feaf4 == 10) {
        ok = FUN_1009ba27(obj, dados);
    }
    if (!ok && DAT_100feaf4 == 10) {
        ok = FUN_10099545(obj, dados);
    }
    if (!ok && DAT_100feaf4 == 10) {
        ok = FUN_10092a46(obj, param_1, dados);
    }

    FUN_100921f4(dados);

    int status_salvo = DAT_100feaf4;

    if (!ok) {
        FUN_1008d301(obj);
        obj = 0;
    }

    if (obj == 0) {
        DAT_100feaf4 = status_salvo;
        return 0;
    }

    if (*(int *)((char *)obj + 0x118) == 0) {
        DAT_100feaf4 = status_salvo;
        return (int)obj;
    }

    if (*(int *)((char *)obj + 0x13c) < 1) {
        DAT_100feaf4 = status_salvo;
        return (int)obj;
    }

    for (int i = 0; i < *(int *)((char *)obj + 0x13c); i++) {
        int *array = *(int **)((char *)obj + 0x118);
        int elemento = array[i];
        if (elemento != 0) {
            *(unsigned char *)(elemento + 0x140) = 1;
        }
    }

    DAT_100feaf4 = status_salvo;
    return (int)obj;
}
```