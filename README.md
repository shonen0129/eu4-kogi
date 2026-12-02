# 公儀と天下惣無事令

Europa Universalis IV **1.37.5.0** 用の日本幕府Modです。将軍は諸大名から起請文を集め、天下惣無事令を発布できます。発布後は地図右下、ミニマップ左の金の軍配から専用画面を開き、権威や改革への支持を確認して評定を招集できます。大名間の私戦を禁じ、評定での事業、領土の裁定、対外戦争の結果を通じて公儀の権威を築きます。

発布前は標準の制度アイコンが右詰めで並びます。発布すると、将軍と直属大名の画面ではその左隣に軍配が加わります。ほかの制度が表示されていないときは、軍配が右端に入ります。

![天下惣無事令の発布前後における制度アイコンの並び。軍配の下の数字は公儀の権威。](screenshots/kogi-institutions.png)

軍配を押すと国家画面の右隣に公儀評定が開き、もう一度押すと閉じます。[公儀評定の画面](screenshots/kogi-court.jpg)

## 導入

`kogi_shogunate` フォルダと `kogi_shogunate.mod` をEU4のユーザーデータ内の `mod` フォルダに並べ、ランチャーのプレイセットで **Kogi - Shogunate of Japan** を有効にしてください。発布条件、評定の開き方、戦後の権威判定は同梱のガイドにまとめています。[導入と遊び方](kogi_shogunate/導入と遊び方.txt)

**JPMOD Mac: Translation Supplement** を使う場合は、ファイル名の末尾が `-JPMOD-Mac.zip` の配布物を選んでください。日本語化補助の後に公儀のトップバーを読み込みます。ほかの環境用には通常版のZIPを用意しています。

0.2.1から手動で上書き更新する場合は、旧版の `kogi_shogunate/interface/menubar.gui` を削除してください。

## 開発と配布

専用画面・イベント・決断・外交行動の生成元は `tools/` にあり、ゲームが読み込むファイルは `kogi_shogunate/` にあります。仕様を変えるときは生成元を編集し、再生成したファイルも一緒にコミットしてください。ランチャーの対応バージョンは `tools/build.py` で管理します。

リポジトリ直下で以下を実行すると、定義と日本語テキストを生成・検証し、配布用ZIPを作成できます。

```sh
python3 tools/build.py
python3 tools/check_package.py
```

再生成にはEU4 1.37.5.0のゲームファイルを使います。macOSの標準Steamライブラリ以外にインストールした場合は、環境変数 `EU4_GAME_DIR` に `common/` と `decisions/` のあるゲームディレクトリを指定してください。収録済みのファイルからZIPを作成する場合は2番目のコマンドだけで実行できます。

軍配の原画は `tools/art/kgi_council.svg` です。原画を編集したときは `uv run --with resvg-py --with pillow python tools/art/build_council_icon.py` で、ゲームの制度アイコンと同じ金枠を付けたDDSを再生成できます。
