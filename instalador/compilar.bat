@echo off
rem Gera o instalador com o compilador que ja vem no Windows.
cd /d "%~dp0"
"%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /optimize+ /target:winexe /platform:anycpu /out:AoT2-Traducao-PTBR.exe /resource:traducao.dat,traducao.dat /r:System.dll /r:System.Core.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll Instalador.cs
