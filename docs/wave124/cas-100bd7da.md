# Relatório de tradução — `FUN_100bd7da`

## Nome provável

`FUN_100bd7da` — provável rotina de inicialização/configuração de um recurso dependente de dois handles/objetos (inferência: contexto de áudio/mixer não confirmado pelos símbolos disponíveis).

## Parâmetros

- `param_1`: `int` — primeiro handle/ponteiro de objeto; deve ser não nulo.
- `param_2`: `int` — segundo handle/ponteiro de objeto; deve ser não nulo.

Observação: a função não acessa campos diretamente; os parâmetros são repassados a outras rotinas (inferência de que são handles/estruturas opacas).

## Passo a passo

1. Verifica se `param_1 != 0` e `param_2 != 0`.
2. Se ambos forem válidos:
   1. Chama `FUN_100bd7bf()` — provável preparação/reinicialização de estado global (inferência).
   2. Chama `FUN_100bd302(param_1, param_2, _DAT_101031f8)` — provável configuração inicial usando o global em `0x101031f8`.
   3. Prepara `iVar1 = param_1`.
   4. Prepara `uVar2` como valor de 64 bits formado por `0xb18f` na parte alta e `param_2` na parte baixa (artefato do decompilador; inferência de empacotamento para chamada).
   5. Chama `FUN_100bd353()` — provável bloqueio/atualização de estado (inferência).
   6. Chama `FUN_100bd23c(...)` com constantes numéricas e os valores preparados.
   7. Chama `FUN_100bd134(param_1, param_2, ...)` passando oito globais consecutivos.
3. Retorna sem valor.

## Globais e estruturas

Globais lidos:

- `_DAT_101031f8` em `0x101031f8` — valor passado para `FUN_100bd302`; provável `double` (inferência pelo padrão `_DAT_` e espaçamento).
- `_DAT_101031b8` em `0x101031b8`
- `_DAT_101031c0` em `0x101031c0`
- `_DAT_101031c8` em `0x101031c8`
- `_DAT_101031d0` em `0x101031d0`
- `_DAT_101031d8` em `0x101031d8`
- `_DAT_101031e0` em `0x101031e0`
- `_DAT_101031e8` em `0x101031e8`
- `_DAT_101031f0` em `0x101031f0`

Esses oito valores estão espaçados de 8 bytes, sugerindo um bloco de oito valores de 64 bits, provavelmente `double` (inferência). Nenhum offset de campo de estrutura é acessado diretamente nesta função.

## Chamadas importantes

- `FUN_100bd7bf()` — preparação/reinicialização global (inferência).
- `FUN_100bd302(param_1, param_2, _DAT_101031f8)` — configuração inicial com global de `0x101031f8`.
- `FUN_100bd353()` — provável sincronização/bloqueio (inferência).
- `FUN_100bd23c(param_1, param_2, 0x7a26, 0x8084, 64000, 33000, 30000, 60000, 15000, 6000, param_1, valor64)` — configuração principal com constantes numéricas.
- `FUN_100bd134(param_1, param_2, _DAT_101031b8, _DAT_101031c0, _DAT_101031c8, _DAT_101031d0, _DAT_101031d8, _DAT_101031e0, _DAT_101031e8, _DAT_101031f0)` — aplicação dos oito globais.

## Pseudocódigo limpo

```c
void FUN_100bd7da(int param_1, int param_2)
{
    if (param_1 != 0 && param_2 != 0) {
        FUN_100bd7bf();

        FUN_100bd302(param_1, param_2, _DAT_101031f8);

        int iVar1 = param_1;
        unsigned long long uVar2 = ((unsigned long long)0xb18fu << 32) | (unsigned int)param_2;

        FUN_100bd353();

        FUN_100bd23c(
            param_1,
            param_2,
            0x7a26,
            0x8084,
            64000,
            33000,
            30000,
            60000,
            15000,
            6000,
            iVar1,
            uVar2
        );

        FUN_100bd134(
            param_1,
            param_2,
            _DAT_101031b8,
            _DAT_101031c0,
            _DAT_101031c8,
            _DAT_101031d0,
            _DAT_101031d8,
            _DAT_101031e0,
            _DAT_101031e8,
            _DAT_101031f0
        );
    }
}
```