# Como contribuir

## Relatar um erro

Use um dos [formulários](../../issues/new/choose). Um erro por relato facilita a correção.

**Não envie o disco do jogo, links para ele nem o texto japonês extraído**, em relatos ou em pull requests. Capturas de tela podem.

## Corrigir um texto

A abertura, o epílogo e os títulos dos créditos ficam em `ferramentas/textos.py`. Nas falas, `|` muda de linha e `>` recua 16 pontos. As janelas de pausa, de fim de jogo e de teste de som ficam em `ferramentas/monta.py`.

## Gerar o disco e o patch

Com Python 3 e a imagem do disco japonês:

```sh
cd ferramentas
python3 monta.py original.dsk ptbr.dsk
python3 bps.py original.dsk ptbr.dsk novo.bps
```

O `monta.py` para com um erro se um texto não couber. Os detalhes estão em [docs/notas-tecnicas.md](docs/notas-tecnicas.md).
