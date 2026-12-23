# Aleste Gaiden (MSX2): tradução não oficial para português do Brasil

Tradução de fãs de **Aleste Gaiden** (Compile, 1989, MSX2), feita a partir da versão japonesa, com acentos, cedilha e letras minúsculas.

> **Status: beta 1.** Os textos do jogo estão traduzidos, mas ele ainda não foi jogado do começo ao fim em português. Se você jogar, [relate o que encontrar](../../issues/new/choose).

## O que está em português

- Abertura, com a ficha técnica do traje de combate.
- Epílogo, títulos dos créditos e a palavra FIM.
- Janelas de pausa, de fim de jogo e de teste de som.

Continuam como no original o logotipo "ALESTE 外伝", os nomes da equipe, que estão em japonês, e os sinais desenhados nos itens.

## O que você precisa

A imagem do disco japonês original, feita a partir do seu próprio jogo, em `.dsk` de 737.280 bytes (720 KB). **Este repositório não contém o jogo**, e pedidos do disco serão fechados.

| Disco | SHA-256 |
|---|---|
| Japonês original | `32d4d981346efa67ba4e30c6c78ef532847a43ccad348d2e2de226a59a96e894` |
| Em português, beta 1 | `9f0d21830be5aa9eedd2e46381150348346688f624e3599fa0edb29405238bc9` |

O patch só serve para o disco da tabela, e não para cópias diferentes, versões em ROM ou discos já traduzidos para outra língua.

## Como aplicar

1. Baixe o arquivo `.bps` da pasta [`patch`](patch).
2. Abra o [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) no navegador ou o Floating IPS (Flips) no computador. O Lunar IPS não abre arquivos BPS.
3. Escolha a imagem japonesa e o patch, e salve o resultado com outro nome, terminado em `.dsk`.

Se o programa avisar que o arquivo não confere, compare o SHA-256 dele com o da tabela.

## Como jogar

É preciso um MSX2 com drive. Coloque o disco em português no drive e ligue o MSX.

Para abrir o teste de som, aperte a direita 24 vezes na tela de título.

## O que já foi conferido

| Parte | Situação |
|---|---|
| Abertura, início da fase 1, pausa, fim de jogo, continuação e teste de som | Vistos no openMSX |
| Epílogo e créditos, até o FIM | Vistos no openMSX, abertos direto, sem vencer o jogo |
| Tela de escolha de fase | Traduzida, mas ainda não vista na tela |
| **Fases 2 a 5 e jogo completo** | **Ainda não testados** |
| **MiSTer FPGA e MSX real** | **Ainda não testados** |

O openMSX foi usado com uma BIOS livre e leitura de disco simulada.

## Encontrou um erro?

[Abra um relato](../../issues/new/choose) se vir erro de português, texto cortado ou travamento. Mande uma foto da tela e diga em que parte do jogo estava. Para propor a correção você mesmo, leia o [CONTRIBUTING.md](CONTRIBUTING.md).

## Créditos e aviso legal

**Projeto e curadoria:** Rafael "Riris" Barbosa ([@HeresAChallenger](https://github.com/HeresAChallenger)).

**Coautoria:** Claude (Anthropic), que fez a maior parte do trabalho técnico e da tradução.

**Fonte dos diálogos:** baseada na 6x13 "misc-fixed" do X11, de domínio público.

Aleste Gaiden foi criado pela Compile e pertence aos seus detentores de direitos. Este é um projeto de fãs, gratuito, sem fins comerciais e sem vínculo com eles nem apoio deles.

As ferramentas têm [licença MIT](LICENSE). A licença não cobre o jogo, nem a tradução dos textos dele.
