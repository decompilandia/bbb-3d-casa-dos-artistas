# Relatório wave4 — Casa dos Artistas (digest-14)

Fonte: `docs/wave4/data/digest-14.txt` (12 funções). Inferências baseadas apenas no digest (assinaturas, chamadas, cabeçalho). Sem strings disponíveis; classificações de sistema são hipóteses.

## 1. `FUN_1009bd4a` (size=1007)
- **Provável função:** dispatcher por caractere: recebe `char param_1` e, conforme faixas/letras (`M`, `S`, `U`, `W`, `X`, `Z`, `< '['`), seleciona valores e manipula inteiros apontados por `param_2..param_4` (ex.: `uVar4=2`, `iVar2=*param_2`, `iVar3=param_2[6]`, `DAT_1016b5c4=0`). Interpreta um comando/atalho por letra.
- **Sistema:** GUI (entrada/atalho) ou runtime (despacho de comando). Incerto entre GUI e runtime.

## 2. `FUN_1009d748` (size=781)
- **Provável função:** rotina com tratamento de exceção (SEH: `ExceptionList`, `puStack_*`) que recebe `byte *param_1` e `uint param_2`; retorna `byte *`; trata `param_1 == NULL`. Provavelmente alocação/cópia/transformação de buffer de bytes.
- **Sistema:** utilidade (memória/buffer) ou runtime.

## 3. `FUN_1009c218` (size=719)
- **Provável função:** parser/interpretador de sequência de bytes: itera enquanto `*param_1 != 0` e `*param_4 != 0`, zera `DAT_1016b5c8`, avança ponteiro e chama `FUN_1009bd4a` (dispatcher por caractere) e `FUN_100a48b0`. Processa tokens e despacha.
- **Sistema:** runtime (interpretador de comandos/script). Possível rede se os bytes forem pacotes, mas não verificável.

## 4. `FUN_1009a1d0` (size=664)
- **Provável função:** cópia de memória com tratamento de sobreposição (memmove): copia `param_3` bytes de `param_2` para `param_1`, ajustando direção quando `param_2 < param_1 < param_2+param_3`; copia em palavras de 4 bytes e trata resto.
- **Sistema:** utilidade.

## 5. `FUN_1009e239` (size=597)
- **Provável função:** executor/dispatcher com muitos parâmetros (`int, undefined4, byte*, int, byte*, int, int`) e tratamento de exceção; usa `code *pcVar1` (ponteiro de função) e chama `FUN_1009e4b6`, `FUN_100a7530`. Provavelmente invoca callback/rotina dinâmica.
- **Sistema:** runtime (despacho de função). GUI indireto possível.

## 6. `FUN_1009d0d2` (size=582)
- **Provável função:** sincronização/lock com espera ativa: valida `param_1` em [0..5], chama `FUN_1009de63(0x13)`, incrementa `DAT_1016a5b4`, faz `while (DAT_1016a5b8 != 0) (*DAT_101000cc)(1)`; caso `param_1==0` define `local_8=1`. Recebe `char *param_2`. Provavelmente aguarda liberação de recurso/quadro.
- **Sistema:** runtime (sincronização). Rede não verificável.

## 7. `FUN_1009ba03` (size=562)
- **Provável função:** inicialização de estrutura/lista: usa `PTR_PTR_DAT_10113f5c`, `local_10 = 7`, aloca/preenche elementos (`size_t`), retorna `int *`. Provavelmente cria tabela/lista de 7 itens.
- **Sistema:** runtime ou utilidade (inicialização de dados).

## 8. `FUN_1009da8e` (size=517)
- **Provável função:** classificação/validação de bytes: itera sobre `param_1`, testa cada byte via tabela `PTR_DAT_1011466c` (ou `FUN_1009e11a(bVar5,8)` se `DAT_10114660 >= 2`), interrompe quando teste falha; recebe `int* param_2`, `uint param_3/4`. Provavelmente `is...`/parse de token.
- **Sistema:** utilidade (parse de texto).

## 9. `FUN_1009def6` (size=511)
- **Provável função:** wrapper de execução com tratamento de exceção (SEH) e muitos parâmetros; chama `FUN_1009e4b6`, `FUN_100a7530`. Similar a `FUN_1009e239`; provavelmente invoca rotina dinâmica com contexto.
- **Sistema:** runtime.

## 10. `FUN_1009f0db` (size=440)
- **Provável função:** manipulação de objeto/estrutura: valida `param_3+4` e `param_3+8`, acessa `*(int *)(param_3+8)+0xc+param_2`, chama `FUN_100996ae/96b5`, `FUN_1009a1d0` (cópia de memória), `FUN_1009eabc`, `FUN_1009f306`, `FUN_100a76a8/c4/e0`. Copia dados entre estruturas.
- **Sistema:** GUI ou avatar (objeto com offsets), incerto; provavelmente runtime de objetos.

## 11. `FUN_1009ebad` (size=435)
- **Provável função:** handler de mensagem/evento de objeto tipado: verifica magic `*param_1 == -0x1f928c9d` e campos `param_1[4]==3`, `param_1[5]==0x19930520`, `param_1[7]==0`; valida índice `local_14` em `param_2+8` contra `param_5+4`; chama `FUN_1009e954`, `FUN_1009eabc`, etc. Processa evento condicionado ao tipo do objeto.
- **Sistema:** runtime (objetos/eventos). GUI possível.

## 12. `FUN_1009e710` (size=386)
- **Provável função:** seletor de modo/estado por enum: `param_1` em {2,4,8,0xb,0xf}; para `param_1==2` configura `pcVar5=DAT_1013340c`, `puVar6=&DAT_1013340c`, `bVar1=true`, chama `FUN_1009de63(1)`; retorna `undefined4`. Altera ponteiro de função global e notifica.
- **Sistema:** runtime (gerenciamento de modo/estado).

## Observação
Nenhuma string no digest; nomes de sistema (rede/GUI/avatar/cena) são hipóteses fracas. Funções de memória/utilidade (`FUN_1009a1d0`) são as mais certas. As demais envolvem despacho de comandos/objetos e sincronização.
