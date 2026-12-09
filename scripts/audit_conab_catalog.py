"""Discover and inspect Conab cost archives without publishing their values.

Walk only the official archive tree and links explicitly listed there.
Record editions individually. The generic audit does not claim that every
workbook has been normalized or that its costs are interchangeable.
"""
import argparse
import hashlib
import json
import re
from collections import Counter, deque
from urllib.parse import urljoin, urlparse, unquote

from inspect_conab_costs import BASE, MAX_HTML, MAX_FILE, Links, checked, get
from normalize_conab_costs import workbook_rows, norm

ROOTS=("agricolas","pecuarios","sociobiodiversidade")
MAX_FOLDERS=32
MAX_PAGES=20
MAX_ARCHIVES=200

# The livestock parent is an empty listing on the current portal. These
# four actual category pages were independently verified on gov.br.
LIVESTOCK_LISTINGS=(
    ("pecuarios/avicultura-de-corte","pecuarios/avicultura-de-corte/avicultura-de-corte"),
    ("pecuarios/bovinocultura-de-leite","pecuarios/bovinocultura-de-leite/bovinocultura-de-leite"),
    ("pecuarios/caprinocultura-e-ovinocultura-de-corte","pecuarios/caprinocultura-e-ovinocultura-de-corte"),
    ("pecuarios/suinocultura","pecuarios/suinocultura/suinocultura"),
)


def listed_archives(folder,listing):
    """Use only actual official links; paginate the ten-item category lists."""
    prefix=urlparse(BASE+folder).path.rstrip("/")+"/"
    found={}
    for offset in range(0,200,10):
        page=BASE+listing+("?b_start:int="+str(offset) if offset else "")
        parser=Links()
        parser.feed(get(page,MAX_HTML).decode("utf-8"))
        entries={}
        for href,label in parser.links:
            target=urljoin(page,href)
            u=urlparse(target)
            path=unquote(u.path).rstrip("/")
            if (u.scheme!="https" or u.netloc!="www.gov.br" or u.query or u.fragment
                    or not path.startswith(prefix) or ".." in path.split("/")):
                continue
            suffix=path[len(prefix):]
            if suffix.endswith("/view") and suffix.count("/")==1:
                entries[target.rstrip("/")]=label
            elif "/" not in suffix and re.search(r"\.xlsx?$",suffix,re.I):
                entries[target.rstrip("/")+"/view"]=label
        new=set(entries)-set(found)
        if not new:
            break
        for key in sorted(new):
            checked(key)
            found[key]=entries[key]
    else:
        raise ValueError("Category pagination limit reached: "+listing)
    if not found:
        raise ValueError("Category returned no archive links: "+listing)
    print("CATEGORY_LISTING",listing,len(found),flush=True)
    return found



def discover(root):
    if root not in ROOTS:
        raise ValueError("Unknown archive root")
    if root=="pecuarios":
        result={}
        for folder,listing in LIVESTOCK_LISTINGS:
            result.update(listed_archives(folder,listing))
        return sorted(result.items())
    root_url=BASE+root
    todo=deque([root_url])
    visited=set()
    archives={}
    while todo:
        folder=todo.popleft()
        if folder in visited:
            continue
        if len(visited)>=MAX_FOLDERS:
            raise ValueError("Folder limit reached; audit incomplete")
        visited.add(folder)
        previous=set()
        for offset in range(0,MAX_PAGES*20,20):
            page=folder+("?b_start:int="+str(offset) if offset else "")
            parser=Links()
            parser.feed(get(page,MAX_HTML).decode("utf-8"))
            direct={}
            parent=urlparse(folder).path.rstrip("/")
            for href,label in parser.links:
                target=urljoin(page,href)
                u=urlparse(target)
                if u.scheme!="https" or u.netloc!="www.gov.br" or u.query or u.fragment:
                    continue
                path=unquote(u.path).rstrip("/")
                if not path.startswith(parent+"/"):
                    continue
                suffix=path[len(parent)+1:]
                if suffix.count("/")>1 or not suffix or ".." in suffix.split("/"):
                    continue
                if suffix.endswith("/view"):
                    direct[target]=(label,"view")
                elif "/" not in suffix and re.fullmatch(r"[a-zA-Z0-9_.-]+",suffix):
                    # Folder links can appear in navigation; only retain
                    # directly nested links, excluding known UI actions.
                    if suffix not in ("view","folder_contents","@@download","@@search","rss.xml","index_html"):
                        direct[target]=(label,"item")
            current=set(direct)
            new=current-previous
            if not new:
                break
            previous.update(current)
            for target in sorted(new):
                label,kind=direct[target]
                checked(target)
                if kind=="view":
                    archives[target]=label
                elif re.search(r"\.xlsx?$",urlparse(target).path,re.I):
                    archives[target+"/view"]=label
                elif target not in visited and target not in todo:
                    todo.append(target)
            if len(archives)>MAX_ARCHIVES:
                raise ValueError("Archive limit reached; audit incomplete")
        else:
            raise ValueError("Pagination limit reached; audit incomplete")
    if root=="agricolas":
        archives.update(listed_archives("agricolas/milho","agricolas/milho"))
    if not archives:
        raise ValueError("No official archives discovered")
    return sorted(archives.items())


def download(view):
    parser=Links()
    parser.feed(get(view,MAX_HTML).decode("utf-8"))
    expected=unquote(urlparse(view).path.removesuffix("/view"))
    urls=set()
    for href,_ in parser.links:
        target=urljoin(view,href)
        if unquote(urlparse(target).path) in (expected+"/@@download/file",expected+"/@@download"):
            urls.add(checked(target))
    if len(urls)!=1:
        raise ValueError("Unambiguous official download link not found")
    url=urls.pop()
    raw=get(url,MAX_FILE)
    return url,raw


def audit_archive(view,label):
    url,raw=download(view)
    sheets=0
    cost_labels=Counter()
    headers=Counter()
    for name,rows in workbook_rows(raw):
        sheets+=1
        if norm(name)=="INDICE":
            continue
        for row in rows:
            for v in row:
                if not isinstance(v,str) or len(v)>180:
                    continue
                t=norm(v)
                if t.startswith(("CUSTO VARIAVEL","CUSTO OPERACIONAL","CUSTO TOTAL")):
                    cost_labels[t.split("(")[0].strip()]+=1
                if t.startswith(("R$/","(R$/","CUSTO POR","CUSTO /")):
                    headers[t]+=1
    if not sheets:
        raise ValueError("No worksheets")
    return {"label":label,"view":view,"download":url,"sha256":hashlib.sha256(raw).hexdigest(),
            "worksheets":sheets,"summary_labels":dict(cost_labels),
            "unit_headers":dict(headers),"status":"inspected_not_normalized"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",choices=ROOTS)
    p.add_argument("--shard",type=int,default=0)
    p.add_argument("--shards",type=int,default=1)
    p.add_argument("--inventory-only",action="store_true")
    args=p.parse_args()
    if not 1<=args.shards<=12 or not 0<=args.shard<args.shards:
        p.error("Invalid shard")
    entries=discover(args.root)
    print("CATALOG_DISCOVERED",args.root,len(entries),flush=True)
    for view,label in entries:
        print("CATALOG_FILE",json.dumps([label,view],ensure_ascii=False))
    if args.inventory_only:
        return
    selected=entries[args.shard::args.shards]
    results=[]
    for view,label in selected:
        try:
            result=audit_archive(view,label)
        except (ValueError,OSError,RuntimeError) as exc:
            result={"label":label,"view":view,"status":"review","reason":str(exc)[:300]}
        results.append(result)
        print("ARCHIVE_RESULT",json.dumps(result,ensure_ascii=False),flush=True)
    counts=Counter(r["status"] for r in results)
    print("CATALOG_AUDIT_TOTAL",json.dumps({"root":args.root,"catalog_entries":len(entries),
          "shard":args.shard,"shards":args.shards,"counts":dict(counts),
          "worksheets":sum(r.get("worksheets",0) for r in results)},ensure_ascii=False),flush=True)
    # Failed archives remain explicitly visible and must not masquerade as
    # a successful complete audit.
    if counts["review"]:
        raise SystemExit(1)


if __name__=="__main__":
    main()
