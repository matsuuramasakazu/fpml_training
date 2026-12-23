# Windows PowerShell 5.1 コマンド実行ルール

本リポジトリのターミナル環境は Windows PowerShell 5.1 のため、コマンド実行時の構文エラーや不要な再実行を防ぐため以下を遵守すること。

1. **`rg` の正規表現はシングルクォートで囲む**
   - パターンに `|` や `"` を含む場合、`rg -n "name=\"(A|B)\""` のようにダブルクォート＋`\"` を使うと PowerShell が `|` をコマンドパイプと誤解釈する。
   - 代わりに `rg -n 'name="(A|B)"' path/` のようにシングルクォートを使用する。
2. **インライン Python はシングルクォートのヒアストリングで渡す**
   - 引用符・正規表現・複数行を含む処理は `.venv/Scripts/python.exe -c "..."` を避け、以下の形式で標準入力から渡す。
     ```powershell
     @'
     # Python code
     '@ | .venv/Scripts/python.exe -
     ```
3. **`rg` の出力件数制限に `Select-Object -First` へ直接パイプしない**
   - `rg ... | Select-Object -First N` はパイプの早期クローズにより `rg` が終了コード 1 を返す。件数を絞る場合は `rg -m N` を使うか、必要に応じて変数・配列スライスで扱う。
4. **HTML 教材・リファレンスの一括検証には共通スクリプトを使う**
   - レッスンやリファレンスを作成・更新した際は、都度ワンオフの検証スクリプトを書く代わりに `.venv/Scripts/python.exe scripts/verify_lessons.py` を実行し、XSD 検証・リンク／アンカー・免責事項・数式／誇張表現・クイズ構造を一括確認する。
