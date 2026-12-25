# Notas técnicas
- Textos: 31.546 de 31.546 traduzidos, 0 erros de código (`python -X utf8 ferramenta/lotes.py conferir`).
- Imagens: 88 carimbos/avisos (`ferramenta/carimbos.py`) e 26 páginas do manual (`ferramenta/manual_*.py|html`). Créditos e fotos de tela dentro do manual: originais.
- Pacote: `ferramenta/montar_pacote.py` -> `instalador/traducao.dat` -> `instalador/compilar.bat`.
- Para corrigir uma frase: ponha `numero|texto novo` em `traducao/pt_0074.txt` (o último arquivo vale), confira, monte o pacote e compile.
- Falta: ver o jogo inteiro em uso (textos que não caibam, gênero, tom).


## Versão 1.1: letreiros das telas (24/12/2026)
- Os letreiros por idioma ficam em LINKDATA_A, LINKDATA_C e PATCH/LINKDATA_PATCH_000, em grupos de 37 entradas por tela (kscl + kslt). Posição +21 = inglês, +23 = inglês europeu.
- `letreiros_extrair.py` -> `letreiros.py` -> `letreiros_gravar.py` -> `montar_pacote.py <REGION> <LINKDATA> imagens instalador/traducao.dat`. Textos em `letreiros_textos.py`, áreas dos carimbos em `letreiros_areas.py`.
- Rodar sempre sobre arquivos originais (usar "Voltar ao original" antes).
