# Relatório de tradução — `FUN_1007b7db`

## Nome provável
`FreeSound` / `DeleteSound` (inferência): rotina de liberação de um objeto de som e de seus sub-recursos, seguida da limpeza da referência global associada.

## Parâmetros
- `param_1` (`int`): ponteiro/handle do objeto de som a liberar. Pode ser `0`; nesse caso a função tenta obter o objeto atual a partir do contexto global `DAT_100e56a8` (inferência).

## Comportamento passo a passo
1. Verifica se o contexto global `DAT_100e56a8` é diferente de `-1`.
   - Se for `-1`, a função retorna sem fazer nada.
2. Determina o objeto a liberar:
   - Se `param_1 != 0`, usa o valor recebido.
   - Caso contrário, chama o ponteiro de função global `DAT_100d11a0(DAT_100e56a8)` para obter o objeto atual.
   - Se o objeto resultante for `0`, pula a liberação do objeto, mas ainda executa a limpeza da referência global.
3. Se houver objeto válido, libera os sub-recursos apontados pelos offsets:
   - `+0x24`
   - `+0x28`
   - `+0x30`
   - `+0x38`
   - `+0x40`
   - `+0x44`
   - `+0x50`, somente se for diferente de `&DAT_100e8378` (inferência: evita liberar um buffer/ponteiro padrão ou compartilhado).
4. Libera o próprio objeto com `FUN_10079cd3(param_1)`.
5. Chama `DAT_100d1190(DAT_100e56a8, 0)`, provavelmente para zerar/limpar a referência do som no contexto global (inferência).
6. Retorna.

## Globais e estruturas relevantes
- `DAT_100e56a8`: contexto global de som/áudio; valor `-1` indica estado inválido/inativo (inferência).
- `DAT_100d11a0`: ponteiro de função global usado para obter o objeto de som atual a partir do contexto (inferência).
- `DAT_100d1190`: ponteiro de função global usado para definir/limpar a referência do som no contexto (inferência).
- `DAT_100e8378`: ponteiro padrão/compartilhado comparado com o campo `+0x50`; não é liberado quando igual (inferência).
- Estrutura do objeto de som (offsets observados):
  - `+0x24`: sub-recurso a liberar
  - `+0x28`: sub-recurso a liberar
  - `+0x30`: sub-recurso a liberar
  - `+0x38`: sub-recurso a liberar
  - `+0x40`: sub-recurso a liberar
  - `+0x44`: sub-recurso a liberar
  - `+0x50`: sub-recurso/buffer a liberar, exceto se igual a `DAT_100e8378`

## Chamadas importantes
- `FUN_10079cd3`: rotina de liberação/destruição de objeto ou buffer (inferência).
- `DAT_100d11a0`: obtém o objeto de som atual do contexto global (inferência).
- `DAT_100d1190`: define/limpa a referência do som no contexto global (inferência).

## Pseudocódigo limpo

```c
void FreeSound(int sound)
{
    if (g_soundContext == -1) {
        return;
    }

    if (sound != 0 || (sound = GetSoundFromContext(g_soundContext)) != 0) {
        if (*(int *)(sound + 0x24) != 0) {
            FreeObject(*(int *)(sound + 0x24));
        }
        if (*(int *)(sound + 0x28) != 0) {
            FreeObject(*(int *)(sound + 0x28));
        }
        if (*(int *)(sound + 0x30) != 0) {
            FreeObject(*(int *)(sound + 0x30));
        }
        if (*(int *)(sound + 0x38) != 0) {
            FreeObject(*(int *)(sound + 0x38));
        }
        if (*(int *)(sound + 0x40) != 0) {
            FreeObject(*(int *)(sound + 0x40));
        }
        if (*(int *)(sound + 0x44) != 0) {
            FreeObject(*(int *)(sound + 0x44));
        }
        if (*(void **)(sound + 0x50) != &g_defaultSoundBuffer) {
            FreeObject(*(void **)(sound + 0x50));
        }

        FreeObject(sound);
    }

    SetSoundInContext(g_soundContext, 0);
}
```