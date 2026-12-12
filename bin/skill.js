#!/usr/bin/env node
// skill - Museスキル用パッケージマネージャ
const fs = require('fs'), path = require('path'), os = require('os');
const INDEX_URL = 'https://raw.githubusercontent.com/zixiang0623/muse-skill-get/main/index.json';
const SOURCES = [
  ['zixiang0623/muse-skill-get', ['skills']],
  ['aicodedecode/awesome-muse-skills', ['skills', 'skills-imported']],
];
const DEFAULT_DIR = path.join(os.homedir(), 'workspace', 'custom-skills');
async function get(url, binary) {
  const r = await fetch(url, { headers: { 'User-Agent': 'skill-cli', Accept: 'application/vnd.github+json' } });
  if (!r.ok) throw new Error(r.status);
  return binary ? Buffer.from(await r.arrayBuffer()) : r.json();
}
async function findSkill(name) {
  for (const [repo, bases] of SOURCES) for (const base of bases) {
    try {
      const data = await get(`https://api.github.com/repos/${repo}/contents/${base}/${encodeURIComponent(name)}`);
      if (Array.isArray(data) && data.length) return [repo, `${base}/${name}`];
    } catch {}
  }
  return [null, null];
}
async function downloadTree(repo, p, dest) {
  let count = 0;
  for (const item of await get(`https://api.github.com/repos/${repo}/contents/${p}`)) {
    const target = path.join(dest, item.name);
    if (item.type === 'dir') { fs.mkdirSync(target, { recursive: true }); count += await downloadTree(repo, item.path, target); }
    else if (item.type === 'file') { fs.mkdirSync(path.dirname(target), { recursive: true }); fs.writeFileSync(target, await get(item.download_url, true)); count++; }
  }
  return count;
}
function opt(args, name, def) { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : def; }
async function main() {
  const [cmd, arg, ...rest] = process.argv.slice(2);
  const dir = opt(rest, '--dir', DEFAULT_DIR).replace(/^~/, os.homedir());
  if (cmd === 'get' && arg === '--all') {
    const index = await get(INDEX_URL);
    let ok = 0, skip = 0, fail = 0;
    for (let i = 0; i < index.length; i++) {
      const dest = path.join(dir, index[i].name);
      if (fs.existsSync(dest) && !rest.includes('--force')) { skip++; continue; }
      const [repo, p] = await findSkill(index[i].name);
      if (!repo) { fail++; continue; }
      fs.mkdirSync(dest, { recursive: true });
      try { await downloadTree(repo, p, dest); ok++; } catch { fail++; }
      if ((i + 1) % 100 === 0) console.log(`${i + 1}/${index.length} ...`);
    }
    console.log(`✓ 完了: 入れた${ok}件 / 既存スキップ${skip}件 / 失敗${fail}件`);
  } else if (cmd === 'get') {
    const dest = path.join(dir, arg);
    if (fs.existsSync(dest) && !rest.includes('--force')) { console.log(`もう入ってる: ${dest}（上書きは --force）`); process.exit(1); }
    const [repo, p] = await findSkill(arg);
    if (!repo) { console.log(`見つからない: ${arg}（skill search で探してみて）`); process.exit(1); }
    fs.mkdirSync(dest, { recursive: true });
    const n = await downloadTree(repo, p, dest);
    console.log(`✓ ${arg} を ${dest} に入れた（${n}ファイル, from ${repo}）`);
  } else if (cmd === 'search') {
    const index = await get(INDEX_URL);
    const kw = arg.toLowerCase();
    const hits = index.filter(x => x.name.toLowerCase().includes(kw) || (x.description || '').toLowerCase().includes(kw) || (x.description_ja || '').includes(arg));
    for (const x of hits.slice(0, 50)) console.log(`${x.name.padEnd(40)} ${(x.description_ja || x.description || '').slice(0, 60)}`);
    console.log(`-- ${hits.length}件`);
  } else if (cmd === 'list') {
    if (!fs.existsSync(dir)) { console.log('まだ何も入ってない'); return; }
    const names = fs.readdirSync(dir).filter(n => fs.existsSync(path.join(dir, n, 'SKILL.md'))).sort();
    names.forEach(n => console.log(n)); console.log(`-- ${names.length}件`);
  } else {
    console.log('使い方: skill get <名前> / skill search <キーワード> / skill list');
  }
}
main().catch(e => { console.error('エラー:', e.message); process.exit(1); });
