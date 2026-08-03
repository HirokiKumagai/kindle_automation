# Kindle Automation

Kindleの書籍を自動でスクリーンショット撮影し、PDF化するためのPythonプログラムです。

## 機能

### 基本機能
- **Kindleアプリの自動スクリーンショット撮影** - 指定したウィンドウ領域のみを撮影
- **ページの自動めくり** - 右矢印キーまたはクリックで自動ページ送り
- **自動終了検知** - 同じページが続いた場合に自動で終了
- **デュアルディスプレイ対応** - サブディスプレイのKindleウィンドウも対応
- **自動フォーカス** - Kindleアプリを自動で最前面に移動
- **マウスカーソル自動移動** - Kindleウィンドウに自動でフォーカス
- **タイムスタンプ付きセッション管理** - 実行日時別にフォルダを自動作成
- **安全な緊急停止機能（FAILSAFE）** - マウスを画面左上に移動で緊急停止

### 新機能（Phase 1実装済み）
- **自動PDF変換** - スクリーンショット撮影後に自動でPDF化
- **設定ファイル管理** - JSON設定ファイルによる設定の永続化
- **プログレスバー表示** - リアルタイム進捗と残り時間の表示
- **詳細ログ機能** - 実行ログの記録と分析
- **重複ファイル自動削除** - 自動終了時の重複ファイルをクリーンアップ

### 高度な機能（Phase 2実装済み）
- **画像品質向上** - コントラスト・シャープネス・ノイズ除去による画像最適化
- **OCR機能** - 画像からテキストを自動抽出（日本語・英語対応）
- **ファイル整理機能** - セッション内でファイルタイプ別に自動整理
  - `images/` - スクリーンショット
  - `texts/` - OCRテキストファイル
  - `pdfs/` - PDFファイル

## 必要な環境

- Python 3.x
- macOS（PyAutoGUIのmacOS対応）

## セットアップ手順

### 1. 仮想環境の作成とアクティベート

```bash
# 仮想環境を作成
python3 -m venv kindle-env

# 仮想環境をアクティベート
source kindle-env/bin/activate
```

### 2. 必要なライブラリのインストール

```bash
pip install pyautogui pillow numpy PyMuPDF opencv-python scikit-image pytesseract
```

**Phase 1で追加されたライブラリ:**
- `PyMuPDF`: PDF変換機能
- `json`: 設定ファイル管理（標準ライブラリ）
- `logging`: ログ機能（標準ライブラリ）

**Phase 2で追加されたライブラリ:**
- `opencv-python`: 画像処理・ノイズ除去
- `scikit-image`: 高度な画像復元
- `pytesseract`: OCR機能（テキスト抽出）

### 3. Tesseractのインストール（OCR機能を使用する場合）

```bash
# HomebrewでTesseractと日本語データをインストール
brew install tesseract tesseract-lang
```

### 4. プログラムの実行

```bash
python kindle_auto_shot.py
```

## 使用方法

### 実行前の準備

1. **Kindleアプリを起動**し、撮影したい書籍を開く
2. **撮影開始したいページ**に移動（通常は表紙や目次から）
3. **Kindleアプリを最前面**に配置（プログラムが自動でフォーカスします）

### 実行手順

1. ターミナルでプログラムを実行
   ```bash
   source kindle-env/bin/activate
   python kindle_auto_shot.py
   ```

2. プログラムが自動的に以下を実行：
   - Kindleウィンドウの検出
   - マウスカーソルをKindleウィンドウの中央に移動
   - Kindleウィンドウをクリックしてフォーカス
   - 3秒のカウントダウン

3. 自動的にスクリーンショット撮影が開始される
   - 各ページを撮影
   - 右矢印キーでページ送り
   - 1.5秒間隔で処理

4. **自動終了**：同じページが5回続いた場合に自動で終了

### 実行例

```
>>> Kindleスクリーンショット自動化スクリプト <<<

【機能状態】
  📸 画像品質向上: 無効 (レベル: medium)
  📝 OCR機能: 無効 (言語: jpn)
  📄 PDF変換: 有効 (品質: high)
  🧹 自動クリーンアップ: 有効

【安全機能】マウスを画面左上に移動すると緊急停止します。

【マウス移動・フォーカス】マウスカーソルをKindleウィンドウに移動し、フォーカスを当てます...
マウスカーソルをKindleウィンドウの中央に移動しました: (2676, 509)
Kindleウィンドウをクリックしてフォーカスを当てました

【重要】3秒後に処理を開始します。
3...
2...
1...
開始！

進捗: [████████████████████████████████████████] 1.2% (12/1000) - 残り時間: 1849.1分 - ページ 12 撮影完了
  類似度: 1.000
  重複検知: 5/5

【自動終了】同じページが5回続いたため、処理を終了します。
最終ページ: 12

自動終了 - 撮影ページ数: 12 - 総時間: 22.5秒

【クリーンアップ】重複ファイルを削除します...
  削除: page_0008.png
  削除: page_0009.png
  削除: page_0010.png
  削除: page_0011.png
  削除: page_0012.png
【クリーンアップ完了】5個の重複ファイルを削除しました。
残りファイル数: 7個

【PDF変換】7個の画像をPDFに変換します...
  変換中: page_0001.png (1/7)
  変換中: page_0002.png (2/7)
  ...
【PDF変換完了】/Users/kumagaiyuuki/Downloads/Kindle_Python_Shots/session_20250907_175927/pdfs/Kindle_Book_session_20250907_175927.pdf に保存しました。

処理を終了します。
撮影した画像は /Users/kumagaiyuuki/Downloads/Kindle_Python_Shots/session_20250907_175927 に保存されています。
```

### 緊急停止

- **マウスを画面左上に移動**すると緊急停止
- **Ctrl+C**でも停止可能

## 設定項目

### 設定ファイル管理
プログラムは`kindle_config.json`ファイルで設定を管理します。初回実行時に自動で作成され、以降はこのファイルから設定を読み込みます。

### 主要設定項目

```python
# 基本設定
AUTO_DETECT_END = True  # 自動終了検知を有効にする
MAX_PAGES = 1000  # 最大ページ数（安全装置）
INTERVAL = 1.5   # ページめくり後の待機時間（秒）
OUTPUT_DIR = "~/Downloads/Kindle_Python_Shots" # 保存先
FAILSAFE = True  # マウスを画面左上に移動すると緊急停止
DUPLICATE_THRESHOLD = 0.98  # 重複検知の閾値（98%以上同じなら終了）

# クリーンアップ設定
AUTO_CLEANUP_DUPLICATES = True  # 重複ファイルを自動削除
CLEANUP_DUPLICATE_COUNT = 5  # 削除する重複ファイル数

# PDF変換設定
AUTO_CONVERT_TO_PDF = True  # 自動でPDF変換を行う
PDF_QUALITY = "high"  # PDF品質: "low", "medium", "high"

# 画像品質向上設定（Phase 2）
AUTO_ENHANCE_IMAGES = False  # 画像品質向上を有効にする（文字の滲み防止のため初期値は無効）
ENHANCEMENT_LEVEL = "medium"  # 品質向上レベル: "low", "medium", "high"

# OCR設定（Phase 2）
AUTO_EXTRACT_TEXT = False  # OCR機能を有効にする（処理速度向上のため初期値は無効）
OCR_LANGUAGE = "jpn"  # OCR言語: "jpn"=日本語, "eng"=英語
SAVE_TEXT_FILES = True  # 抽出したテキストをファイルに保存

# ディスプレイ・ウィンドウ設定
TARGET_DISPLAY = None  # None=全画面, 0=メインディスプレイ, 1=サブディスプレイ
TARGET_WINDOW = "Kindle"   # None=全画面, "Kindle"=Kindleウィンドウのみ
WINDOW_REGION = [1920, 37, 1512, 945]   # 手動で座標指定する場合 [x, y, width, height]

# 自動化設定
AUTO_FOCUS_KINDLE = True  # Kindleアプリを自動で最前面に移動
AUTO_MOVE_MOUSE = True  # マウスカーソルをKindleウィンドウに移動
PAGE_TURN_METHOD = "click"  # "click"=クリック, "keyboard"=右矢印キー
PAGE_TURN_CLICK_X_RATIO = 0.92  # クリック方式のX座標（ウィンドウ幅に対する比率）
AUTO_DETECT_WINDOW_REGION = True  # 実行時にKindleウィンドウ位置を実測して上書き
VERIFY_FRONTMOST = True  # 撮影のたびにKindleが最前面かを検証し、外れていれば復帰
REFOCUS_WAIT = 1.5  # 再フォーカス後の待機時間（秒）
```

### ウィンドウ位置の自動実測

`AUTO_DETECT_WINDOW_REGION`（既定 `true`）が有効な場合、実行時に Kindle ウィンドウの位置とサイズを AppleScript で実測し、`WINDOW_REGION` の設定値を上書きします。**外部ディスプレイの接続・切断やウィンドウ移動があっても設定を書き換える必要がありません。**

Kindle は本文ウィンドウの他に高さ 33px 程度のオーバーレイウィンドウを持つため、`front window` ではなく**面積が最大のウィンドウ**を本文ウィンドウとして採用しています。

### フォーカス保護

撮影中に他のアプリ（ターミナル、Finder など）が前面に出ると、Kindle ではなくそのアプリを撮影してしまい、ページ送りのクリックも別アプリに吸われます。実際にこれで撮影済み画像の末尾が汚染される事故が起きました。

`VERIFY_FRONTMOST`（既定 `true`）が有効な場合、**1 ページ撮影するごとに最前面プロセスを検証**し、Kindle でなければ再フォーカスします。3 回試みても復帰できない場合は、汚れた画像を増やさないためにその時点で撮影を中断します。

### Kindle for Mac 7.x（com.amazon.Lassen）での注意

Amazon が作り直した新しい Kindle アプリ（アプリ名「Amazon Kindle」、bundle ID `com.amazon.Lassen`）では、**キーボードでのページ送りが機能しません**。クリックでフォーカスを当てた直後の 1 回だけ右矢印が通り、以降は無反応になります。そのため `PAGE_TURN_METHOD` の既定値を `"click"` にしています。

またクリック方式でも、**ウィンドウ右端から約 50px の位置は無反応の不感帯**です。旧実装はこの座標（`width - 50`）を叩いていたため 1 ページも進みませんでした。現在は `PAGE_TURN_CLICK_X_RATIO`（既定 0.92 = 幅の 92% 地点）で指定します。

### 設定のカスタマイズ例

- **実行速度を上げたい場合**: `INTERVAL = 1.0` に変更
- **より確実に終了させたい場合**: `DUPLICATE_THRESHOLD = 0.99` に変更
- **サブディスプレイを使用している場合**: `TARGET_DISPLAY = 1` に変更
- **ウィンドウ座標を手動指定する場合**: `WINDOW_REGION` を調整
- **画像品質を向上させたい場合**: `AUTO_ENHANCE_IMAGES = True` に変更
- **OCR機能を使用したい場合**: `AUTO_EXTRACT_TEXT = True` に変更
- **英語のテキストを抽出したい場合**: `OCR_LANGUAGE = "eng"` に変更

## 保存先

- **基本保存先**: `~/Downloads/Kindle_Python_Shots/`
- **セッション別フォルダ**: `session_YYYYMMDD_HHMMSS/`
  - **images/**: スクリーンショット（`page_0001.png`, `page_0002.png`, ...）
  - **texts/**: OCRテキストファイル（`page_0001.txt`, `page_0002.txt`, ...）
  - **pdfs/**: PDFファイル（`Kindle_Book_session_YYYYMMDD_HHMMSS.pdf`）
- **ログファイル**: `kindle_automation_YYYYMMDD_HHMMSS.log` (.gitignoreで除外)
- **設定ファイル**: `kindle_config.json` (.gitignoreで除外)

## 注意事項

- 実行中はマウスやキーボードを操作しないでください
- Kindleアプリが最前面にあることを確認してください
- 十分なディスク容量を確保してください
- 著作権に注意し、個人利用の範囲で使用してください

## トラブルシューティング

### よくある問題

1. **スクリーンショットが撮影されない**
   - Kindleアプリが最前面にあるか確認
   - `WINDOW_REGION`の座標が正しいか確認
   - デュアルディスプレイの場合は`TARGET_DISPLAY`を調整

2. **ページが正しくめくられない**
   - `PAGE_TURN_METHOD`を"click"に設定（Kindle 7.x ではキーボードは機能しない）
   - `PAGE_TURN_CLICK_X_RATIO`を調整（0.92 が既定。右端すぎると不感帯に当たる）
   - `WINDOW_REGION`が実際のウィンドウ位置と一致しているか確認（**最頻出の原因**）
   - `INTERVAL`の値を大きくする（例：2.0秒）

   ウィンドウの実座標は次のコマンドで確認できます:

   ```bash
   osascript -e 'tell application "System Events" to tell process "Kindle" to \
     return (get position of front window) & (get size of front window)'
   ```

3. **同じページが繰り返し撮影される**
   - `DUPLICATE_THRESHOLD`を0.95に下げる
   - `INTERVAL`を長くする（例：2.5秒）

4. **保存先が見つからない**
   - Downloadsフォルダのアクセス権限を確認
   - 手動でフォルダを作成

5. **デュアルディスプレイで正しく動作しない**
   - `TARGET_DISPLAY = 1`に設定（サブディスプレイの場合）
   - `WINDOW_REGION`の座標を手動で調整

### パフォーマンス最適化

- **高速化**: `INTERVAL = 1.0`に設定
- **安定性重視**: `INTERVAL = 2.0`に設定
- **確実な終了**: `DUPLICATE_THRESHOLD = 0.99`に設定

### 新機能の活用

- **PDF品質調整**: `PDF_QUALITY`を"low"に設定してファイルサイズを削減
- **ログ分析**: ログファイルで実行状況を詳細に確認
- **設定の永続化**: `kindle_config.json`で設定を保存・共有
- **プログレス監視**: リアルタイムで進捗と残り時間を確認

### Phase 2機能の活用

- **画像品質向上**: 文字が滲みにくい場合に`AUTO_ENHANCE_IMAGES = True`で有効化
- **OCR機能**: テキスト抽出が必要な場合に`AUTO_EXTRACT_TEXT = True`で有効化
- **ファイル整理**: セッション内でファイルタイプ別に自動整理
- **多言語対応**: 英語書籍の場合は`OCR_LANGUAGE = "eng"`に設定

## ライセンス

このプロジェクトは個人利用目的で作成されています。商用利用や著作権侵害には注意してください。
