# 検証記録 — PENTO VEHICLES

検証環境: Linux コンテナ（node 22.14 / Capacitor 8.6.2）＋ GitHub Actions `macos-26`
**iPhone 実機の TestFlight での動作確認は未実施**（`upload=yes` でビルドを上げ、実機で確認する）。

## 2026-12-12 — 5段階15ピース化とパーク解放条件の変更（未ビルド）

本人の「1番難易度高いのを15ピースとかにして、4段階か5段階に分けて。パーク用コレクションは上から2段階のどちらかをクリアでゲット」を受けた変更。`main` push と TestFlight 発火はまだ。

| 項目 | 変更前 | 変更後 |
|---|---|---|
| ピース数（EASY / NORMAL / HARD / EXPERT / MASTER） | 5〜8 / 5〜18 / 8〜27 / 12〜38 / 15〜41（5セル固定＋段階で盤面拡大） | **4 / 7 / 10 / 12 / 15**（固定。シルエット＝盤面マスクは不変） |
| 盤面の最大ピース | 41 | **15** |
| 最小ピース | 1セル | **3セル**（1ピースは盤面平均の2倍以内） |
| 写真コレクション | HARDクリア（またはPRO） | **EXPERT か MASTER クリア**（またはPRO） |
| パークの乗り物 | どれか1面クリア | **EXPERT か MASTER クリア**（PRO購入では出ない） |

### 自動テスト（2026-12-12）

| 種別 | コマンド | 結果 |
|---|---|---|
| 盤面生成・分割・判定・15ピース上限・解放ルール | `node test.cjs` | **UNIT TESTS PASS**（`piecesPerBoard 4〜15`、`perLevel [[4,4],[7,7],[10,10],[12,12],[15,15]]`、`minPiece 3`、`maxRatio 2.00`、515盤面エラー0、12言語の全キー） |
| Playwright E2E（390×844） | `node tools/e2e-serve.mjs 8093` | **E2E PASS — 56 checks**（全5段階のクリア、EASY〜HARDではパーク0台、EXPERTで1台、MASTERで2台、PRO購入でもパークは増えない、純ペントミノ12ピース、再読み込み後の永続化、日英の文言） |

スクリーンショット: `downloads/pento-vehicles-15p-01-home.png` 〜 `14-park-en.png`


## v0.3.1（2026-12-03）— 100種・515盤面

元ソース: `attachments/2026-12-03/PENTO-VEHICLES-v0.3.1-source-f136e5688437418f9ae3384c2d10fb29.zip`（`dist/` をリポジトリ直下へ反映）

| 項目 | 内容 |
|---|---|
| 乗り物 | **100種**（陸45・鉄道15・空15・海15・宇宙10） |
| 盤面 | **515**（100種×5難易度＝500 ＋ 純ペントミノ15面）。純ペントミノは12種を各1個・60マスで、10×6が7面／12×5が4面／15×4が4面 |
| 互換性 | 既存21種の `shape`・ステージID（`<id>-<0..4>`）・`localStorage` キー `pento-vehicles-prototype-v1` は v0.2.1 と同一（保存済みクリア状況を引き継ぐ） |
| 新規 | 乗り物79種（コンタクトシート20＋空海宇宙9＋残り50）/ `pure.js` / オープニングのカットアウト演出 / タウンBGM `assets/audio/town-theme.wav`（378,044 bytes）/ 純ペントミノモード |
| 画像 | `assets/photos` は 30ファイル（個別21＋シート9）。シートは 4×5・3×3・5×10 の領域で切り出して表示 |
| Web バンドル | `npm run www` → **42ファイル / 2,582 KB**（`assets/icon` は同梱しない） |
| 版表示 | 設定画面 `v0.3.1` |

### 自動テスト

| 種別 | コマンド | 結果 |
|---|---|---|
| 盤面生成・分割・判定 | `node test.cjs` | **515盤面 PASS**（`vehicles=100 / vehicleBoards=500 / pureBoards=15 / errors=0`）。マスク連結・ピース連結・正解配置で完成・初期状態は未完成・1ピース欠けは不正、をすべての盤面で確認。盤面セル 18〜196、ピース 5〜41 |
| iPhone サイズの Web スモーク | `LD_LIBRARY_PATH=/workspace/.runtime/libs python3 tools/test_web.py` | **ALL CHECKS PASSED（24項目）** |

Web スモークの主な確認（390×844・タッチ・ja-JP・DPR3）:

- ホーム／オープニング／写真の読み込み・下部ナビ4ボタン
- 遊ぶ画面 **100タイル**、鉄道フィルタ **15件**、盤面描画（バス EASY 45セル/6ピース）、タップ配置→Undo、横スクロールなし
- 図鑑 **100件／シート画像79枚**、ロケット詳細、クイズ4択
- 純ペントミノ **15面**、盤面 **60セル/12ピース**、横スクロールなし
- のりものタウン5ゾーン、設定の `v0.3.1`、英語切替、文字サイズ特大、localStorage 永続化
- JS エラー・コンソールエラー **0**（ヘッドレス環境で必ず出る WebAudio の警告だけ除外）

スクリーンショット: `downloads/pento-vehicles-shots/01-home.png` 〜 `08-xlarge.png`（新規 `03b-pure-board.png`）

`npx cap sync ios`（`node -r ./tools/cap-shim.cjs …`）で `ios/App/App/public` へ **44ファイル**（www 42＋`cordova.js` / `cordova_plugins.js`）を同期済み。

## v0.2.1 の記録（iOS 化・TestFlight 準備）

### 元ソースの確認（`PENTO-VEHICLES-v0.2.1-source` ZIP）

| 項目 | 内容 |
|---|---|
| 乗り物 | **21種**（陸: car, bus, truck, fire, ambulance, police, excavator, bulldozer, tractor, bike / 鉄道: steam, train, fasttrain / 空: plane, heli, balloon / 海: ship, sail, sub / 宇宙: rocket, rover） |
| 盤面 | **105**（21種 × EASY / NORMAL / HARD / EXPERT / MASTER） |
| ピース | 5〜37個／盤面（EASY は 4〜5セル、難易度が上がると 5セル固定＋回転・反転が加わる） |
| 画像 | 21枚の WebP（AI 生成のオリジナル参考画像・特定機種ではない旨を図鑑に明記） |
| 言語 | 日本語・英語（`save.lang`）。12言語は未対応 |
| 課金 | **なし**（StoreKit / PRO エンタイトルメントは未実装。Bundle ID の In-App Purchase だけ有効化） |
| 通信 | なし。進行状況は localStorage（キー `pento-vehicles-prototype-v1`） |
| 画面 | ホーム / 遊ぶ / 図鑑 / コレクション / のりものタウン / クイズ / 日替わり / 設定 |
| アイコン | 原画は 512 の仮アイコン → **正式アイコン②（のりもの大集合）に差し替え済み** |

### 自動テスト（v0.2.1）

| 種別 | コマンド | 結果 |
|---|---|---|
| 盤面生成・分割・判定 | `node test.cjs` | **105盤面 PASS**（シルエット連結・ピース連結・完成判定・初期状態は未完成・部分配置の妥当性）。盤面セル数 22〜168、ピース 5〜37 |
| iPhone サイズの Web スモーク | `LD_LIBRARY_PATH=/workspace/.runtime/libs python3 tools/test_web.py` | **ALL CHECKS PASSED（20項目）** |

`tools/test_web.py` の確認内容（390×844・タッチ・ja-JP・DPR3）:

- タイトル・ヒーロー・写真の読み込み（21枚すべて `naturalWidth>0`）・下部ナビ4ボタン
- 遊ぶ画面 21タイル、「鉄道」フィルタで3件、難易度選択→盤面（45セル/6ピース）描画、横スクロールなし
- ピースを1つタップ配置 → Undo、図鑑21件→ロケット詳細、クイズ4択、タウン5ゾーン
- 設定に `v0.2.1`、英語切替（Settings / Language）、文字サイズ特大でも横スクロールなし、localStorage の永続化
- JS エラー・コンソールエラー 0

スクリーンショット: `downloads/pento-vehicles-shots/01-home.png` 〜 `08-xlarge.png`

### iOS ビルド（GitHub Actions・v0.2.1）

| 項目 | 結果 |
|---|---|
| ワークフロー | `.github/workflows/ios-testflight.yml`（`docs/ios-testflight.yml` と同一）`runs-on: macos-26`・`workflow_dispatch` のみ |
| Run | `46910790008`（`signing=manual` / `upload=no`）**全ステップ success**（初回成功は `46909865323`、最終版は www を絞った再ビルド） |
| IPA | artifact `pento-vehicles-ipa`（**6,902,917 bytes**。アイコン原画・スプラッシュを www から外して 10.1MB → 6.9MB） |
| IPA 実測 | `CFBundleIdentifier=jp.signlink.PentoVehicles` / `CFBundleDisplayName=PENTO VEHICLES` / `1.0.0` / build **103**（run_number 3 + 100）/ `CFBundleDevelopmentRegion=ja` / `UIRequiresFullScreen=true` / iPhone は縦のみ / `MinimumOSVersion=15.0` / `ITSAppUsesNonExemptEncryption=false` |
| プロファイル | `PentoVehicles App Store CI`（UUID `703b5bcd-4be3-4201-8715-0ccb68492d66`） |
| アイコン | `AppIcon60x60@2x.png` を CgBI 展開して目視 → 正式アイコン②であることを確認 |
| スプラッシュ | `Assets.car` に `Splash` を含む（LaunchScreen は Splash を scaleAspectFill で表示） |
| Web 同梱 | `Payload/App.app/public/` に 36ファイル（`assets/icon` は同梱せず）。`app.js` の SHA-256 がリポジトリと一致 |
| 公開URL | `https://signlinkjp.github.io/pento-vehicles-game/` **200** / `privacy.html` **200** |

### 1回目（Run 46908740380）の失敗と原因

`Archive` ステップで `SIGNING_KEYCHAIN: unbound variable`。
`IOS_DIST_CERT_P12_BASE64` が未登録だったため証明書インストールのステップが早期 `exit 0` し、
`SIGNING_KEYCHAIN` が `GITHUB_ENV` に書かれないまま `set -u` で参照されたのが原因。
→ 証明書 Secret を登録し、さらに「証明書が無いときは `SIGNING_KEYCHAIN=` を空で書き出す」
「`OTHER_CODE_SIGN_FLAGS` は `${SIGNING_KEYCHAIN:+--keychain …}` で展開する」の2点を入れて解消。

### まだやっていないこと（v0.2.1 時点）

1. App Store Connect の App レコード作成（API では作れない。`docs/ios-setup.md` の6項目）
2. 作成後の `upload=yes` 実行と TestFlight での実機確認
3. iPhone 実機でのセーフエリア（ステータスバー下のヘッダー）・文字サイズ特大・ドラッグ配置の感触
4. ~~12言語・PRO・乗り物100種・盤面515~~ → v0.3.1 で100種・515盤面は実装済み。残りは12言語・PRO

### 1.0.1（Build 111・2026-12-10）

| 項目 | 結果 |
|---|---|
| 軽量化 | 3D化で未使用になった `assets/photos/connected-city.webp`（389 KB）と BGM の PCM WAV（378 KB → AAC 96 kbps `.m4a` 71 KB、無劣化マスターは `assets/audio-src/`）を整理。`www/` は **6,020 KB / 151ファイル → 5,328 KB / 150ファイル（−692 KB・−11.5%）** |
| 版 | `MARKETING_VERSION 1.0.1` / `CURRENT_PROJECT_VERSION 111`（`project.pbxproj`）。ワークフローの `agvtool new-marketing-version` 行も `1.0.1`（`workflows` 権限が無いため GitHub 画面で変更） |
| テスト | `node test.cjs` → **UNIT TESTS PASS**（版の一致・プレビューHTML非同梱・BGMの m4a 同梱も検査に追加）／`python3 tools/test_web.py`（390×844・実タッチ）→ **ALL PASS**（BGM m4a のデコード確認を含む） |

### 1.0.2（Build 112・2026-12-12）

| 項目 | 結果 |
|---|---|
| 難易度 | 1台の5盤面を **EASY 4 / NORMAL 7 / HARD 10 / EXPERT 12 / MASTER 15** ピースの5段階に再構成（PENTO DOGS / CATS と同一ラダー）。`node test.cjs` の実測 `{"counts":[4,7,10,12,15],"perLevel":[[4,4],[7,7],[10,10],[12,12],[15,15]],"hardest":15}`・全500盤面で破綻ゼロ |
| パーク／図鑑 | 解放条件を **EXPERT(3) か MASTER(4)** のクリアに変更（`progression.js` の `PARK_LEVELS=[3,4]`）。PRO購入では図鑑カードは全部開くが、街には1台も並ばない |
| 版 | `MARKETING_VERSION 1.0.2` / `CURRENT_PROJECT_VERSION 112`（`project.pbxproj`）。`package.json`・設定画面の「バージョン 1.0.2」・`locales.js`（12言語）も一致。ワークフローの `agvtool new-marketing-version` 行だけは `workflows` 権限が無いため GitHub 画面で `1.0.2` に変更する |
| SW | キャッシュ名 `pento-vehicles-v102-park3d`（旧 v101 のキャッシュは activate で削除） |
| テスト | `node test.cjs` → **UNIT TESTS PASS** ／ `node tools/e2e-serve.mjs 8093`（`tests/e2e.cjs`・Playwright）→ **E2E PASS — 56 checks**（5段階のピース数・解放順・全難易度のクリア・EXPERT/MASTER だけがパークと図鑑に入る日英コピー）／ `LD_LIBRARY_PATH=/workspace/.runtime/libs python3 tools/test_web.py`（390×844・実タッチ）→ **ALL PASS**（PRO単独でパークが空・EXPERTクリアで7地区に1台ずつ・タップでカード・12言語・PRO復元・再読込後もPRO・JSエラー0・パークmount 2,387ms） |
| www | `node tools/make-www.mjs` → **150ファイル・5,011 KB** |
| CI | Run `48870584743`（#12・`signing=manual` / `upload=yes` / `build_number=112`）**success**（3分）。ログ：「xcrun agvtool new-marketing-version 1.0.2」→「building App build 112」→「No errors, 1 warnings」（警告は iOS 26.5 SDK・2027年4月以降 iOS 27 SDK 必須の 90725 のみ） |
| TestFlight | ASC Build `112`（id `b63ffc0c-b9f1-4c4b-856c-46b4694d1386`・`uploadedDate` 2026-12-11 12:39 PT）＝ `VALID` / `preReleaseVersion 1.0.2` / `usesNonExemptEncryption=false` / `internalBuildState IN_BETA_TESTING`（内部グループ「PENTO VEHICLES 内部」・`autoNotifyEnabled=true`）/ `externalBuildState READY_FOR_BETA_SUBMISSION` |
| 版の1行 | `.github/workflows/ios-testflight.yml` 109行目は GitHub 画面で `1.0.2` に変更（commit `9ad6d0f`）。控え `docs/ios-testflight.yml` と md5 一致（`c557385f…`） |
