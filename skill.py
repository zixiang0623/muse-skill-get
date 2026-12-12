#!/usr/bin/env python3
"""skill - Museスキル用パッケージマネージャ
  skill get <名前> [--dir 先] [--force]   スキルを入れる
  skill search <キーワード>                日本語・英語で検索
  skill list [--dir 先]                    インストール済み一覧
レジストリ: github.com/zixiang0623/muse-skill-get (index.json)
公開したい人は repo の skills/ にフォルダを足してPRを送ってください。
"""
import argparse, json, sys, urllib.request, urllib.parse, pathlib

INDEX_URL = "https://raw.githubusercontent.com/zixiang0623/muse-skill-get/main/index.json"
SOURCES = [  # (repo, [base dirs])
    ("zixiang0623/muse-skill-get", ["skills"]),
    ("aicodedecode/awesome-muse-skills", ["skills", "skills-imported"]),
]
DEFAULT_DIR = pathlib.Path.home() / "workspace" / "custom-skills"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "skill-cli", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req) as r:
        return r.read()

def find_skill(name):
    for repo, bases in SOURCES:
        for base in bases:
            try:
                data = json.loads(fetch(f"https://api.github.com/repos/{repo}/contents/{base}/{urllib.parse.quote(name)}"))
                if isinstance(data, list) and data:
                    return repo, f"{base}/{name}"
            except Exception:
                pass
    return None, None

def download_tree(repo, path, dest):
    count = 0
    for item in json.loads(fetch(f"https://api.github.com/repos/{repo}/contents/{path}")):
        target = dest / item["name"]
        if item["type"] == "dir":
            target.mkdir(parents=True, exist_ok=True)
            count += download_tree(repo, item["path"], target)
        elif item["type"] == "file":
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(fetch(item["download_url"]))
            count += 1
    return count

def cmd_get(args):
    if args.all:
        index = json.loads(fetch(INDEX_URL))
        from concurrent.futures import ThreadPoolExecutor
        def one(x):
            dest = pathlib.Path(args.dir).expanduser() / x["name"]
            if dest.exists() and not args.force:
                return "skip"
            for repo, bases in [("aicodedecode/awesome-muse-skills", ["skills-imported", "skills"]), ("zixiang0623/muse-skill-get", ["skills"])]:
                for base in bases:
                    try:
                        data = fetch(f"https://raw.githubusercontent.com/{repo}/main/{base}/{x['name']}/SKILL.md")
                        dest.mkdir(parents=True, exist_ok=True)
                        (dest / "SKILL.md").write_bytes(data)
                        return "ok"
                    except Exception:
                        pass
            return "fail"
        with ThreadPoolExecutor(max_workers=64) as ex:
            results = list(ex.map(one, index))
        ok, skip, fail = results.count("ok"), results.count("skip"), results.count("fail")
        print(f"✓ 完了: 入れた{ok}件 / 既存スキップ{skip}件 / 失敗{fail}件")
        return 0
    dest = pathlib.Path(args.dir).expanduser() / args.name
    if dest.exists() and not args.force:
        print(f"もう入ってる: {dest}（上書きは --force）"); return 1
    repo, path = find_skill(args.name)
    if not repo:
        print(f"見つからない: {args.name}（skill search で探してみて）"); return 1
    dest.mkdir(parents=True, exist_ok=True)
    n = download_tree(repo, path, dest)
    print(f"✓ {args.name} を {dest} に入れた（{n}ファイル, from {repo}）")
    return 0

def cmd_search(args):
    try:
        index = json.loads(fetch(INDEX_URL))
    except Exception as e:
        print(f"検索失敗: {e}"); return 1
    kw = args.keyword.lower()
    hits = [x for x in index if kw in x["name"].lower() or kw in x.get("description","").lower() or kw in x.get("description_ja","")]
    for x in hits[:50]:
        desc = (x.get("description_ja") or x.get("description") or "")[:60]
        print(f"{x['name']:<40} {desc}")
    print(f"-- {len(hits)}件")
    return 0

def cmd_list(args):
    root = pathlib.Path(args.dir).expanduser()
    if not root.exists():
        print("まだ何も入ってない"); return 0
    names = sorted(d.name for d in root.iterdir() if (d / "SKILL.md").exists())
    for n in names: print(n)
    print(f"-- {len(names)}件")
    return 0

def main():
    p = argparse.ArgumentParser(prog="skill")
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("get"); g.add_argument("name", nargs="?", default=""); g.add_argument("--all", action="store_true"); g.add_argument("--dir", default=str(DEFAULT_DIR)); g.add_argument("--force", action="store_true"); g.set_defaults(fn=cmd_get)
    s = sub.add_parser("search"); s.add_argument("keyword"); s.set_defaults(fn=cmd_search)
    l = sub.add_parser("list"); l.add_argument("--dir", default=str(DEFAULT_DIR)); l.set_defaults(fn=cmd_list)
    args = p.parse_args()
    sys.exit(args.fn(args))

if __name__ == "__main__":
    main()
