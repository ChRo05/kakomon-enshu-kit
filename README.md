# kakomon-enshu-kit（過去問演習キット）

ITパスポート（IP）・基本情報（FE）・応用情報（AP）の過去問を、くり返し解いて記録するGoogleスプレッドシートの配布ページと操作マニュアル。

- 配布ページ：https://chro05.github.io/kakomon-enshu-kit/
- 操作マニュアル：https://chro05.github.io/kakomon-enshu-kit/manual/

配布元：学習教材コンテンツ事務局　制作：個人開発。無料。

## 配っているもの

| 試験 | 収録 | シート |
|---|---|---|
| IP | 令和3〜8年度の6回・600問 | https://docs.google.com/spreadsheets/d/1dPPGGHTCJyFriaewMqnN9QljSjWGY9RSU8vhs0w-tkg/copy |
| FE | 令和5〜8年度の4回・104問（科目A・科目Bの公開問題） | https://docs.google.com/spreadsheets/d/1T8uoUgV5Bbz5cKyV9rx8LSdQgHQ_ti5K2FawxhKnXpU/copy |
| AP | 令和3年春〜令和7年秋の10回・800問（科目A）、科目Bは自己採点の記録 | https://docs.google.com/spreadsheets/d/16rJdhD7HhogH9qRrYaYA7j7zrWQz-uN7xocRprAO0oI/copy |

シートはGoogleスプレッドシートが正。このリポジトリには、ページとマニュアルだけを置く。問題文は載せない。

## 作り方

```
pip install qrcode pillow
python3 build/build.py     # img/ の画面写真 → index.html と manual/index.html
```

文を直すときは build/build.py を直して、作り直す。HTMLは直接直さない。

## 直すとき

- ITパスポートの過去問は、専用サイトが2027年1月28日 19:00に終わるため場所が変わる（IPA 2026-12-24発表）。新しい場所が分かったら、build.py の「問題PDFの場所」を直す
- 紹介動画を差し替えるときは、build.py の YOUTUBE を直す

## 出典

- 正解：IPAの解答例。分野：IPAのシラバス（IP Ver.1.6.5／FE Ver.1.9.2／AP Ver.1.7.2）に照らしてAIが付けたもので、IPA公式の分類ではない
- IPA「過去問題」https://www.ipa.go.jp/shiken/mondai-kaiotu/index.html
- IPAが作成・承認・推薦したものではない
