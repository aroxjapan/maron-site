# まろんグループホーム ホームページ 更新手順（Claude用メモ）

公開URL: https://maron.aroxjapan.com/ （GitHub Pages / このリポジトリの main ブランチ直下を公開）

## 構成
- `src/` … 元データ。ここを直してから組み立てる（HTMLを直接手で直さない）
  - `src/build.py` … サイトを組み立てるスクリプト（Python3標準ライブラリのみ）
  - `src/homes.json` … 各ホームの情報（定員・家賃・空き状況・写真・間取り）、共通費用
  - `src/posts/*.md` … ブログ記事（ファイル名 `YYYY-MM-DD-英字スラッグ.md`）
  - `src/style.css` … デザイン
  - `src/form.json` … 問い合わせ・応募フォームの送信先（Googleフォーム）
  - `src/tools/` … 写真・動画の顔ぼかし（faceblur.py / videoblur.py、OpenCVとffmpegが必要）
- `img/`（写真）、`video/`（動画）、`CNAME`、`.nojekyll` … 公開フォルダにそのまま置く素材

## 更新のしかた
1. `src/` の該当ファイルを直す（記事追加は posts/ に既存記事をまねて .md を作り、写真は img/blog/ に置く）
2. リポジトリ直下で `python3 src/build.py` を実行（直下のHTMLが作り直される。img/ video/ src/ などは消えない）
3. 変更をコミットして main に push → 1〜2分で公開に反映

## 方針
- 利用者さんの顔が写る写真・動画は、薄いぼかし（顔がなんとなくわかる程度）を入れる。ケーキの名前・年齢はぼかさない
- 問い合わせ先メール: info.maron@aroxjapan.com（Gmail akiraiwatani@gmail.com に転送）
- フォームの回答は Googleフォーム「まろんHP受付フォーム（お問い合わせ・職員応募）」（akiraiwatani@gmail.com）に届く
- サテライト型住居は詳細を載せない
