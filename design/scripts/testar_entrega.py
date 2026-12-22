"""Teste de integração com peça sintética, sem distribuição."""
from pathlib import Path
import tempfile,sys,json,base64,zipfile
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parent))
import entrega as e

def reject(p,g):
    try: e.validate(p,g)
    except (ValueError,KeyError,FileNotFoundError,TypeError): return
    raise AssertionError('Deveria bloquear')

with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'Teste'
    e.init(p)
    reject(p,1)
    a,b,c,art,bg,font,rev=[p/x for x in e.FOLDERS]
    msg='Teste sintético de integração'
    j=p/'execucao.json'
    d=json.loads(j.read_text(encoding='utf8'))
    d.update(etapas={str(i):msg for i in range(1,15)},criticos=[],
        propostas=[msg+str(i) for i in range(3)],escolha=1,
        referencias={f'assets/{k}':msg for k in ['refs/01.webp','refs/02.webp','refs/03.webp','approved/M01.png','approved/M02.png']},
        dispensas={k:msg for k in ['fontes','fundos','elementos']},
        revisao={'01':{'25':msg,'50':msg,'100':msg,**{k:[v,msg] for k,v in e.WEIGHTS.items()}}})
    f=e.ROOT/'assets/fonts/roboto/Roboto_400Regular.ttf'
    data=base64.b64encode(f.read_bytes()).decode()
    (b/'01.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080"><style>@font-face{{font-family:Roboto;src:url(data:font/ttf;base64,{data})}}</style><rect width="1920" height="1080" fill="#ffffff"/><text x="200" y="400" font-family="Roboto" font-size="60" fill="#000000">Teste</text></svg>',encoding='utf8')
    im=Image.new('RGB',(1920,1080),'white')
    ImageDraw.Draw(im).text((200,400),'Teste',font=ImageFont.truetype(str(f),60),anchor='ls',fill='black')
    im.save(a/'01.png')
    im.save(rev/'Prancha.png')
    for file in [c/'Teste.pdf',rev/'Relatorio-de-Qualidade.pdf',p/'LEIA-ME.pdf']:
        im.save(file)
    e.save(j,d)
    for i in range(1,5):e.validate(p,i)
    d['revisao']['01']['leitura'][0]=5
    e.save(j,d)
    reject(p,4)
    d['revisao']['01']['leitura'][0]=15
    e.save(j,d)
    svg=b/'01.svg'
    original=svg.read_bytes()
    svg.write_bytes(original+b' ')
    reject(p,5)
    svg.write_bytes(original)
    e.validate(p,5)
    reject(p,5)
    for kind,size in [('Essencial',3),('Completo',8)]:
        with zipfile.ZipFile(p/'entrega'/('Teste-'+kind+'.zip')) as z:
            assert len(z.namelist())==size and not z.testzip()
    print('PASS: bloqueios, auditoria real, integridade dos dois ZIPs e preservação')
