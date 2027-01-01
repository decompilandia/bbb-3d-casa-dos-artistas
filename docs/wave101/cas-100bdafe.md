# Relatório de tradução — `FUN_100bdafe`

## Nome provável
`LoadMeshIntoEntity` / inicializador de mesh em entidade (inferência). A função parece preparar/carregar dados de mesh para uma entidade já existente, opcionalmente associando um nome.

## Assinatura observada
```c
void FUN_100bdafe(int param_1, int param_2, int param_3, int param_4, int param_5)
```

## Parâmetros (inferência)
- `param_1`: contexto/mundo/scene (inferência), usado nas chamadas internas e no offset `+0x188`.
- `param_2`: entidade/mesh alvo (inferência).
- `param_3`: fonte de dados/mesh/arquivo de origem (inferência); se não for `0`, dispara o carregamento.
- `param_4`: parâmetro auxiliar (inferência), possivelmente flags, contagem ou tamanho; também é armazenado em `param_2 + 0x16`.
- `param_5`: nome/etiqueta opcional (inferência), copiado para `param_2 + 0x50`.

## Passo a passo
1. Valida que `param_1` e `param_2` são diferentes de `0`.
2. Se `param_3 != 0`:
   - chama `FUN_100b5da1(param_1, param_2, 0x2000, 0)`;
   - obtém um handle/ponteiro via `FUN_100b1aa8(param_1, param_4)`;
   - armazena esse handle em `param_2 + 0x4c`;
   - armazena o mesmo handle em `param_1 + 0x188`;
   - chama `FUN_10099c40(handle, param_3, param_4)`;
   - ativa o bit `0x2000` em `param_2 + 0xb8`.
3. Se `param_5 != 0`:
   - chama `FUN_10099c40(param_2 + 0x50, param_5, 10)`;
   - se `param_4 == 0`, define `param_4 = 1`.
4. Ativa o bit `0x10` em `param_2 + 0x08`.
5. Armazena `param_4` truncado para 16 bits em `param_2 + 0x16`.

## Globais / estruturas (offsets observados)
- `param_1 + 0x188`: handle/ponteiro atual de mesh no contexto (inferência).
- `param_2 + 0x08`: flags da entidade (inferência).
- `param_2 + 0x16`: campo de 16 bits, possivelmente contagem/flags/parâmetro (inferência).
- `param_2 + 0x4c`: handle/ponteiro de dados de mesh da entidade (inferência).
- `param_2 + 0x50`: buffer de nome/etiqueta da entidade (inferência).
- `param_2 + 0xb8`: flags adicionais da entidade (inferência).

Constantes observadas:
- `0x2000`
- `0x10`
- `10`

## Chamadas importantes
- `FUN_100b5da1(param_1, param_2, 0x2000, 0)` — preparação/inicialização relacionada ao carregamento (inferência).
- `FUN_100b1aa8(param_1, param_4)` — obtenção/criação de handle de mesh (inferência).
- `FUN_10099c40(dest, src, n)` — cópia/atribuição de dados ou string (inferência), usada tanto para dados de mesh quanto para nome.

## Pseudocódigo limpo
```c
void LoadMeshIntoEntity(int context, int entity, int source, int param, int name)
{
    if (context == 0 || entity == 0) {
        return;
    }

    if (source != 0) {
        PrepareMeshLoad(context, entity, 0x2000, 0);

        void *meshHandle = CreateOrLoadMeshHandle(context, param);
        *(void **)(entity + 0x4C) = meshHandle;
        *(void **)(context + 0x188) = meshHandle;

        CopyOrAssignMeshData(meshHandle, source, param);

        *(unsigned int *)(entity + 0xB8) |= 0x2000;
    }

    if (name != 0) {
        CopyOrAssignName(entity + 0x50, name, 10);

        if (param == 0) {
            param = 1;
        }
    }

    *(unsigned int *)(entity + 0x08) |= 0x10;
    *(unsigned short *)(entity + 0x16) = (unsigned short)param;
}
```