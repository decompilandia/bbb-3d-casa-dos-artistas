# Relatório de reversão — `FUN_1008beb5`

## Nome provável (inferência)

`InicializarCenaPadraoUmaVez` / `InitDefaultSceneOnce`  
Função de inicialização de objetos globais da cena 3D, executada de forma efetiva apenas na primeira chamada. O contador global `DAT_10113574` controla essa execução única.

## Assinatura observada

```c
undefined4 FUN_1008beb5(void)
```

- Sem parâmetros explícitos no protótipo decompilado.
- Retorna `undefined4`, aparentemente o valor produzido por `FUN_10099a6c()` e salvo em slot local (`EBP-0x14`).
- Usa o frame do chamador via `unaff_EBP` e possui tratamento de exceções SEH (Structured Exception Handling).

## Comportamento passo a passo

1. Chama `FUN_10099a6c()` e salva o valor retornado em `ECX` no slot `EBP-0x14`; esse valor será o retorno final.
2. Define `EBP-0x10 = 0`, usado como ponteiro do objeto em construção para fins de SEH.
3. Chama `FUN_1008cbab()` (inferência: preparação/begin de estado).
4. Lê `DAT_10113574`:
   - se for `< 0`, marca `bVar2 = true` e define `DAT_10113574 = 1`;
   - caso contrário, define `DAT_10113574 = DAT_10113574 + 1`.
5. Chama `FUN_1008cc47()` (inferência: finalização/end de estado).
6. Se `bVar2 == true` (primeira execução), constrói e conecta os objetos globais:
   - constrói três objetos base:
     - `DAT_10133088` via `FUN_1008c25e(&PTR_DAT_10114018)`
     - `DAT_10133030` via `FUN_1008c25e(&DAT_10114038)`
     - `DAT_10133118` via `FUN_1008c25e(&DAT_10114058)`
   - constrói `DAT_10132ff0` a partir de `DAT_10133088` via `FUN_1008c197(&DAT_10133088, 1, 1)`
   - constrói `DAT_101330e0` a partir de `DAT_10133030` via `FUN_1008c079(&DAT_10133030, 1, 1, 1)`
   - liga `&DAT_101330e0` na tabela `DAT_1013301c + offset(DAT_10132ff0 + 4)`
   - constrói `DAT_10132f78` a partir de `DAT_10133118` via `FUN_1008c079(&DAT_10133118, 1, 1, 1)`
   - liga `&DAT_101330e0` na tabela `DAT_10132fa4 + offset(DAT_10132f78 + 4)`
   - seta bit `2` em `DAT_10132f84 + offset(DAT_10132f78 + 4)`
   - constrói `DAT_10132fb8` a partir de `DAT_10133118` via `FUN_1008c079(&DAT_10133118, 1, 1, 1)`
   - liga `&DAT_101330e0` na tabela `DAT_10132fe4 + offset(DAT_10132fb8 + 4)`
7. Restaura `ExceptionList` a partir de `EBP-0x0C`.
8. Retorna o valor salvo em `EBP-0x14`.

## Globais e estruturas relevantes

| Símbodo | Papel inferido |
|---|---|
| `DAT_10113574` | Contador/flag de inicialização; negativo indica primeira execução |
| `DAT_10133088` | Objeto global base A |
| `DAT_10133030` | Objeto global base B |
| `DAT_10133118` | Objeto global base C |
| `DAT_10132ff0` | Objeto com campo `+4` usado como offset/índice em tabela |
| `DAT_101330e0` | Objeto global criado e referenciado por tabelas |
| `DAT_10132f78` | Objeto com campo `+4` usado como offset/índice |
| `DAT_10132fb8` | Outro objeto com campo `+4` usado como offset/índice |
| `PTR_DAT_10114018` | Descritor/vtable/argumento para construção do objeto A |
| `DAT_10114038` | Descritor/vtable/argumento para construção do objeto B |
| `DAT_10114058` | Descritor/vtable/argumento para construção do objeto C |
| `DAT_1013301c` | Tabela de ponteiros indexada por offset de `DAT_10132ff0` |
| `DAT_10132fa4` | Tabela de ponteiros indexada por offset de `DAT_10132f78` |
| `DAT_10132f84` | Tabela de flags `uint`, bit 2 setado para `DAT_10132f78` |
| `DAT_10132fe4` | Tabela de ponteiros indexada por offset de `DAT_10132fb8` |
| `EBP-0x14` | Slot de retorno |
| `EBP-0x10` | Ponteiro do objeto em construção para SEH |
| `EBP-0x04` | Nível de try/SEH |
| `EBP-0x0C` | `ExceptionList` anterior |

Observação: os offsets `+4` são usados diretamente como deslocamento em bytes nas tabelas, conforme o código decompilado. Pode ser índice lógico multiplicado por tamanho de elemento em outra camada; isso é inferência.

## Chamadas importantes

| Função | Papel inferido |
|---|---|
| `FUN_10099a6c()` | Inicialização/obtenção de contexto; valor retornado em `ECX` |
| `FUN_1008cbab()` | Preparação/begin de estado |
| `FUN_1008cc47()` | Finalização/end de estado |
| `FUN_1008c25e(ptr)` | Construtor/criador de objeto base; chamado 3 vezes |
| `FUN_1008c197(obj, 1, 1)` | Criação/associação; chamado 1 vez |
| `FUN_1008c079(obj, 1, 1, 1)` | Criação/associação; chamado 3 vezes |

## Pseudocódigo limpo

```c
undefined4 FUN_1008beb5(void)
{
    undefined4 result;
    void *constructing = NULL;
    int tryLevel = 0;
    void *previousExceptionList;
    bool firstTime;

    result = FUN_10099a6c();          // retorno observado em ECX (inferência)
    constructing = 0;

    FUN_1008cbab();

    firstTime = (g_initCounter < 0);
    if (firstTime) {
        g_initCounter = 1;
    } else {
        g_initCounter++;
    }

    FUN_1008cc47();

    if (firstTime) {
        // Objetos base
        constructing = &objA; tryLevel = 0;
        ctor_base(&objA, &PTR_DAT_10114018);

        constructing = &objB; tryLevel = 1;
        ctor_base(&objB, &DAT_10114038);

        constructing = &objC; tryLevel = 2;
        ctor_base(&objC, &DAT_10114058);

        // Objeto D a partir de A
        constructing = &objD; tryLevel = 3;
        create_assoc_2args(&objA, 1, 1); // possivelmente inicializa/associa objD

        // Objeto E a partir de B e ligação em tabela de D
        constructing = &objE; tryLevel = 4;
        create_assoc_3args(&objB, 1, 1, 1);
        table_1013301c[objD.field_4] = &objE;

        // Objeto F a partir de C e ligação em tabela de F
        constructing = &objF; tryLevel = 5;
        create_assoc_3args(&objC, 1, 1, 1);
        table_10132fa4[objF.field_4] = &objE;
        flags_10132f84[objF.field_4] |= 2;

        // Objeto G a partir de C e ligação em tabela de G
        constructing = &objG; tryLevel = 6;
        create_assoc_3args(&objC, 1, 1, 1);
        table_10132fe4[objG.field_4] = &objE;
    }

    ExceptionList = previousExceptionList; // restauração SEH
    return result;
}
```

## Observações finais

- A função tem forte aparência de inicialização única de cena, não de lógica por frame.
- Os nomes exatos das classes/objetos (`mesh`, `camera`, `light`, `pivot`) não podem ser confirmados apenas pelo código fornecido; por isso foram mantidos como `objA`, `objB`, etc., com chamadas nomeadas de forma genérica.
- A parte SEH foi simplificada no pseudocódigo; o original mantém ponteiro de objeto em construção e nível de try para destruição segura em caso de exceção.