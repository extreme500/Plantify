# Avaliação com usuários

Material da entrega final de INF01043 (Sprint 3). Avaliação somativa com exploração livre, remota e não moderada:
22 participantes entre 17 e 26/11/2026.

| Arquivo | Para quê |
|---|---|
| `Relatório da avaliação - Plantify.docx` / `.pdf` | Protocolo, hipóteses e variáveis, método de análise, resultados, discussão, limitações e lições aprendidas. O Anexo A traz o questionário completo. |
| `Questionário aplicado - Plantify.md` | As 53 perguntas do Google Forms, na ordem em que foram aplicadas. |
| `Respostas do questionário - Plantify.csv` | Exportação das respostas do Forms, sem alterações. |
| `Planilha de resultados - Plantify.xlsx` | Recebe o CSV e calcula tudo com fórmulas: perfil, SUS, UEQ com benchmark, funções usadas, correlações de Spearman e o veredito de cada hipótese. |
| `analise/analisar.py` | A mesma análise em Python (scipy), incluindo Mann-Whitney e Fisher. Uso: `python analisar.py "<csv>" resultados.json` |
| `../apresentacao/Apresentação final - Plantify.pptx` | Slides da apresentação final, com notas do apresentador. |
| `../apresentacao/graficos/` | Os gráficos dos slides em PNG (300 dpi), para inserir como imagem. |

## Resultado em uma linha
SUS 82,7 ("Bom"); UEQ excelente em atratividade, perspicuidade e eficiência, mais fraco em estimulação e inovação.
Das 10 hipóteses, H9 foi confirmada (mais tempo → mais funções; ρ = 0,62, p = 0,002), H5 ficou como tendência,
H6–H8 ficaram inconclusivas e as demais não foram confirmadas.

## Para atualizar com novas respostas
1. Exportar as respostas do Forms (CSV).
2. Colar na aba **Respostas** da planilha a partir de A1 (somente valores). As outras abas recalculam sozinhas (até 100 respostas).

## Entrega
A pasta `../Entrega` tem só o que vai para a submissão: os slides em PDF, a planilha de resultados, o link do protótipo (só o endereço), um texto curto sobre como usar o protótipo (com o link do código-fonte) e o `.zip` com o nome dos integrantes. O CSV fica só aqui, porque a aba **Respostas** da planilha já traz as mesmas 22 respostas. O relatório também fica só aqui, como material de apoio do grupo.
