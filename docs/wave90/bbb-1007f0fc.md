# Relatório de função decompilada

## Nome provável
`FUN_1007f0fc` — provável rotina de desenho/renderização de imagem ou sprite (inferência).

## Assinatura lógica inferida
```c
double FUN_1007f0fc(
    void* param_1,          // handle/objeto principal (inferência)
    int param_2,            // índice/frame/entrada a resolver (inferência)
    int param_3,            // campo da estrutura (inferência)
    int param_4,            // campo da estrutura (inferência)
    int param_5,            // campo da estrutura (inferência)
    int param_6,            // campo da estrutura (inferência)
    double param_7_8,       // valor double passado em dois registradores/words (inferência)
    int param_9             // parâmetro de configuração/cor/modo (inferência)
);
```

## Parâmetros
- `param_1`: handle ou objeto usado pela rotina; é liberado/limpo em casos de falha (inferência).
- `param_2`: entrada resolvida por `FUN_1007f1ac`; se o resultado for `0`, a operação não prossegue (inferência).
- `param_3` a `param_6`: valores copiados para a estrutura passada a `FUN_100c4f96` (inferência: coordenadas, dimensões ou parâmetros de desenho).
- `param_7` + `param_8`: representam um único `double`, preservado e retornado pela função (inferência).
- `param_9`: passado para `FUN_1007f385` junto com `0xffff` (inferência: cor, alpha, modo ou estado de renderização).

## Passo a passo
1. Resolve `param_2` chamando `FUN_1007f1ac(param_2)`.
2. Se o resultado for diferente de zero:
   - Monta uma estrutura local com `param_1`, o resultado da resolução, `param_3`, `param_4`, `param_5`, `param_6` e o `double` formado por `param_7`/`param_8`.
   - Chama `FUN_1007f385(param_9, 0xffff)`.
   - Chama `FUN_100c4f96(&estrutura_local)`.
   - Se o retorno for `0`, chama `FUN_1007f184(param_1)` (inferência: limpeza/liberação em falha).
   - Retorna o `double` original (`param_7`/`param_8`).
3. Se o resultado da resolução for zero:
   - Chama `FUN_1007f385(param_9, 0xffff)`.
   - Chama `FUN_1007f184(param_1)`.
   - Retorna o `double` original (`param_7`/`param_8`).

## Estrutura local / offsets
Base: `&local_24`.

| Offset | Campo | Origem / observação |
|---:|---|---|
| `+0x00` | `param_1` | handle/objeto principal |
| `+0x04` | resultado de `FUN_1007f1ac(param_2)` | ponteiro/frame resolvido; se zero, falha |
| `+0x08` | `param_3` | valor copiado |
| `+0x0C` | `param_4` | valor copiado |
| `+0x10` | `param_5` | valor copiado |
| `+0x14` | `param_6` | valor copiado |
| `+0x18` | `param_7`/`param_8` | `double` preservado e retornado |
| Tamanho aproximado | 32 bytes (`0x20`) | inferência a partir dos locais |

## Chamadas importantes
- `FUN_1007f1ac(param_2)`: resolve/valida `param_2`; retorno zero indica falha (inferência).
- `FUN_1007f385(param_9, 0xffff)`: configura estado/cor/modo usando `param_9` e constante `0xFFFF` (inferência).
- `FUN_100c4f96(&local_24)`: processa a estrutura montada; retorno `0` parece indicar falha/ausência de processamento (inferência).
- `FUN_1007f184(param_1)`: limpeza/liberação do recurso associado a `param_1` (inferência).

## Pseudocódigo limpo
```c
double FUN_1007f0fc(void* obj, int index, int a, int b, int c, int d,
                    double value, int config)
{
    struct {
        void* obj;          // +0x00
        void* resolved;     // +0x04
        int a;              // +0x08
        int b;              // +0x0C
        int c;              // +0x10
        int d;              // +0x14
        double value;       // +0x18
    } data;

    data.resolved = FUN_1007f1ac(index);

    if (data.resolved != 0) {
        data.obj = obj;
        data.a = a;
        data.b = b;
        data.c = c;
        data.d = d;
        data.value = value;

        FUN_1007f385(config, 0xffff);

        if (FUN_100c4f96(&data) == 0) {
            FUN_1007f184(obj); // inferência: limpeza em falha
        }

        return value;
    }

    FUN_1007f385(config, 0xffff);
    FUN_1007f184(obj); // inferência: limpeza em falha

    return value;
}
```