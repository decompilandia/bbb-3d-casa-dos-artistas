# bbb-10003dfc — encaminhar_sequencia_de_chamadas (nome proposto; inferência)

Fonte conferida: `~/workspace/bbb-3d/decomp/10003dfc.c`. SHA-256 do `.c`: `5e5bcfdbf9c8ac71bfda590ada47cd87e8f54a1cc6b3f6b967a449c25347ad62`.

Tradução local e revisão direta do corpo após falha de acesso dos provedores do enxame; não houve relatório de provedor aproveitado.

## Parâmetros e retorno

Nenhum parâmetro formal recuperado; retorno declarado `void`.

## Passo a passo

1. Chama `FUN_10003fba()` sem argumentos explícitos.
2. Chama `FUN_10003fba()` sem argumentos explícitos.
3. Retorna sem valor na assinatura decompilada. Não há condição ou laço local.

## Globais e estruturas

Não há acesso direto a globais nem a campos de estruturas neste corpo.

## Chamadas importantes

- `FUN_10003fba()`.
- `FUN_10003fba()`.

## Limites da interpretação

As duas invocações do mesmo destino são sequenciais e distintas; não reduzir a uma única chamada.

A finalidade no jogo não é demonstrada por este corpo mínimo. As observações sobre memória e chamadas descrevem o acesso direto visível; efeitos transitivos exigem a análise dos destinos. Não há verificação local explícita de validade dos endereços utilizados.

## Pseudocódigo conservador

Corpo mínimo já linear; símbolos e tipos não recuperados foram preservados para evitar inventar contratos:

```c
void FUN_10003dfc(void)

{
  FUN_10003fba();
  FUN_10003fba();
  return;
}
```
