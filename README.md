# 新ひろくん五法スクリーニング

日経225構成銘柄の中から、新ひろくん五法の入口条件に合う銘柄を自動で探す道具です。
平日の大引け後に自動実行され、結果ページが更新されます。無料で使えます。

## 条件

- 終値が75日線より上
- 終値が5日線より下
- 陰線（終値が始値より下）
- RSI14（単純平均）が40未満
- 終値が1万円未満

結果はRSIの低い順に並びます。シグナル銘柄数でバッチが付きます。

| シグナル数 | バッチ |
|---|---|
| 0〜5銘柄 | 強 |
| 6〜14銘柄 | 弱 |
| 15銘柄以上 | 危険 |

※仮想検証用のスクリーニングです。投資助言ではありません。

## セットアップ手順（初回だけ）

### 1. GitHubアカウントを作る

1. https://github.com/signup を開く
2. メールアドレス・パスワード・ユーザー名を入力して登録する（無料プランでOK）

### 2. リポジトリ（置き場所）を作る

1. GitHubにログインし、右上の「+」→「New repository」
2. Repository name に `goho-screening` と入力
3. **Public** を選ぶ（無料でページ公開するため。個人情報は入っていません）
4. 「Create repository」を押す

### 3. ファイルをアップロードする

1. 作ったリポジトリのページで「uploading an existing file」を押す
2. このフォルダの中身を全部ドラッグ＆ドロップする
   - `screen.py`、`constituents.csv`、`README.md`、`docs` フォルダ、`.github` フォルダ
   - ※ `.github` フォルダが隠れて見えない場合は、ファイル選択画面で表示を切り替えるか、
     先に他のファイルを上げてから「Add file」→「Create new file」で
     `.github/workflows/screen.yml` という名前のファイルを作り、中身を貼り付ける
3. 「Commit changes」を押す

### 4. 自動実行を有効にする

1. リポジトリ上部の「Actions」タブを開く
2. 「I understand my workflows, go ahead and enable them」が出たら押す
3. 左の「新ひろくん五法スクリーニング」→「Run workflow」で一度手動実行して、緑のチェックが付くか確認する

以降は平日16:30ごろに自動実行されます（祝日は前営業日の結果のままです）。

### 5. 結果ページを公開する

1. リポジトリの「Settings」→ 左メニュー「Pages」
2. Source で「Deploy from a branch」を選び、Branch は `main`、フォルダは `/docs` にして「Save」
3. 数分待つと `https://ユーザー名.github.io/goho-screening/` で結果が見られます
   （スマホでブックマークしておくと便利です）

## 自分のパソコンで動かす場合

Python 3 があれば追加インストールなしで動きます。

```bash
python screen.py
```

`docs/index.html` に結果ページ、`docs/results.json` に機械可読な結果が出力されます。

## 構成銘柄リストについて

`constituents.csv` は検証で使った日経225構成銘柄（225銘柄）です。
構成銘柄が入れ替わったら、このファイルを書き換えてください（code,name の2列）。
