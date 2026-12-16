"""Verify the force report, local references and testing routes without hardware."""
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote

from . import ROOT,HERE,DOC,report as r
from ..held import need


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.links=[]
        self.scripts=0

    def handle_starttag(self,tag,attrs):
        data=dict(attrs)
        if "id" in data:
            k=data["id"]
            need(k not in self.ids and k,"duplicate document ID "+k)
            self.ids.add(k)
        if tag=="a" and "href" in data:self.links.append(data["href"])
        if tag=="script":self.scripts+=1
        need(tag not in ("iframe","object","link","form") and "src" not in data,"dependent resource")


@lru_cache(None)
def anchors(path):
    body=path.read_text()
    terms={re.sub(r'[^\w -]','',h.lower().strip()).replace(' ','-')
              for h in re.findall(r'^#+ (.+)$',body,re.M)}
    return terms|set(re.findall(r'\bid="([^"]+)"',body))


def follow(origin,url,allowed):
    if re.match(r"^(?:https?://|mailto:)",url):return 0
    name,_,anchor=unquote(url).partition("#")
    dest=(origin.parent/name).resolve() if name else origin
    need(dest.is_relative_to(ROOT) and dest.exists(),str(origin)+" missing "+url)
    if anchor:
        valid=allowed if dest==r.PAGE else anchors(dest)
        need(anchor in valid,str(origin)+" unknown location "+url)
    return 1


def documents():
    body=r.PAGE.read_text()
    page=Page()
    page.feed(body)
    page.close()
    need(page.scripts==3 and {"findings","replays","identity","replay","geometry","cost"}<=page.ids,
         "page structure")
    entries={entry["name"] for group in r.read_back(body).values() for entry in group}
    targets=page.ids|{"replay/"+name for name in entries}
    sheets=[*sorted(DOC.glob("*.md")),HERE/"README.md",ROOT/"FORCE-PLAN.md"]
    seen=sum(follow(r.PAGE,h,targets) for h in page.links)
    for file in sheets:
        for link in re.findall(r'\]\(([^)]+)\)',file.read_text()):
            seen+=follow(file,link,targets)
    for file in r.FILES:
        for href in re.findall(r'''["']((?:[a-zA-Z0-9_/.-]+\.(?:md|csv|json)|#replay/[\w-]+))["']''',file.read_text()):
            seen+=follow(r.PAGE,href,targets)
    print(f"Checked {len(sheets)} notes and {seen} local references including the replay routes.")
    return seen


def main():
    r.verify()
    documents()


if __name__=="__main__":main()
