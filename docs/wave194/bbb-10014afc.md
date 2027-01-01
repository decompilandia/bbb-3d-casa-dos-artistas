# Relatório de Análise: `FUN_10014afc`

## 1. Assinatura e Nome Provável
*   **Endereço:** `0x10014AFC`
*   **Nome Provável:** `AjustarEscalaEntidadeRelativaTela` (inferência)
*   **Convenção de Chamada:** `__cdecl` (padrão Blitz3D/BBB)
*   **Retorno:** `void`

### Parâmetros
| Ordem | Tipo | Nome (inferência) | Descrição |
| :--- | :--- | :--- | :--- |
| 1 | `undefined4` (ponteiro/handle) | `entidade` | Handle da entidade/objeto a ser manipulado (passado para `FUN_10013ec5` e `FUN_10014a05`). |
| 2 | `float` | `escalaX_desejada` | Valor alvo para escala no eixo X (ou largura normalizada). |
| 3 | `float` | `escalaY_desejada` | Valor alvo para escala no eixo Y (ou altura normalizada). |

---

## 2. Análise Passo a Passo

1.  **Reset/Preparação da Entidade (`FUN_10013ec5`)**
    *   Chama `FUN_10013ec5(entidade, 0)`.
    *   Provavelmente reseta a transformação (escala/rotação/posição) da entidade para identidade ou prepara a matriz para operações subsequentes. O segundo argumento `0` sugere um flag de "reset total" ou "identidade".

2.  **Obtenção de Dimensão de Referência (`FUN_10025deb`)**
    *   Chama `FUN_10025deb()` sem argumentos.
    *   Retorna `int iVar1`.
    *   **Hipótese forte:** Retorna a **largura da tela (viewport/backbuffer)** ou **altura da tela** em pixels. Dado o uso posterior (divisão de `param_3` e `param_2` por este valor), atua como divisor de normalização (conversão pixels -> coordenadas normalizadas 0.0-1.0).

3.  **Cálculo e Aplicação Fator Escala Y (`FUN_10025de7`)**
    *   Chama `FUN_10025de7(0, 0, param_3 / (float)iVar1)`.
    *   Passa `0, 0` como dois primeiros args (provavelmente eixos X/Z ignorados ou flags).
    *   Terceiro argumento: `param_3` (altura desejada) dividido pela largura da tela (`iVar1`).
    *   **Nota:** A divisão de uma altura (`param_3`) pela *largura* da tela (`iVar1`) sugere manutenção de *aspect ratio* ou coordenadas normalizadas onde a largura é a base (comum em engines 2D/3D onde Y é normalizado por Width).

4.  **Aplicação Final Escala X (`FUN_10014a05`)**
    *   Chama `FUN_10014a05(entidade, param_2 / (float)iVar1)`.
    *   Aplica na entidade a escala X normalizada (`param_2` / largura_tela).

---

## 3. Globais, Estruturas e Offsets
*   **Nenhum acesso direto a globais/estruturas identificado no corpo desta função.**
*   Toda manipulação de estado ocorre via handles (`entidade`) e funções de API interna.

---

## 4. Chamadas Importantes (API Interna)

| Endereço | Nome Provável (inferência) | Assinatura Estimada | Função Presumida |
| :--- | :--- | :--- | :--- |
| `0x10013EC5` | `ResetTransformacaoEntidade` | `void (entidade, int flag)` | Reseta matriz de transformação (SRT) da entidade. |
| `0x10025DEB` | `GetLarguraTela` / `GetViewportWidth` | `int ()` | Retorna largura atual do render target/backbuffer em pixels. |
| `0x10025DE7` | `SetEscalaGlobalY` / `ScaleViewportY` | `int (int, int, float)` | Define fator de escala global para eixo Y (ou projeção), retorna status/handle. Args 1/2 possivelmente não usados (0). |
| `0x10014A05` | `SetEscalaEntidadeX` / `ScaleEntityX` | `void (entidade, float escala)` | Aplica escala local no eixo X na entidade específica. |

---

## 5. Pseudocódigo Limpo (C-style)

```c
void AjustarEscalaEntidadeRelativaTela(EntityHandle entidade, float escalaX_desejada, float escalaY_desejada)
{
    // 1. Reseta transformação da entidade para estado base (identidade)
    ResetTransformacaoEntidade(entidade, 0);

    // 2. Obtém largura da tela/viewport em pixels (base de normalização)
    int larguraTela = GetLarguraTela();

    // 3. Calcula e aplica fator de escala Y normalizado (altura_desejada / largura_tela)
    //    Nota: Uso da largura como divisor para Y sugere normalização por Aspect Ratio ou coordenadas NDC-like.
    float fatorY_normalizado = escalaY_desejada / (float)larguraTela;
    SetEscalaGlobalY(0, 0, fatorY_normalizado); // Args 0,0 inferidos como unused/flags

    // 4. Calcula e aplica escala X normalizada na entidade específica
    float fatorX_normalizado = escalaX_desejada / (float)larguraTela;
    SetEscalaEntidadeX(entidade, fatorX_normalizado);
}
```

---

## 6. Observações Finais
*   **Normalização Invertida (inferência):** A função normaliza ambos `param_2` (X) e `param_3` (Y) dividindo pela **largura** da tela (`iVar1`). Isso é típico para manter *aspect ratio* correto em projeções ortográficas 2D/HUD onde a unidade base é a largura da tela (ex: 1.0 = largura total).
*   **Separação Escala Global vs Local:** A escala Y é aplicada via função global (`FUN_10025de7` - possivelmente matriz de projeção/viewport), enquanto a escala X é aplicada localmente na entidade (`FUN_10014a05`). Isso sugere que o eixo Y pode ser controlado globalmente para todas as entidades (ex: correção de aspect ratio da câmera), enquanto X é por instância.