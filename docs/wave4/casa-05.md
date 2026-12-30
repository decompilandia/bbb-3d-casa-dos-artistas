# Casa dos Artistas (Blitz3D) — Digest 05: análise por função

Base: `docs/wave4/data/digest-05.txt` (12 funções). Sem strings disponíveis; inferências apenas a partir de assinaturas, chamadas e padrões de código.

## 1. `FUN_10047e80` (size=2275)
- **Provável função:** rotina grande/recursiva que inicializa ou processa uma estrutura composta, chamando várias auxiliares (`FUN_10001b28`, `FUN_10001e54`, `FUN_10001f22`, `FUN_10001fd0`, `FUN_10021610`, `FUN_10043f20`, `FUN_10044270`, `FUN_10044a30`, `FUN_10045a10`) e a si mesma.
- **Sistema:** runtime/utilidade (estrutura de dados/alocação/processamento complexo).
- **Confiança:** baixa (sem strings; tamanho e recursão sugerem orquestração, não identificam domínio).

## 2. `FUN_1004cb30` (size=1061)
- **Provável função:** método `__thiscall` que manipula nó/elemento comparando `*param_3` com sentinela global `DAT_1012bb94` e delegando para `FUN_1004a660`; padrão típico de operação em árvore balanceada (inserção/remoção/busca).
- **Sistema:** runtime/utilidade (container/coleção).

## 3. `FUN_1004fd90` (size=1061)
- **Provável função:** análoga a `FUN_1004cb30`, mas com sentinela `DAT_1012bc2c` e chamada `FUN_100506d0`; mesma operação de container para outra instância/árvore.
- **Sistema:** runtime/utilidade (container/coleção).

## 4. `FUN_1004a6b0` (size=1017)
- **Provável função:** método `__thiscall` com sentinela `DAT_1012bb9c` e chamada `FUN_1004d9d0`; operação equivalente sobre outro container.
- **Sistema:** runtime/utilidade (container/coleção).

## 5. `FUN_1004adf0` (size=1017)
- **Provável função:** método `__thiscall` com sentinela `DAT_1012bba4` e chamada `FUN_10049ee0`; operação equivalente sobre outro container.
- **Sistema:** runtime/utilidade (container/coleção).

## 6. `FUN_1004b550` (size=1017)
- **Provável função:** método `__thiscall` com sentinela `DAT_1012bbac` e chamada `FUN_1004a000`; operação equivalente sobre outro container.
- **Sistema:** runtime/utilidade (container/coleção).

## 7. `FUN_1004bcb0` (size=1017)
- **Provável função:** método `__thiscall` com sentinela `DAT_1012bbb4` e chamada `FUN_1004dae0`; operação equivalente sobre outro container.
- **Sistema:** runtime/utilidade (container/coleção).

## 8. `FUN_1004c3f0` (size=1017)
- **Provável função:** método `__thiscall` com sentinela `DAT_1012bbbc` e chamada `FUN_1004db90`; operação equivalente sobre outro container.
- **Sistema:** runtime/utilidade (container/coleção).

## 9. `FUN_1004f420` (size=1017)
- **Provável função:** método `__thiscall` com sentinela `DAT_1012bc24` e chamada `FUN_10050620`; operação equivalente sobre outro container.
- **Sistema:** runtime/utilidade (container/coleção).

## 10. `FUN_10048f00` (size=932)
- **Provável função:** função standalone que itera sobre intervalo de estruturas (ponteiros `DAT_1012bbc4`/`DAT_1012bbc8`, passo `0x2c`) usando `local_10 = *(param_1 + 0x108)`; parece atualizar/consultar uma coleção indexada.
- **Sistema:** runtime/cena (iteração sobre coleção de objetos/entidades), com incerteza sobre domínio exato (avatar vs. cena).

## 11. `FUN_1004ec60` (size=710)
- **Provável função:** rotina com tratamento de exceções (`ExceptionList`) que chama `FUN_1004f370`, `FUN_1004fb30`, `FUN_10086940`, `FUN_100c9560`, `FUN_100c9833`; provável factory/construção ou parsing de objeto.
- **Sistema:** runtime/utilidade (criação/processamento de objeto), domínio não identificável pelo digest.

## 12. `FUN_1004cfd0` (size=619)
- **Provável função:** método `__thiscall` que aloca nó com `operator_new(0x20)`, define sentinela `DAT_1012bb94`, incrementa contador em `param_1 + 0xc`, chama `FUN_1004dca0` e religa ponteiros (`param_4`); inserção em árvore/lista (container).
- **Sistema:** runtime/utilidade (container/coleção).

## Observação geral
O digest não contém strings; as classificações de domínio (rede/GUI/avatar/cena) são inferências fracas. O padrão dominante (sentinelas `DAT_1012bb...`, `__thiscall`, religação de ponteiros) indica fortemente operações de container/coleção em runtime, não lógica de rede, GUI ou avatar diretamente verificável.
