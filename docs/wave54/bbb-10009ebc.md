# Relatório de função decompilada

## Nome provável
`EntityParent` (inferência) — associa uma entidade a uma entidade pai, com opção de preservar transformação global/local.

## Assinatura observada
```c
void FUN_10009ebc(int *param_1, char *param_2, int param_3)
```

- `param_1`: ponteiro para a entidade filha (`int *`).
- `param_2`: ponteiro para a entidade pai (`char *`, provavelmente tipo opaco/erased).
- `param_3`: flag de modo de parentesco (`int`), provavelmente `global` (inferência).

## Comportamento passo a passo

1. Se `DAT_100fa7ec != '\0'` (flag global de validação/depuração, inferência):
   - Chama `FUN_10007604(param_1)`.
   - Chama `FUN_10006f81(param_2)`.
   - Percorre a cadeia de pais a partir de `param_2` usando `FUN_10044c20()`.
   - Se encontrar `param_1` nessa cadeia, lança exceção com a mensagem `s_Entity_cannot_be_parented_to_its_100dee60` ("Entity cannot be parented to its ..."), evitando ciclo de parentesco.

2. Obtém o pai atual via `FUN_10044c20()` (inferência: pai atual de `param_1`).

3. Se o pai atual for diferente de `param_2`:
   - Se `param_3 == 0`:
     - Define o novo pai com `FUN_10044c40(param_2)`.
     - Chama o método virtual no slot `+8` de `param_1` (`(**(code **)(*param_1 + 8))()`).
     - Se o retorno for diferente de `0`, chama `FUN_10046c80()`.
   - Se `param_3 != 0`:
     - Copia 12 valores `undefined4` de `FUN_100449f0()` para `local_34` (inferência: matriz/transformação 3x4).
     - Define o novo pai com `FUN_10044c40(param_2)`.
     - Aplica/restaura a transformação salva com `FUN_10045990(local_34)`.

4. Retorna.

## Globais e estruturas observadas

- `DAT_100fa7ec`: flag global de byte; quando ativa, executa validações e checagem de ciclo.
- `s_Entity_cannot_be_parented_to_its_100dee60`: string de erro usada na exceção.
- `local_34[12]`: buffer local de 12 `undefined4`, provavelmente matriz 3x4 ou transformação (inferência).
- Vtable: método no offset `*param_1 + 8` é chamado; sem nome confirmado no trecho.

## Chamadas importantes

- `FUN_10007604(param_1)`: validação/preparação da entidade filha (inferência).
- `FUN_10006f81(param_2)`: validação/preparação da entidade pai (inferência).
- `FUN_10044c20()`: obtenção de pai/cadeia de pais (inferência).
- `FUN_10044c40(param_2)`: definição do novo pai (inferência).
- `FUN_100449f0()`: obtenção de transformação atual (inferência).
- `FUN_10045990(local_34)`: aplicação/restauração de transformação (inferência).
- `FUN_10046c80()`: atualização/recálculo pós-parentesco (inferência).
- `__CxxThrowException_8(...)`: lançamento de exceção C++.

## Pseudocódigo limpo

```c
void EntityParent(Entity *child, Entity *parent, int globalFlag)
{
    if (g_validationEnabled) {
        ValidateEntity(child);
        ValidateEntity(parent);

        Entity *current = parent;
        while (current != NULL) {
            if (current == child) {
                throw "Entity cannot be parented to itself/its descendant";
            }
            current = GetParent(current);
        }
    }

    Entity *currentParent = GetParent(child);

    if (currentParent != parent) {
        if (globalFlag == 0) {
            SetParent(child, parent);

            if (child->vtable[1]() != 0) { // slot +8
                UpdateAfterParentChange();
            }
        } else {
            Matrix3x4 savedTransform;
            savedTransform = GetCurrentTransform(child);

            SetParent(child, parent);

            ApplyTransform(child, savedTransform);
        }
    }
}
```