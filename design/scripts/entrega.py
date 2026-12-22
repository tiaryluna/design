"""Design 1.6.0. Execute com Python 3.11+ em uma pasta de projeto dedicada."""
import hashlib, json, subprocess, sys, zipfile, tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
WEIGHTS = dict(fidelidade=25, conteudo=20, composicao=15, leitura=15,
               tipografia=10, elementos=10, didatica=5)
FOLDERS = ['01 - PNG','02 - SVG','03 - PDF','04 - Elementos','05 - Fundos','06 - Fontes','07 - Revisao']
EXT = [{'.png'},{'.svg'},{'.pdf'},{'.svg','.png','.webp','.jpg','.jpeg'},
       {'.png','.svg','.webp','.jpg','.jpeg'},{'.ttf','.otf','.woff','.woff2','.txt','.md'},
       {'.pdf','.png','.json'}]

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')

def note(value):
    require(isinstance(value,str) and len(value.strip())>=12,'Observação ausente ou insuficiente')

def init(p):
    p.mkdir(parents=True,exist_ok=True)
    require(not any(p.iterdir()),'Use uma pasta vazia')
    for name in FOLDERS:
        (p/name).mkdir()
    save(p/'execucao.json',dict(versao='1.6.0',carrossel=False,
        etapas={str(i):'' for i in range(1,15)},referencias={},propostas=['','',''],
        escolha=None,storyboard=[],recursos={},dispensas={},revisao={},criticos=None))

def audit(args):
    run=subprocess.run([sys.executable,*map(str,args),'--strict','--json'],
        capture_output=True,encoding='utf8',env={**__import__('os').environ,'PYTHONUTF8':'1'})
    require(run.returncode==0,'Auditoria reprovada: '+(run.stderr or run.stdout)[-1200:])
    return json.loads(run.stdout)

def validate(p, gate):
    d=json.loads((p/'execucao.json').read_text(encoding='utf8'))
    require(d['versao']=='1.6.0' and type(d['carrossel']) is bool,'Versão ou modalidade')
    for i in range(1,[0,3,7,9,14,14][gate]+1):
        note(d['etapas'][str(i)])
    refs={}
    for key,obs in d['referencias'].items():
        note(obs)
        file=(ROOT/key).resolve()
        require(file.is_relative_to(ROOT/'assets') and file.is_file(),'Referência ausente '+key)
        refs[file.relative_to(ROOT).as_posix()]=sha(file)
    for prefix,n in [('refs/',3),('approved/',2),('refs/carrossel/',5 if d['carrossel'] else 0)]:
        require(len({v for k,v in refs.items() if k.startswith('assets/'+prefix)
            and Path(k).suffix.lower() in ('.webp','.png','.jpg','.svg','.jpeg')
            and not (prefix=='refs/' and '/carrossel/' in k)})>=n,'Referências insuficientes '+prefix)
    for key in ['references/guia.md','references/direcao.md','references/catalogo.md',
                'references/matriz-decisao.md','references/autorais.md','assets/autorais/manifest.json']+(
                ['references/carrossel.md'] if d['carrossel'] else []):
        refs[key]=sha(ROOT/key)
    if gate>=2:
        for option in d['propostas']:
            note(option)
        require(len({x.strip().casefold() for x in d['propostas']})>=3 and
                type(d['escolha']) is int and 1<=d['escolha']<=len(d['propostas']),'Rever alternativas')
        if d['carrossel']:
            require(len(d['storyboard'])>=2,'Storyboard ausente')
            for line in d['storyboard']:
                note(line)
    if gate<3:
        return
    groups=[]
    for name,allowed in zip(FOLDERS,EXT):
        files=[]
        for f in sorted((p/name).rglob('*')):
            require(not f.is_symlink() and f.resolve().is_relative_to(p),'Caminho externo')
            if f.is_file():
                require(f.suffix.lower() in allowed and f.stat().st_size>0,'Arquivo indevido '+f.name)
                files.append(f)
        groups.append(files)
    png,svg,pdf,art,bg,fonts,review=groups
    require(png and [x.stem for x in png]==[x.stem for x in svg] and
            all(x.parent in (p/FOLDERS[0],p/FOLDERS[1]) for x in png+svg),'Pares PNG/SVG')
    require(not d['carrossel'] or len(png)==len(d['storyboard']),'Quantidade de páginas')
    for key,files in [('elementos',art),('fundos',bg),('fontes',fonts)]:
        if not files:
            note(d['dispensas'][key])
        for f in files:
            note(d['recursos'][f.relative_to(p).as_posix()])
    if fonts:
        require(any(f.suffix.lower() in ('.txt','.md') for f in fonts),'Licença ausente')
    for f in svg:
        tree=ET.parse(f)
        require(tree.getroot().tag.endswith('svg') and tree.findall('.//{*}text')
            and '@font-face' in f.read_text(encoding='utf8'),'SVG sem texto ou fontes incorporadas')
    if gate==3:
        return
    require(d['criticos']==[],'Revisar falhas críticas')
    rev=p/FOLDERS[-1]
    sheet=rev/'Prancha.png'
    require(sheet in review,'Prancha ausente')
    scores={}
    for f in png:
        item=d['revisao'][f.stem]
        for scale in ['100','50','25']:
            note(item[scale])
        total=0
        for k,w in WEIGHTS.items():
            n,why=item[k]
            note(why)
            require(type(n) is int and 7*w<=10*n<=10*w,'Critério reprovado '+k)
            total+=n
        require(total>=90,'Nota abaixo de 90')
        scores[f.stem]=total
    files=png+svg+art+bg+fonts+[sheet,p/'execucao.json']
    state=dict(referencias=refs,notas=scores,arquivos={f.relative_to(p).as_posix():sha(f) for f in files})
    lock=p/'auditoria.json'
    state['documentos']={x.relative_to(p).as_posix():sha(x) for x in pdf+[p/'LEIA-ME.pdf',rev/'Relatorio-de-Qualidade.pdf']}
    if gate==4:
        reports=[]
        for s,g in zip(svg,png):
            report=audit([ROOT/'scripts/auditar_peca.py',s,'--png',g])
            require(report['error_count']==report['warning_count']==0,'Alertas técnicos')
            reports.append(dict(pagina=s.stem,erros=0,alertas=0))
        if d['carrossel']:
            report=audit([ROOT/'scripts/carrossel.py','validate',p/FOLDERS[1],'--png-dir',p/FOLDERS[0]])
            require(report['total_pages']==len(png) and not report['collective_issues'],'Auditoria coletiva')
        save(lock,dict(state,relatorios=reports))
        return
    old=json.loads(lock.read_text(encoding='utf8'))
    require(all(old[k]==v for k,v in state.items()),'Alteração após auditoria. Repita a etapa 4')
    validate(p,4)  # reexecuta auditorias, mesmo com recibo pré-existente
    require(len(pdf)==1,'Exige um PDF consolidado')
    manual=p/'LEIA-ME.pdf'
    quality=rev/'Relatorio-de-Qualidade.pdf'
    require(set(review)=={sheet,quality},'Revise arquivos de revisão')
    from PIL import Image
    for f in png+[sheet]:
        with Image.open(f) as im:
            require(im.format=='PNG','PNG inválido')
            im.verify()
    for f in pdf+[manual,quality]:
        data=f.read_bytes()
        require(data.startswith(b'%PDF-') and b'%%EOF' in data[-1024:],'PDF inválido')
    out=p/'entrega'
    require(not out.exists(),'Preserve a entrega anterior em outra pasta')
    with tempfile.TemporaryDirectory(dir=p) as temp:
        dest=Path(temp)/'entrega'
        dest.mkdir()
        for kind,items in [('Essencial',png+svg+pdf),('Completo',png+svg+pdf+art+bg+fonts+review+[manual])]:
            mapping={f.relative_to(p).as_posix():f for f in items}
            if kind=='Completo':
                mapping[FOLDERS[-1]+'/Execucao.json']=p/'execucao.json'
                mapping[FOLDERS[-1]+'/Validacao-Tecnica.json']=lock
            path=dest/(p.name+'-'+kind+'.zip')
            with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
                for name,f in mapping.items():
                    z.write(f,name)
            with zipfile.ZipFile(path) as z:
                require(z.testzip() is None and set(z.namelist())==set(mapping)
                    and all(z.read(k)==f.read_bytes() for k,f in mapping.items()),'ZIP inválido')
        dest.rename(out)
    print('Entrega validada',scores)

if __name__=='__main__':
    try:
        action,folder=sys.argv[1:]
        project=Path(folder).resolve()
        if action=='iniciar':
            init(project)
        else:
            require(action in ('1','2','3','4','5'),'Use iniciar ou 1 a 5')
            validate(project,int(action))
            print('Controle',action,'OK')
    except Exception as e:
        sys.exit('Pendente: '+str(e))
