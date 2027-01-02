# bbb-1000f6eb — chamar_fun_1000f6fb (nome proposto; inferência)

Fonte conferida: `~/workspace/bbb-3d/decomp/1000f6eb.c`. SHA-256 do `.c`: `104145a074b5bda987ef490525e25d1327f21556895726816007def23217667b`.

Tradução local com conferência direta do corpo completo. Nenhum provedor ou enxame foi executado nesta onda; método e validação estão registrados em `REVISAO.md`.

## Parâmetros e retorno

Sem parâmetros explícitos (`void`); retorno `void`, sem valor.

Assinatura preservada: `void FUN_1000f6eb(void)`.

## Passo a passo

1. Chama `FUN_1000f6fb()` exatamente uma vez, sem argumentos explícitos no C.
2. Retorna sem valor; não captura, testa ou encaminha explicitamente resultado do destino.

## Globais e estruturas

Nenhuma global, campo de estrutura ou acesso indireto aparece diretamente no corpo. Os efeitos internos da chamada não estão descritos neste wrapper.

## Chamadas importantes

`FUN_1000f6fb()`. O nome foi preservado. A finalidade do destino e eventuais valores implícitos em registradores não são demonstrados por este corpo; atribuir-lhes semântica de gameplay seria inferência.

## Limites da interpretação

O nome proposto é uma inferência descritiva, não um símbolo recuperado do jogo. A análise limita-se ao corpo completo exportado pelo Ghidra. Não demonstra efeitos transitivos, contratos de chamadores ou a função desta entrada no gameplay. Entradas de endereços distintos são mantidas separadas mesmo quando seus corpos coincidem; tipos e símbolos não recuperados permanecem explícitos.

## Pseudocódigo conservador

O corpo já é linear e mínimo. A forma C integral abaixo foi conferida, preservando assinatura, argumentos, acessos e retornos sem acrescentar um contrato inferido:

```c
void FUN_1000f6eb(void)

{
  FUN_1000f6fb();
  return;
}
```
