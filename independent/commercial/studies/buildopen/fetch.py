"""Clone the public repositories in sources.tsv at their pinned commits into data/raw/buildopen/repos (git-ignored).
Checks the commit of what is already there and records the licence file's hash. Runs nothing from them."""
import csv,hashlib,json,os,pathlib,subprocess
HERE=pathlib.Path(__file__).resolve().parent; RAW=HERE.parents[1]/'data/raw/buildopen/repos'
ENV={**os.environ,'GIT_TERMINAL_PROMPT':'0'}
def rows(): return [l.split('\t') for l in (HERE/'sources.tsv').read_text().splitlines() if l and l[0]!='#']
def git(d,*a): return subprocess.run(['git','-C',str(d),*a],env=ENV,capture_output=True).stdout
def main():
    RAW.mkdir(parents=True,exist_ok=True); out={}
    for name,url,commit,lic,what in rows():
        d=RAW/name
        if not d.exists():
            subprocess.run(['git','-c','credential.helper=','clone','-q','--filter=blob:none','--no-checkout',url,str(d)],env=ENV,check=True)
            subprocess.run(['git','-C',str(d),'-c','credential.helper=','checkout','-q',commit],env=ENV,check=False)
        have=git(d,'rev-parse','HEAD').decode().strip()
        text=git(d,'show',f'{commit}:{lic}')
        out[name]=dict(url=url,commit=commit,commit_ok=have==commit,commit_date=git(d,'log','-1','--format=%cs').decode().strip(),
            covers=what,licence_file=lic,licence_sha256=hashlib.sha256(text).hexdigest(),licence_first=[l.strip() for l in text.decode('utf8','replace').splitlines() if l.strip()][:3])
        print(name,have==commit,out[name]['commit_date'],out[name]['licence_first'][:1])
    (HERE/'receipts.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__': main()
