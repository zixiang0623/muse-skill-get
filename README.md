# muse-skill-get

Muse（Metaの個人AIエージェント）用スキルのパッケージマネージャ。npmの `npm install` みたいに、スキルを名前で入れる。

## 使い方

```bash
# インストール（1回だけ）
curl -fsSL https://raw.githubusercontent.com/zixiang0623/muse-skill-get/main/skill.py -o skill && chmod +x skill

./skill search 旅行        # 日本語・英語で検索（3,411件）
./skill get 100x           # スキルを入れる
./skill get 3d-designer --dir ~/workspace/custom-skills
./skill list               # 入ってるもの一覧
```

既定のインストール先は `~/workspace/custom-skills/`。Museがそこを読んでスキルを使えるようになる。

## スキルを公開したい人へ

このrepoの `skills/<名前>/SKILL.md` を足してPRを送ってください。`skill get <名前>` で誰でも入れられるようになります。

SKILL.md の先頭に frontmatter を書いてください:

```markdown
---
name: my-skill
description: 何をするスキルか、いつ使うか
---
```

## 注意

スキルはAIへの指示文です。入れる前に中身（SKILL.md）を必ず確認してください。
初期カタログは [aicodedecode/awesome-muse-skills](https://github.com/aicodedecode/awesome-muse-skills) の索引です。
