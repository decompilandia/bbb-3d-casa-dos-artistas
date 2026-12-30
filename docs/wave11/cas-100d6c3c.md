# Relatório de tradução: `FUN_100d6c3c`

## Nome provável (inferência)
`AtualizarIluminacaoEntidade` / `Entity_UpdateLighting`

Função que atualiza cache de iluminação de uma entidade com base nas luzes globais e, em seguida, aplica essa iluminação por chamadas diretas ou callbacks da vtable.

## Parâmetros
- `param_1` / `e`: ponteiro para estrutura de entidade/objeto do jogo.
- `param_2` / `useCallbacks`: flag de modo de aplicação.
  - `0`: usa funções diretas `FUN_100d01ea` e `FUN_100d025b`.
  - `!= 0`: usa callbacks da vtable nos offsets `+0x194`, `+0x19c`, `+0x1a0`.

## Passo a passo
1. Se `e+0x5c == 0`, retorna sem fazer nada.
2. Se o bit `0x20` de `e+0x41` estiver ligado, define cache de luz cheia:
   - `e+0x78 = 255`
   - `e+0x7c = 1.0f`
   - retorna.
3. Se o bit `0x20` de `e+0x3c` estiver ligado, ou se o objeto apontado por `e+0x5c` tiver bit `0x40` em `+0x124`, retorna sem atualizar.
4. Inicializa:
   - `intensity = 1.0`
   - `maxDist = 0`
   - `lightValue = 0x80`
   - `i = 0`
5. Loop enquanto `i < g_lightCount` (`DAT_1011b9d4`):
   - Calcula vetor entre posição da entidade (`e+0x44`, `e+0x48`, `e+0x4c`) e posição da luz atual (`g_lights[i]`).
   - Calcula distância `dist = sqrt(somaQuadrados)`.
   - Se houver apenas uma luz e a condição global `g_someFloat < g_lightParam` for verdadeira:
     - Calcula uma segunda distância usando `e+0x50..+0x58` e `g_lights2[i]`.
     - Ajusta `intensity` por fórmula de atenuação/correção.
   - Se `intensity < g_minIntensity`, define `intensity = 1e-5`.
   - Converte `dist` para inteiro e mantém o maior valor em `maxDist`.
   - Se houver apenas uma luz, recalcula `lightValue` a partir da distância (inferência: conversão de `dist`).
   - `i++`, avançando `0xc` bytes na tabela de luzes.
6. Grava cache:
   - `e+0x78 = maxDist`
   - `e+0x7c = intensity`
7. Calcula `color = (g_scene+0x10 * e+0x1c) / 255`.
8. Se `useCallbacks == 0`:
   - `FUN_100d01ea(e, color)`
   - `FUN_100d025b(e, lightValue, 0)`
9. Caso contrário:
   - callback `+0x194(e, e+0x20)`
   - callback `+0x19c(e, color)`
   - callback `+0x1a0(e, lightValue, 0)`

## Globais e estruturas (offsets inferidos)
- `DAT_1011b9d4`: quantidade de luzes globais.
- `DAT_10137a90`: tabela de posições das luzes, stride `0xc` (3 floats por luz).
- `DAT_10137af0`: segunda tabela de vetores/posições usada no caso de uma única luz.
- `DAT_1011b9c8`: parâmetro global usado na condição de correção de iluminação.
- `DAT_1011b9cc`: divisor usado no cálculo de `intensity`.
- `_DAT_1010395c`: constante numeradora do cálculo de `intensity`.
- `_DAT_10103598`: limiar mínimo para `intensity`.
- `_DAT_10100498`: constante comparada com `DAT_1011b9c8`.
- `PTR_DAT_1011b8c4`: ponteiro para contexto/cena; `+0x10` usado no cálculo de cor.
- Entidade:
  - `+0x1c`: valor usado na cor/alpha final.
  - `+0x20`: parâmetro passado ao callback `+0x194`.
  - `+0x3c`: flags; bit `0x20` desativa atualização.
  - `+0x41`: flags; bit `0x20` força luz máxima.
  - `+0x44`, `+0x48`, `+0x4c`: posição da entidade.
  - `+0x50`, `+0x54`, `+0x58`: campo usado no cálculo secundário de distância.
  - `+0x5c`: ponteiro para objeto/estrutura associada; se zero, função retorna.
  - `+0x5c + 0x124`: flags do objeto associado; bit `0x40` desativa atualização.
  - `+0x78`: cache de distância/intensidade inteira da luz.
  - `+0x7c`: cache de fator de intensidade float.
  - `+0x194`, `+0x19c`, `+0x1a0`: ponteiros de callback da vtable.

## Chamadas importantes
- `FUN_100f8bd4`: provável `sqrt`/raiz quadrada usada para distâncias.
- `__ftol`: conversão de float/double para inteiro; uso exato ambíguo no decompilado.
- `FUN_100d01ea`: aplicação direta de cor/iluminação.
- `FUN_100d025b`: aplicação direta de valor de luz.
- Callbacks da vtable:
  - `+0x194`
  - `+0x19c`
  - `+0x1a0`

## Pseudocódigo limpo
```c
void UpdateEntityLighting(Entity *e, int useCallbacks)
{
    if (e->field_5c == NULL)
        return;

    if (e->flags_41 & 0x20) {
        e->lightLevel_78 = 255;
        e->lightScale_7c = 1.0f;
        return;
    }

    if ((e->flags_3c & 0x20) ||
        (e->field_5c->flags_124 & 0x40)) {
        return;
    }

    float intensity = 1.0f;
    int maxDist = 0;
    int lightValue = 0x80;
    int i = 0;

    while (i < g_lightCount) {
        float dx = e->pos.x - g_lights[i].x;
        float dy = e->pos.y - g_lights[i].y;
        float dz = e->pos.z - g_lights[i].z;
        float dist = sqrtf(dx*dx + dy*dy + dz*dz);

        if (g_someFloat < g_lightParam && g_lightCount == 1) {
            float dx2 = (e->pos.x - e->field_50) - g_lights2[i].x;
            float dy2 = (e->pos.y - e->field_54) - g_lights2[i].y;
            float dz2 = (e->pos.z - e->field_58) - g_lights2[i].z;
            float dist2 = sqrtf(dx2*dx2 + dy2*dy2 + dz2*dz2);

            intensity = (CONST_A / g_divisor -
                        (dist - dist2) * g_lightParam) /
                       (CONST_A / g_divisor);
        }

        if (intensity < g_minIntensity)
            intensity = 1e-5f;

        int distInt = (int)dist; // inferência
        if (maxDist < distInt)
            maxDist = distInt;

        if (g_lightCount == 1) {
            lightValue = (int)dist; // inferência
        }

        i++;
    }

    e->lightLevel_78 = maxDist;
    e->lightScale_7c = intensity;

    int color = (g_scene->field_10 * e->field_1c) / 255;

    if (useCallbacks == 0) {
        ApplyColorDirect(e, color);
        ApplyLightDirect(e, lightValue, 0);
    } else {
        e->vtable_194(e, e->field_20);
        e->vtable_19c(e, color);
        e->vtable_1a0(e, lightValue, 0);
    }
}
```

## Observações de inferência
- Os nomes de funções, campos e globais são inferidos a partir do comportamento e offsets.
- O uso exato de `__ftol()` é ambíguo no decompilado; foi assumido como conversão da distância para inteiro.
- `param_1` é reutilizado internamente como variável inteira `lightValue`; isso é uma reatribuição local no código original, não uma mudança do parâmetro original após retorno.
- A fórmula de `intensity` pode representar atenuação ou correção de iluminação para o caso de uma única luz, mas a semântica exata depende de constantes não nomeadas.