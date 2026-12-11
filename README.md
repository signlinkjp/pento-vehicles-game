# PENTO VEHICLES

世界の乗り物を組み立てる、ペントミノパズル＋乗り物図鑑（Capacitor 8 / iOS）。
T-MAKS（Sign Link）の PENTO シリーズ第4弾。`PENTO ATLAS` / `PENTO DOGS` / `PENTO CATS` と同じ系統の、
1台の乗り物のシルエットを5段階の難易度で組み上げるパズルです。

- のりものパーク：集めた乗り物が一つの3Dの町で働く（回転・ピンチ・地区ジャンプ、切り抜き表示、仕事の演出）
- 収録：乗り物 **100種**（陸45・鉄道15・空15・海15・宇宙10）／盤面 **515**
  （100種 × EASY / NORMAL / HARD / EXPERT / MASTER = 500 ＋ 純ペントミノ15面）
- 言語：**12言語**（日本語・英語・簡体中文・繁體中文・한국어・Español・Português・Français・Deutsch・Italiano・ไทย・Bahasa Indonesia）
- 課金：買い切りの **PENTO VEHICLES PRO（¥200・非消耗型 / `jp.signlink.PentoVehicles.pro`）**。初級は無料、初級クリアで中級も無料、上級100面が PRO。図鑑は無料で閲覧でき、EXPERT／MASTERクリアでコレクションとパークが充実。購入・復元は StoreKit 2
- 難易度：1台のシルエットを **EASY 4 / NORMAL 7 / HARD 10 / EXPERT 12 / MASTER 15** ピースに切り分ける5段階（シリーズ共通の最大15ピース基準）。**EXPERT か MASTER のどちらかをクリア**すると、その乗り物の写真がコレクションに入り、3Dパークの町に登場する
- 通信：なし。進行状況は端末内（localStorage キー `pento-vehicles-prototype-v1`）に保存
- 公開Web：https://signlinkjp.github.io/pento-vehicles-game/ （`main` 直下をそのまま配信）
- プライバシーポリシー：https://signlinkjp.github.io/pento-vehicles-game/privacy.html

## 中身

| ファイル | 役割 |
|---|---|
| `index.html` | 画面の骨格（ヘッダー・`<main>`・下部ナビ） |
| `style.css` | 配色・レイアウト・セーフエリア・タウン演出・オープニング |
| `data.js` | 100種の乗り物（日本語/英語名・解説・ドット絵シルエット） |
| `engine.js` | 盤面生成（シルエットの拡大・ピース分割）・回転・反転・判定 |
| `pure.js` | 純ペントミノ15面（12種を各1個・60マス）の正解配置 |
| `locales.js` | 12言語のUI文言カタログ（英語キー → 10言語） |
| `progression.js` | 無料/PROの境界ルール（初級・中級・上級、写真、価格フォールバック） |
| `pro.js` | StoreKit 2 ブリッジ（getProducts / entitlement / purchase / restore、Webはプレビュー） |
| `app.js` | 画面遷移・ドラッグ＆タップ配置・保存・クイズ・図鑑・タウン・オープニング・PRO画面 |
| `assets/photos/*.webp` | 乗り物ごとの生成画像21枚＋コンタクトシート9枚（100種を領域で表示）。旧2Dパーク背景は3D化で不要になり削除（軽量化） |
| `assets/cutouts/*.webp` | パーク用の透過切り抜き100枚（`tools/make-cutouts.py` で生成） |
| `assets/fonts/mplus-rounded-*.woff2` | 丸ゴシック M PLUS Rounded 1c のサブセット（UI＋車種解説＋Latin） |
| `assets/audio/town-theme.m4a` | タウンのBGM（AAC 96k・8.6秒ループ・音量16%）。無劣化マスターは `assets/audio-src/`（同梱しない） |
| `assets/icon/` | アプリアイコン原画（1024）とスプラッシュ |
| `sw.js` / `manifest.webmanifest` | Web 版のオフラインキャッシュと PWA 設定 |
| `tools/make-www.mjs` | リポジトリ直下 → `www/`（iOS が読む場所）を作る。アイコン原画・スプラッシュは同梱しない |
| `tools/make-icons.py` | アイコン原画 → 1024 / 512 / 192 / 180 とスプラッシュを書き出す |
| `tools/make-cutouts.py` | 乗り物写真 → パーク用の透過WebP（`--check` で透過率の点検） |
| `tools/test_web.py` | iPhone サイズのスモークテスト（Chromium）。BGM（m4a）のデコード確認を含む |
| `build.py` | 画像を埋め込んだ単体HTML `PENTO-VEHICLES-v0.3.1.html` を作る |
| `ios/` | Capacitor iOS プロジェクト（`jp.signlink.PentoVehicles`） |
| `EXPANSION_PLAN.md` / `IMAGE_LEDGER.md` | 収録・盤面計画と画像の出典台帳（v0.3.1 の元ソース由来） |

## ローカルでの動かし方

```sh
npm ci
npm run www            # www/ を作る
npm run serve          # http://localhost:8080/ でブラウザ確認
npm test               # 515盤面の生成・分割・判定＋無料/PRO境界＋12言語＋商標チェック
python3 build.py       # 単体HTML（画像埋め込み）を書き出す
LD_LIBRARY_PATH=/workspace/.runtime/libs python3 tools/test_web.py   # Playwright E2E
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
- `runs-on: macos-26` / 署名は既定 `manual`（既存の Apple Distribution 証明書 `9NQH4S4YRU`）/
  `upload=no` で IPA 検証、`upload=yes` で TestFlight へ。
- ビルド番号は `run_number + 100`（またはその回の入力）。版は `ios/App/App.xcodeproj` の `MARKETING_VERSION`（現在 `1.0.2`）と、ワークフロー内の `xcrun agvtool new-marketing-version` の値（同じ `1.0.2`）で決まる。**ワークフローファイルは Pickle の GitHub 権限（`workflows` なし）では push できないため、この1行は GitHub 画面で変更する。**
- 必要な Secrets（7件）と App Store Connect 側の準備は `docs/ios-setup.md` を参照。

## のりものパーク 3D（v0.4.0）

下部ナビの「パーク」で開く、Three.js の立体の町。ヘッダーとナビは隠れ、海辺の町ひとつが画面いっぱいに広がる。

- 1本指で回転、2本指で移動とピンチズーム、＋−と⤢ボタン。地区チップ／地区ピンでその地区へカメラが飛ぶ
- 7地区（まちなか・くらしの街・建設現場・駅と鉄道・港・空港・宇宙基地）を、道路・線路・滑走路・岸壁・発射台でつなぐ
- 乗り物は `assets/cutouts/` の透過画像をビルボードとして町に配置（写真枠なし）。タップで仕事の吹き出し・カード・種別ごとの仕事（走行・停車・緊急出動・建設・発車・出港・離陸・発射）
- 1面でもクリアした車種が登場。地区の定位置より多いときは「↻ 入替」で表示を入れ替える
- 建物・木・街灯はインスタンス描画、影は1回だけ、`pixelRatio` は最大1.5。WebGL が無い端末は案内文にフォールバック
- 文字は M PLUS Rounded 1c（SIL OFL）を同梱。`python3 tools/make-cutouts.py` で切り抜きを再生成。詳細は `PARK_DESIGN.md`

## 現在地（v0.4.0）

`STATUS.md` と `EXPANSION_PLAN.md` のとおり、**100種・515盤面は実装済み**（自動検証済み）。
v0.4.0 でパークを Three.js の立体の町に刷新（7地区・乗り物の仕事・地区ジャンプ・カード）。
残りは図鑑の詳細データ（大きさ・速度・動力・歴史）と、生成画像の人手監査です。
公開中は `1.0.1`（Build 111）。その次の版 `1.0.2`（Build 112・5段階ピース／上位2段階でパーク解放）を TestFlight へ内部配信します。
