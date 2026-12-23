# Notas técnicas

O jogo saiu no Disc Station Special 4 (1989) e ocupa um disco de 720 KB só dele. O disco é lido por setor, sem arquivos visíveis.

## Setores

| Setor | Conteúdo |
|---|---|
| 0 | Partida |
| 12 | Rotinas de disco (C100h) |
| 32 | Programa do jogo (4000h) |
| 256 | Som |
| 288 | Letras do painel, comprimidas |
| 416 + F89h | Folha de letras da abertura, comprimida |
| 576 | Título do epílogo, comprimido |
| 608 + 2020h | Folha de letras do epílogo, comprimida |
| 672 | Créditos e logotipo, comprimidos |
| 704 | Programa do final (4000h, entrada em 4003h) |

Na compressão, 80h+n repete o próximo byte n vezes, n copia n bytes e 0 termina (`ferramentas/compressao.py`).

## Textos

- As tabelas ficam em 7A61h (abertura) e em 5359h no programa do final (epílogo, itens 6 a 13).
- FEh muda de linha, FDh recua 16 pontos e FFh termina.
- As rotinas de letra ficam em 6F21h e 448Ch. A tradução usa letras de 8x16 com largura variável, no lugar das de 16x16.
- O comando 2Dh do roteiro traz página, linha da folha, x, y e velocidade (7591h e 4DFCh). A velocidade foi aumentada, porque o texto em português tem mais letras.
- Créditos: lista em 557Ah (x, item) e itens em 5624h (x, y, largura, altura).
- Janelas: 41ECh (fim de jogo), 6A80h (pausa) e 74FDh (teste de som).

## Atalhos para testar

- Final: mudar PC para 7B4Ah durante a abertura.
- Teste de som: gravar 18h em D51Fh na tela de título.
