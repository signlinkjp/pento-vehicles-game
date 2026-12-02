# 検証記録 — PENTO VEHICLES v0.2.1（iOS 化・TestFlight 準備）

検証環境: Linux コンテナ（node 22.20 / Capacitor 8.6.2）＋ GitHub Actions `macos-26`
**iPhone 実機の TestFlight での動作確認は未実施**（App レコード作成後に `upload=yes` で確認する）。

## 元ソースの確認（`PENTO-VEHICLES-v0.2.1-source` ZIP）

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

## 自動テスト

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

## iOS ビルド（GitHub Actions）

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

## まだやっていないこと

1. App Store Connect の App レコード作成（API では作れない。`docs/ios-setup.md` の6項目）
2. 作成後の `upload=yes` 実行と TestFlight での実機確認
3. iPhone 実機でのセーフエリア（ステータスバー下のヘッダー）・文字サイズ特大・ドラッグ配置の感触
4. 12言語・PRO・乗り物100種・盤面515（`STATUS.md` の将来分）
