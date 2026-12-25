# Attack on Titan 2: Final Battle em português do Brasil

Tradução não oficial para a versão da Steam: menus, história, diálogos, tutoriais, letreiros desenhados e manual ilustrado. As vozes não mudam.

*Unofficial Brazilian Portuguese translation for the Steam version. Build steps in English are at the end.*

## Como instalar
1. Baixe o zip na página de [Releases](../../releases) e feche o jogo.
2. Abra `AoT2-Traducao-PTBR.exe` e clique em **Instalar tradução**.
3. Na Steam, deixe o idioma do jogo em **inglês** (a tradução ocupa o lugar dele).

É preciso ter a expansão Final Battle. Para desfazer, abra o mesmo programa e clique em **Voltar ao original**. Se a Steam atualizar ou verificar o jogo, instale de novo.

## O que continua como no original
Vozes, logotipos, avisos de direitos autorais, créditos finais e as fotos de tela dentro dos tutoriais.

## O que há aqui
| Pasta | Conteúdo |
|---|---|
| `instalador/` | Código completo do instalador (`Instalador.cs`) e os dados da tradução (`traducao.dat`) |
| `traducao/` | Textos em português, no formato `número\|texto` |
| `ferramenta/` | Programas em Python usados para ler os arquivos do jogo e montar o pacote |
| `docs/` | Glossário e notas técnicas |

Este repositório não traz os arquivos, os textos em inglês nem as texturas originais do jogo. Por isso, `ferramenta/` só funciona com arquivos extraídos da sua própria cópia.

## Erros na tradução
Abra uma *issue* com a frase e, se possível, uma foto da tela.

## Uso de IA
A tradução, as imagens redesenhadas, o instalador e as ferramentas foram feitos com IA (Claude).

## Building the installer
Windows only, no extra dependencies: run `instalador\compilar.bat`. It calls the C# compiler included with .NET Framework 4 and embeds `traducao.dat`. The installer does not access the internet. It appends the translated data to the user's own LINKDATA files and keeps a copy of the original index, so the change can be undone. Rebuilt executables will not have the same hash as the release, because the compiler writes a timestamp and a unique ID into each build.

## Aviso
Projeto de fã, gratuito e sem ligação com os donos dos direitos. *Attack on Titan 2* é de KOEI TECMO GAMES; *Attack on Titan* é de Hajime Isayama / Kodansha.
