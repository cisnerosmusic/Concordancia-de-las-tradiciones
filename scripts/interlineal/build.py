import json,re,sys
sys.path.insert(0,'/home/claude/interlin')
from oshb import verse,lex
from morph import dec
L=lex()
SRC='Texto hebreo: Códice de Leningrado (Westminster Leningrad Codex, dominio público). Lemas y morfología: Open Scriptures Hebrew Bible (CC BY 4.0). Glosas y traducción literal del proyecto, a partir de las definiciones de Brown-Driver-Briggs y de Strong (dominio público).'
E_=[
 dict(id='is7-14',b='Isa',c=7,v=14,ref='Is 7:14',lib='lib-ISA-7',key=[7],
  tr=['lāḵēn','yittēn','ʾăḏōnāy','hûʾ','lāḵem','ʾôṯ','hinnēh','hāʿalmāh','hārāh','wəyōleḏeṯ','bēn','wəqārāʾṯ','šəmô','ʿimmānû','ʾēl'],
  gl=['por eso','dará','el Señor','él mismo','a vosotros','una señal','he aquí','la muchacha','embarazada','y da a luz','un hijo','y llamará','su nombre','con nosotros','Dios'],
  lit='Por eso el Señor mismo os dará una señal: he aquí que la muchacha está embarazada y da a luz un hijo; y lo llamará Emanuel.',
  nota=['hāʿalmāh lleva artículo: ‘la’ muchacha. El artículo sugiere una joven concreta, conocida por el profeta y por el rey Acaz.','hārāh es un adjetivo (‘embarazada’) y yōleḏeṯ es un participio: el hebreo no fija el tiempo. La Septuaginta lo pasó a futuro: hē parthénos en gastrì héxei, ‘la virgen concebirá’.','wəqārāʾṯ puede leerse ‘ella llamará’ o ‘tú (mujer) llamarás’; en hebreo suele ser la madre quien da el nombre. La Septuaginta escribe kaléseis, ‘llamarás’; Mateo 1:23, ‘lo llamarán’.'],
  fig=[['maria',0]]),
 dict(id='job1-6',b='Job',c=1,v=6,ref='Job 1:6',lib='lib-JOB-1',key=[10],
  tr=['wayhî','hayyôm','wayyāḇōʾû','bənê','hāʾĕlōhîm','ləhiṯyaṣṣēḇ','ʿal','YHWH','wayyāḇôʾ','gam','haśśāṭān','bəṯôḵām'],
  gl=['y sucedió','el día','y vinieron','los hijos de','Dios','a presentarse','ante','Yahvé','y vino','también','el adversario','entre ellos'],
  lit='Y sucedió un día que vinieron los hijos de Dios a presentarse ante Yahvé; y vino también el adversario entre ellos.',
  nota=['haśśāṭān lleva artículo: ‘el adversario’, el acusador de la corte celestial. Es un cargo, no un nombre propio; la Reina-Valera escribe «Satán» como si lo fuera.','bənê hāʾĕlōhîm, ‘hijos de Dios’, designa a los seres divinos que forman esa corte. La Septuaginta traduce ‘los ángeles de Dios’ y ‘el diablo’ (ho diábolos).','YHWH se escribe sin vocales propias: el texto masorético le pone las de ʾăḏōnāy, ‘Señor’, para que se lea así. De esa mezcla salió la forma Jehová.'],
  fig=[['satan',0]]),
 dict(id='is45-1',b='Isa',c=45,v=1,ref='Is 45:1',lib='lib-ISA-45',key=[3],
  tr=['kōh','ʾāmar','YHWH','limšîḥô','ləḵôreš','ʾăšer','heḥĕzaqtî','ḇîmînô','ləraḏ','ləp̄ānāyw','gôyim','ûmoṯnê','məlāḵîm','ʾăp̄attēaḥ','lip̄tōaḥ','ləp̄ānāyw','dəlāṯayim','ûšəʿārîm','lōʾ','yissāḡērû'],
  gl=['así','dice','Yahvé','a su ungido','a Ciro','a quien','tomé con fuerza','de su mano derecha','para someter','ante él','naciones','y los lomos de','reyes','desataré','para abrir','ante él','puertas','y portones','no','se cerrarán'],
  lit='Así dice Yahvé a su ungido, a Ciro, a quien tomé de la mano derecha para someter ante él a las naciones; desataré los lomos de los reyes para abrir ante él las puertas; y los portones no se cerrarán.',
  nota=['limšîḥô se compone de lə- ‘a’, māšîaḥ ‘ungido’ y -ô ‘su’. Es el único lugar de la Biblia hebrea donde un rey extranjero recibe el título.','‘Desatar los lomos’ es soltar el cinturón donde se lleva la espada: desarmar.','La Septuaginta escribe tō christō mou Kýrō, ‘a mi ungido Ciro’. La Epístola de Bernabé (12:11) lo cita como ‘a mi Cristo, el Señor’ (kyríō en lugar de Kýrō): un cambio de una letra que lo convierte en profecía de Jesús.'],
  fig=[['ciro',0]]),
 dict(id='gn1-1',b='Gen',c=1,v=1,ref='Gn 1:1',lib='lib-GEN-1',key=[0,1],
  tr=['bərēʾšît','bārāʾ','ʾĕlōhîm','ʾēṯ','haššāmayim','wəʾēṯ','hāʾāreṣ'],
  gl=['en el principio','creó','Dios','(objeto)','los cielos','y (objeto)','la tierra'],
  lit='En el principio creó Dios los cielos y la tierra. O bien: Cuando Dios comenzó a crear los cielos y la tierra.',
  nota=['bərēʾšît no lleva artículo (sería bārēʾšît): literalmente ‘en principio de’. Por eso Rashi lo leyó como una oración subordinada, ‘cuando Dios comenzó a crear’.','ʾĕlōhîm tiene forma de plural, pero el verbo bārāʾ está en singular: el sujeto es un solo Dios.','ʾēṯ no se traduce: marca el objeto directo. La Septuaginta tradujo bārāʾ con epoíēsen, ‘hizo’.'],
  fig=[['creacion',0],['creacion',1]]),
]
out=[]
for e in E_:
    vs=verse(e['b'],str(e['c']),str(e['v']))
    assert len(vs)==len(e['tr'])==len(e['gl']),(e['id'],len(vs),len(e['tr']),len(e['gl']))
    toks=[]
    for (txt,lem,m),t,g in zip(vs,e['tr'],e['gl']):
        nums=[n for n in re.findall(r'\d+',lem or '')]
        lems=' · '.join(f"{L[n]['lemma']} (Strong {n})" for n in nums if n in L)
        toks.append([txt.replace('/',''),t,g,dec(m),lems])
    rvb={'Isa':'ISA','Job':'JOB','Gen':'GEN'}[e['b']]
    rv=[x[1] for x in json.load(open(f'/home/claude/concordancia/biblioteca/rv/{rvb}.json'))['c'][str(e['c'])] if x[0]==e['v']][0]
    out.append(dict(rv=rv,id=e['id'],lg='heb',ref=e['ref'],lib=e['lib'],key=e['key'],t=toks,lit=e['lit'],nota=e['nota'],fig=e['fig']))
json.dump(dict(v=1,src={'heb':SRC},I=out),open('/home/claude/concordancia/datos/interlineal.json','w'),ensure_ascii=False,separators=(',',':'))
for o in out:
    print(o['id']);[print('  ',x) for x in o['t']]
