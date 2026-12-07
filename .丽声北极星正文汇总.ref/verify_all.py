import json, os, re, sys, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.dirname(os.path.abspath(__file__))
POL = os.path.join(ROOT, 'Polaris', 'Polaris_Phonics')
align = json.load(open(os.path.join(DATA, 'alignment.json'), encoding='utf-8'))

files = [os.path.join(r, f) for r, d, ff in os.walk(POL) for f in ff if f.endswith('.html')]
print('files', len(files))
errs = []
jsdir = os.path.join(DATA, '_jscheck_all')
os.makedirs(jsdir, exist_ok=True)
for p in files:
    s = open(p, encoding='utf-8').read()
    name = os.path.basename(p)
    checks = {
        'step1': '第一步 · 盲听整本' in s,
        'step2': '第二步 · 连贯跟读' in s,
        'step9': '第九步 · 合书复述' in s,
        'stepper': 'id="stepper"' in s,
        'home': 'yyHomeBtn' in s,
        'gloss': 'const GLOSS=' in s,
        'glosstok': 'gloss-tok' in s,
        '3step-js': 'showStep' in s and 'makeSlider' in s,
    }
    bad = [k for k, v in checks.items() if not v]
    # SEGS match Excel body
    segm = re.search(r'const SEGS=(\[.*?\]);', s, re.S)
    if not segm:
        bad.append('NO SEGS')
    else:
        segs = json.loads(segm.group(1))
        # find book key by title
        titlem = re.search(r'<div class="title">(.*?)</div>', s, re.S)
        title = titlem.group(1) if titlem else ''
        key = None
        for k, v in align.items():
            if k.replace('？','?').replace('’',"'") == title.replace('？','?').replace('’',"'"):
                key = k; break
        if not key:
            bad.append('NO ALIGN KEY')
        elif segs != align[key]['body']:
            bad.append('SEGS MISMATCH')
    # JS syntax
    jsm = re.search(r'<script>(.*?)</script>', s, re.S)
    if jsm:
        jp = os.path.join(jsdir, re.sub(r'[^A-Za-z0-9]+', '_', name) + '.js')
        open(jp, 'w', encoding='utf-8').write(jsm.group(1))
    if bad:
        errs.append((name, bad))

print('with issues', len(errs))
for e in errs[:30]: print(e)

# node --check all
jp = os.path.join(jsdir, '*.js')
res = subprocess.run(['node', '-e', '''
const fs=require('fs'),p=require('path'),dir=process.argv[1];
let bad=[];
for(const f of fs.readdirSync(dir)){if(!f.endsWith('.js'))continue;
 try{new (require('vm').Script)(fs.readFileSync(p.join(dir,f),'utf8'));}catch(e){bad.push(f+': '+e.message);}}
console.log('js files',fs.readdirSync(dir).filter(x=>x.endsWith('.js')).length,'syntax errors',bad.length);
bad.slice(0,20).forEach(x=>console.log(x));
''', jsdir], capture_output=True, text=True)
print(res.stdout)
