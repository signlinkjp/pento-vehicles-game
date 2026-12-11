# PENTO VEHICLES — iOS / TestFlight 準備メモ（2026-12-10 更新）

Capacitor 8.6.2（SPM）で iOS 化。Bundle ID は `jp.signlink.PentoVehicles`。

## 構成の実測値

| 項目 | 値 |
|---|---|
| Capacitor | 8.6.2（`@capacitor/core` / `@capacitor/ios` / `@capacitor/cli` 同一） |
| `appId` / `appName` | `jp.signlink.PentoVehicles` / `PENTO VEHICLES` |
| `webDir` | `www`（`tools/make-www.mjs` がリポジトリ直下から生成） |
| 表示名 | `CFBundleDisplayName = PENTO VEHICLES` |
| 版 | MARKETING_VERSION 1.0.2（`project.pbxproj`）。ワークフロー内の `xcrun agvtool new-marketing-version` も 1.0.2 に揃える（GitHub App に `workflows` 権限がないため、この行だけは GitHub 画面で変更する）/ ビルド番号は run_number + 100（1.0.2 は明示 `112`） |
| 画面 | iPhone = 縦のみ、iPad = 縦＋上下逆、`UIRequiresFullScreen`、ステータスバーは明るい文字 |
| アイコン | `assets/icon/icon-1024.png`（正式アイコン②のりもの大集合・透過なし）→ `AppIcon-512@2x.png` |
| スプラッシュ | アイコンの四隅色をそのまま引き伸ばした背景＋中央に角丸アイコン（1366×1366 を3枚） |
| 暗号化 | `ITSAppUsesNonExemptEncryption = false` |

## App Store Connect

- Bundle ID `jp.signlink.PentoVehicles`（ASC id `5GZ97WSTWH`、name `PentoVehicles`、seed `TGBNH8WJV6`、platform は UNIVERSAL で返る、`IN_APP_PURCHASE` 有効）
- App Store 用プロビジョニングプロファイル `PentoVehicles App Store CI`（id `24ZT45PG8G` / UUID `703b5bcd-4be3-4201-8715-0ccb68492d66`）
- 既存の Apple Distribution 証明書 `9NQH4S4YRU`（Team `TGBNH8WJV6`、2027-12-02 まで）を利用
- IPA 検証ビルド：Run `46910790008`（`signing=manual` / `upload=no`）全ステップ success、IPA 6,902,917 bytes
- **App レコード作成済み**：App ID `6842032269`（`PENTO VEHICLES`）
- 内部グループ `PENTO VEHICLES 内部`（`3c7364a1-2c17-4c41-aafc-c6db7144c8f7`、`hasAccessToAllBuilds=true`）
- 配信済みビルド：Build `111`（`1.0.1`、`VALID`、App Store 公開済み）→ 次が Build `112`（`1.0.2`）
- 旧記録：Build `104`（`1.0.0`、Run `46912138710`、`VALID`）

## GitHub Secrets（7件）

- `APP_STORE_CONNECT_KEY_ID` = `A3HP7J8LCK`
- `APP_STORE_CONNECT_ISSUER_ID` = `a88c4a38-fcf8-44b6-afe8-0719ff0a8b2b`
- `APP_STORE_CONNECT_PRIVATE_KEY` = `notes/apple-asc-secrets.md` の PEM
- `IOS_TEAM_ID` = `TGBNH8WJV6`
- `IOS_DIST_CERT_P12_BASE64` = `work/asc/signing/distribution-legacy.p12`
- `IOS_DIST_CERT_PASSWORD` = `work/asc/signing/PASSWORD.txt`
- `IOS_PROVISIONING_PROFILE_NAME` = `PentoVehicles App Store CI`

`IOS_PROVISIONING_PROFILE_BASE64` は任意（未登録でも Xcode が ASC キーで同名プロファイルを取得する）。

## 参考：App レコード作成の記録（2026-12-02 完了）

マイApp →「＋」→ 新規App

| 項目 | 値 |
|---|---|
| プラットフォーム | iOS |
| 名前 | `PENTO VEHICLES` |
| プライマリ言語 | 日本語 |
| バンドルID | `jp.signlink.PentoVehicles` |
| SKU | `PENTOVEHICLES-001` |
| ユーザアクセス | フルアクセス |

そのあと GitHub → Actions →「PENTO VEHICLES iOS TestFlight」→ Run workflow（`signing=manual` / `upload=yes`）。
15分ほどで TestFlight にビルドが並ぶ（版は `project.pbxproj` の MARKETING_VERSION、ビルド番号は run_number + 100）。

App レコードが無い状態では `upload=yes` の altool が弾かれるので、必ず先に上の新規Appを作る。
検証用の `upload=no` は App レコード無しでも通る（実測 Run `46910790008`）。
