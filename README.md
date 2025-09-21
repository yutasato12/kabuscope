# KabuScope

Tkinter版で蓄積した分析ロジックを基盤に、案件提案向けのUI/UXへ磨き上げたファンダメンタル分析ツールです。Streamlit Community Cloudなどの無料ホスティングで運用できる構成を想定しています。

## 特徴
- 銘柄コードはフォーム / CSV の両対応。重複排除・整形を自動化。
- 東証コードは自動で `.T` を補完し、米国ティッカーなど海外銘柄は原型のまま取得。
- yfinanceからPER・PBR・ROE・営業利益率・成長率などを取得し、等重みで正規化スコアを算出。
- ランキングカードとデータテーブルで主要指標を視覚化し、案件資料にそのまま転用可能なデザイン。
- ワンクリックでCSVをエクスポート。分析ロジックは`stock_analysis.py`に集約しているため、別スタック（FastAPI/Next.js等）でも流用可能。

## 必要環境
- Python 3.10 以上を推奨
- 仮想環境の利用を推奨（任意）

## セットアップ
```bash
python3 -m venv .venv
source .venv/bin/activate  # Windowsは .venv\Scripts\activate
pip install -r requirements.txt
```

## ローカルでの起動
```bash
streamlit run streamlit_app.py
```
初回アクセス時にブラウザが自動的に立ち上がらない場合は、コンソールに表示されるURLをコピーしてアクセスしてください。

## 使い方
1. STEP1セクションでコードを入力（カンマ/改行区切り対応）し、`リストに追加` をクリック。
2. 必要に応じてCSVをドラッグ＆ドロップして一括登録。
3. サイドバーでスコアリングに使う指標を選択。
4. `分析を実行` で集計。トップ銘柄カードと表が表示されます。
5. 結果表直下の `分析結果をCSVでダウンロード` から成果物を出力。

## 無料でのデプロイ方法（Streamlit Community Cloud）
1. 本リポジトリをGitHubにPushします。
2. [Streamlit Community Cloud](https://share.streamlit.io/)にサインアップ。
3. 「New app」→ GitHubリポジトリを選択 → `streamlit_app.py`をエントリポイントに設定。
4. Secretsは不要ですが、API制限を避けるために1日の利用回数を制限するなどの案内をREADMEに追記すると安心です。

## 補足
- `stock_analysis.py`に分析ロジックをまとめています。FastAPIなどのバックエンドからもそのまま利用できます。
- `fund 11.py`（Tkinter版）と処理内容をそろえているため、今後ReactやNext.jsと組み合わせる際もこのモジュールを中核にできます。
- yfinanceのAPI制限により、短時間に多数の銘柄を分析すると失敗する可能性があります。結果が出ない場合は時間を置くか、銘柄数を減らしてください。
