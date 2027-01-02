# bbb-1002afd7 — encaminhar_endereco_lab_1002afe3 (nome proposto; inferência)

Fonte conferida: `~/workspace/bbb-3d/decomp/1002afd7.c`. SHA-256 do `.c`: `f8bd37c05daeece9a6fa1d0ace549bc8b1d612a46804f1d41be23619ba715eb6`.

Tradução local com conferência direta do corpo completo. Nenhuma saída de provedor foi aproveitada; o estado do enxame está registrado em `REVISAO.md` desta onda.

## Parâmetros e retorno

Sem parâmetros explícitos (`void`); retorno `void`. A ausência de parâmetros na assinatura não estabelece o contrato do destino chamado.

Assinatura preservada: `void FUN_1002afd7(void)`.

## Passo a passo

1. Forma `&LAB_1002afe3`, endereço do rótulo de código; não lê o conteúdo desse endereço.
2. Chama `FUN_10075bff(&LAB_1002afe3)` exatamente uma vez.
3. Retorna sem valor; nenhum resultado do destino é testado ou retornado explicitamente.

## Globais e estruturas

Nenhuma global de dados nem campo de estrutura é lido ou escrito diretamente. `LAB_1002afe3` aparece como endereço de código passado como argumento, não como variável global de dados.

## Chamadas importantes

`FUN_10075bff(&LAB_1002afe3)`. Registro de callback, tratador ou finalizador é apenas inferência: este corpo isolado demonstra somente o encaminhamento do endereço. Funções de endereços distintos com o mesmo argumento continuam sendo entradas distintas.

## Limites da interpretação

O nome acima é uma proposta descritiva (inferência), não um símbolo recuperado do jogo. A análise limita-se ao corpo fornecido pelo Ghidra; não demonstra o comportamento transitivo das chamadas nem a função desta entrada no gameplay. Tipos `undefined*` e símbolos não recuperados permanecem explícitos.

## Pseudocódigo conservador

O corpo já é linear e mínimo. Abaixo está a forma C integral conferida, preservando assinatura, argumentos e retornos sem acrescentar um contrato inferido:

```c
void FUN_1002afd7(void)

{
  FUN_10075bff(&LAB_1002afe3);
  return;
}
```
