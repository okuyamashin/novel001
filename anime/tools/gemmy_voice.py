"""Python 3.9+   配役確認は引数なし。生成は --generate （ElevenLabsのクレジットを使用）。"""
import argparse, getpass, json, os, wave, re
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
cast = {"ジェミー": ("Ryo","RZgSAueB7erMrULNi9qT"), "スコー": ("Sakura","Mre81FT5WrNgC4rax2Lu")}
# [casually] などの演技タグは eleven_v3 専用。ほかのモデルでは外して送る
# 漢字《かな》と書くと、かなの読みで送る
lines = [
 ("スコー","先生、死んだ人の明日の運勢って、占えますか？",0.85),
 ("ジェミー","占ったことはありませんね。でも、生年月日がわかれば、できると思いますよ。",0.45),
 ("スコー","よかった。",1.25),
 ("スコー","[casually] 姉《あね》なんです。先週、死んだんですけど。",0.6)]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--generate',action='store_true')
p.add_argument('--model',default='eleven_v3')
a=p.parse_args()
if not re.fullmatch('[a-zA-Z0-9_-]+',a.model): p.error('モデルIDを確認してください')
if not a.model.startswith('eleven_v3'):
    lines=[(w,re.sub(r'\[[^\]]*\]\s*','',t),g) for w,t,g in lines]
for who,line,gap in lines: print(who,cast[who][0],line)
if not a.generate: raise SystemExit('確認のみ。音声生成は --generate を付けて実行してください。')
folder=Path(__file__).resolve().parent/a.model
folder.mkdir(exist_ok=True)
def find_key():
    names=('ELEVENLABS_API_KEY','ELEVEN_LABS_API_KEY')
    for n in names:
        if os.getenv(n): return os.environ[n].strip()
    # リポジトリ直下、その一つ上の順に .env を探す
    root=Path(__file__).resolve().parents[2]
    for env in (root/'.env',root.parent/'.env'):
        if not env.is_file(): continue
        for row in env.read_text(encoding='utf-8-sig').splitlines():
            n,eq,v=row.strip().removeprefix('export ').partition('=')
            v=v.strip().strip('"\'')
            if eq and n.strip() in names and v: return v
    return None
def spoken(t): return re.sub(r'[一-龠々]+《([^》]+)》',r'\1',t)
def save(path,data):
    with wave.open(str(path),'wb') as f:
        f.setparams((1,2,24000,0,'NONE','NONE'))
        f.writeframes(data)
key=None
mix=bytearray()
for i,(who,line,gap) in enumerate(lines,1):
    name,vid=cast[who]
    path=folder/f'{i:02}_{name}.wav'
    if path.exists():
        with wave.open(str(path)) as f: data=f.readframes(f.getnframes())
    else:
        key=key or find_key() or getpass.getpass('ElevenLabs APIキー（非表示）: ').strip()
        if not key: raise SystemExit('中止しました')
        req=Request(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=pcm_24000',
          data=json.dumps(dict(text=spoken(line),model_id=a.model,language_code='ja')).encode(),
          headers={'xi-api-key':key,'Content-Type':'application/json','Accept':'audio/pcm'})
        try:
            with urlopen(req,timeout=90) as r:
                if 'json' in r.headers.get_content_type(): raise SystemExit('音声を取得できませんでした')
                data=r.read()
        except HTTPError as e: raise SystemExit(f'HTTP {e.code} キーの権限、声とモデルの利用可否、残高を確認してください')
        except URLError: raise SystemExit('接続できません。通信環境を確認してください')
        if not data or len(data)%2: raise SystemExit('音声データが不完全です')
        save(path,data)
    mix.extend(data)
    mix.extend(bytes(2*round(gap*24000)))
save(folder/'opening.wav',mix)
print(folder/'opening.wav')
