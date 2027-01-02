# cas-10001bda — chamar_fun_1008b933 (nome proposto; inferência)

Fonte conferida: `~/workspace/casa-dos-artistas/decomp/10001bda.c`. SHA-256 do `.c`: `34e03d2041e9b1b5a227fb621c70d5ffdc1afc2b8c41005e7780f6b2c2c56144`.

Tradução local com conferência direta do corpo completo. Nenhuma saída de provedor foi aproveitada; o estado do enxame está registrado em `REVISAO.md` desta onda.

## Parâmetros e retorno

Sem parâmetros explícitos (`void`); retorno `void`. Não há argumentos explícitos na chamada interna.

Assinatura preservada: `void FUN_10001bda(void)`.

## Passo a passo

1. Chama `FUN_1008b933()` exatamente uma vez.
2. Retorna sem valor. O decompilado não captura, não testa e não retorna explicitamente um eventual resultado do destino.

## Globais e estruturas

Nenhuma global nem acesso a estrutura aparece diretamente. Eventuais efeitos sobre memória pertencem ao destino e não podem ser deduzidos deste wrapper.

## Chamadas importantes

`FUN_1008b933()`, sem argumentos explícitos. O nome do símbolo é preservado; o corpo não permite concluir sua finalidade no jogo ou completar uma assinatura ausente.

## Limites da interpretação

O nome acima é uma proposta descritiva (inferência), não um símbolo recuperado do jogo. A análise limita-se ao corpo fornecido pelo Ghidra; não demonstra o comportamento transitivo das chamadas nem a função desta entrada no gameplay. Tipos `undefined*` e símbolos não recuperados permanecem explícitos.

## Pseudocódigo conservador

O corpo já é linear e mínimo. Abaixo está a forma C integral conferida, preservando assinatura, argumentos e retornos sem acrescentar um contrato inferido:

```c
void FUN_10001bda(void)

{
  FUN_1008b933();
  return;
}
```
