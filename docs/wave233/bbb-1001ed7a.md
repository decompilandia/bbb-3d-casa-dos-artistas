# bbb-1001ed7a — chamar_fun_1001e6e1_com_constantes (nome proposto; inferência)

Fonte conferida: `~/workspace/bbb-3d/decomp/1001ed7a.c`. SHA-256 do `.c`: `9cbe51eb0d3a2be7b9358dc1db77390278232c433248eafb0777d450aa950530`.

Tradução local com conferência direta do corpo completo. Nenhum provedor ou enxame foi executado nesta onda; método e validação estão registrados em `REVISAO.md`.

## Parâmetros e retorno

Sem parâmetros explícitos (`void`); retorno `void`, sem valor.

Assinatura preservada: `void FUN_1001ed7a(void)`.

## Passo a passo

1. Chama `FUN_1001e6e1(0)` exatamente uma vez, preservando a ordem dos argumentos constantes.
2. Retorna sem valor; não captura, testa ou encaminha explicitamente resultado do destino.

## Globais e estruturas

Nenhuma global, campo de estrutura ou acesso indireto aparece diretamente no corpo. Os efeitos internos da chamada não estão descritos neste wrapper.

## Chamadas importantes

`FUN_1001e6e1(0)`. O nome e os argumentos foram preservados. A finalidade do destino e o significado das constantes não são demonstrados por este corpo; atribuir-lhes semântica de gameplay seria inferência.

## Limites da interpretação

O nome proposto é uma inferência descritiva, não um símbolo recuperado do jogo. A análise limita-se ao corpo completo exportado pelo Ghidra. Não demonstra efeitos transitivos, contratos de chamadores ou a função desta entrada no gameplay. Entradas de endereços distintos são mantidas separadas mesmo quando seus corpos coincidem; tipos e símbolos não recuperados permanecem explícitos.

## Pseudocódigo conservador

O corpo já é linear e mínimo. A forma C integral abaixo foi conferida, preservando assinatura, argumentos, acessos e retornos sem acrescentar um contrato inferido:

```c
void FUN_1001ed7a(void)

{
  FUN_1001e6e1(0);
  return;
}
```
