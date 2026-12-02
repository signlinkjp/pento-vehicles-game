# PENTO VEHICLES

世界の乗り物を組み立てる、ペントミノパズル＋乗り物図鑑（Capacitor 8 / iOS）。
T-MAKS（Sign Link）の PENTO シリーズ第4弾。`PENTO ATLAS` / `PENTO DOGS` / `PENTO CATS` と同じ系統の、
1台の乗り物のシルエットを5段階の難易度で組み上げるパズルです。

- 収録：乗り物 **21種**（陸9・鉄道3・空3・海3・宇宙2）／盤面 **105**（21種 × EASY / NORMAL / HARD / EXPERT / MASTER）
- 言語：日本語・英語（12言語展開は今後）
- 課金：なし（PRO 構想は今後。Bundle ID の In-App Purchase だけ有効化済み）
- 通信：なし。進行状況は端末内（localStorage）に保存
- 公開Web：https://signlinkjp.github.io/pento-vehicles-game/ （`main` 直下をそのまま配信）
- プライバシーポリシー：https://signlinkjp.github.io/pento-vehicles-game/privacy.html

## 中身

| ファイル | 役割 |
|---|---|
| `index.html` | 画面の骨格（ヘッダー・`<main>`・下部ナビ） |
| `style.css` | 配色・レイアウト・セーフエリア・タウン演出 |
| `data.js` | 21種の乗り物（日本語/英語名・解説・ドット絵シルエット） |
| `engine.js` | 盤面生成（シルエットの拡大・ピース分割）・回転・反転・判定 |
| `app.js` | 画面遷移・ドラッグ＆タップ配置・保存・クイズ・図鑑 |
| `assets/photos/*.webp` | 乗り物ごとのオリジナル生成画像（21枚） |
| `assets/icon/` | アプリアイコン原画（1024）とスプラッシュ |
| `sw.js` / `manifest.webmanifest` | Web 版のオフラインキャッシュと PWA 設定 |
| `tools/make-www.mjs` | リポジトリ直下 → `www/`（iOS が読む場所）を作る。アイコン原画・スプラッシュは同梱しない |
| `tools/make-icons.py` | アイコン原画 → 1024 / 512 / 192 / 180 とスプラッシュを書き出す |
| `tools/test_web.py` | iPhone サイズのスモークテスト（Chromium） |
| `build.py` | 画像を埋め込んだ単体HTML `PENTO-VEHICLES-v0.2.1.html` を作る |
| `ios/` | Capacitor iOS プロジェクト（`jp.signlink.PentoVehicles`） |

## ローカルでの動かし方

```sh
npm ci
npm run www            # www/ を作る
npm run serve          # http://localhost:8080/ でブラウザ確認
npm test               # 105盤面の生成・分割・判定を全数チェック
python3 build.py       # 単体HTML（画像埋め込み）を書き出す
npx cap sync ios       # www/ を ios/App/App/public へ
```

`npx` が `uv_os_get_passwd` で落ちる環境（/etc/passwd に uid が無いコンテナ）では
`node -r ./tools/cap-shim.cjs node_modules/@capacitor/cli/bin/capacitor sync ios` を使う。

## アイコン

**正式アイコン（2026-12-02 決定・②のりもの大集合）** は `assets/icon/source-icon-1254.png`（1254×1254）。
差し替えるときは原画を渡して

```sh
python3 tools/make-icons.py <原画.png>
```

を実行すると `icon-1024 / 512 / 192 / 180`、`assets/icon/`、iOS の `AppIcon-512@2x.png` と
スプラッシュ3枚（`Splash.imageset`）がまとめて更新されます（iOS 用は透過なし・角丸なし）。

## iOS（TestFlight）

`.github/workflows/ios-testflight.yml`（`docs/ios-testflight.yml` と同一）を GitHub から手動実行するだけです。

- **手動実行のみ**（`workflow_dispatch`）。`main` への push では走らないので、fail メールは飛びません。
- `runs-on: macos-26` / 署名は既定 `manual`（既存の Apple Distribution 証明書）/
  `upload=no` で IPA 検証、`upload=yes` で TestFlight へ。
- ビルド番号は `run_number + 100`（`1.0.0` 固定、更新はタグで）。
- 必要な Secrets（7件）と App Store Connect 側の準備は `docs/ios-setup.md` を参照。

## 現在地（v0.2.1）

`STATUS.md`（元ソースの開発メモ）どおり、乗り物100種・盤面515・12言語・PRO・図鑑の拡充はこれから。
のりものタウンは汎用モーション＋単音のみで、空港の離陸・港の出港・ロケット発射などの固有演出は未実装。
