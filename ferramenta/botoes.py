import json, re
D = dict(l.split('|') for l in '''select|Selecionar
rotate map|Girar Mapa
lock map|Fixar Mapa
battle history|Histórico de Batalhas
notices|Avisos
back|Voltar
ok|OK
move|Mover
switch item|Trocar Item
set/remove skill|Pôr/Tirar Habilidade
sort|Ordenar
toggle voice chat|Ligar/Desligar Chat de Voz
exit|Sair
next page|Próxima Página
next/previous page|Página Seguinte/Anterior
previous page|Página Anterior
tips and tricks|Dicas e Truques
fire|Atirar
move sights|Mover Mira
dismount (hold)|Sair (Segurar)
dash|Correr
reset to default settings|Restaurar Padrão
change resolution|Mudar Resolução
close|Fechar
return to beginning|Voltar ao Início
return to contents|Voltar ao Índice
scroll|Rolar
play|Reproduzir
pause|Pausar
rotate model|Girar Modelo
change outfit|Trocar Traje
play voice|Ouvir Voz
switch details|Trocar Detalhes
download|Baixar
upload|Enviar
attack|Atacar
power attack|Ataque Forte
evade/jump|Esquivar/Pular
rage|Fúria
pause menu|Menu de Pausa
talk|Conversar
invite on mission|Convidar para Missão
your rank|Sua Classificação
user details|Detalhes do Usuário
distress call|Pedido de Socorro
finish|Concluir
start auto-playback|Iniciar Reprodução Automática
stop auto-playback|Parar Reprodução Automática
next|Próximo
invite|Convidar
leave|Sair
gamercard|Gamercard
give gift|Dar Presente
cancel|Cancelar
default position|Posição Padrão
move camera|Mover Câmera
switch page|Trocar Página
zoom in|Aproximar
zoom out|Afastar
scout journal|Diário de Exploração
abort|Abortar
start over|Recomeçar
edit|Editar
restore default|Restaurar Padrão
restore defaults|Restaurar Padrão
adjust|Ajustar
return to editor|Voltar ao Editor
edit profile|Editar Perfil
remove from party|Remover do Grupo
check equipped skill|Ver Habilidade Equipada
remove skill|Tirar Habilidade
character editor|Editor de Personagem
deploy|Partir
wanting to join team|Pedir para Entrar na Equipe
ask to join team|Pedir para Entrar na Equipe
titan selection|Seleção de Titã
mission info|Informações da Missão
predation|Devorar
jump|Pular
skill selection|Seleção de Habilidade
equipment details|Detalhes do Equipamento
skill details|Detalhes da Habilidade
customer support|Suporte ao Cliente
cancel settings|Cancelar Configurações
set material|Definir Material
bgm selection|Seleção de Música
music selection|Seleção de Música
reset bgm to default|Restaurar Música Padrão
online menu|Menu Online
supply materials|Fornecer Materiais
check season reward|Ver Recompensa da Temporada
register preset|Registrar Predefinição
retrieve preset|Recuperar Predefinição
check dlc|Ver DLC
check dlc settings|Ver Configurações de DLC
check add-ons|Ver Complementos
check add-ons settings|Ver Configurações de Complementos
set room id|Definir ID da Sala
create room|Criar Sala
save|Salvar
load|Carregar
room search|Buscar Sala
switch display|Trocar Exibição
refresh|Atualizar
complete deployment prep|Concluir Preparativos
abandon deployment prep|Cancelar Preparativos
check mission details|Ver Detalhes da Missão
edit room|Editar Sala
check room details|Ver Detalhes da Sala
retrieve all|Pegar Tudo
details|Detalhes
join midway|Entrar no Meio
move cursor|Mover Cursor
high-speed movement|Movimento Rápido
switch camera|Trocar Câmera
activity log|Registro de Atividades
switch equipment/skills|Trocar Equipamento/Habilidades
switch selection|Trocar Seleção
remove member|Remover Membro
set/remove item|Pôr/Tirar Item
preset|Predefinição
rename preset|Renomear Predefinição
remove|Remover
set equipment type|Definir Tipo de Equipamento'''.split('\n'))
have = {int(l.split('|')[0]) for n in range(1, 6) for l in open(f'traducao/pt_000{n}.txt', encoding='utf8') if l.strip()}
out, miss = [], {}
for n, t, i in json.load(open('traducao/linhas.json', encoding='utf8')):
    if n in have or not t.startswith('[$'): continue
    p = re.split(r'((?:\[\$\w+\])+)', t); r = ''
    for k, x in enumerate(p):
        if k % 2: r += x; continue
        c = x.strip()
        if not c: continue
        if c.lower() not in D: miss.setdefault(c, n); break
        r += D[c.lower()] + (' ' if k < len(p) - 1 else '')
    else: out.append(f'{n}|{r}')
open('traducao/pt_0004b.txt', 'w', encoding='utf8').write('\n'.join(out) + '\n')
print(len(out), 'faltam', {k: v for k, v in miss.items() if v < 2152}, len(miss))
