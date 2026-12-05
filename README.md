# SPIN / AR · 三攝影機桌球旋轉輔助系統（工程研究 V3）

> 📌 **目前是可執行的幾何/旋轉/通訊研究原型 + 詳細硬體設計書。不是已完成的即時 AR 實機，也不是已驗證兩台相機能測量普通球所有旋轉。**

## 🎯 架構

- **相機 A + B（兩台外部工業高速 global-shutter 相機）**：同步測量球面影像；三角化得到球心 3D 位置 p、Kalman 得速度 v；對**有識別標記**的球估計姿態 R 和三維角速度 ω / RPM。
- **電腦 PC**：統一世界座標、時鐘、狀態追蹤與延遲外推，透過 UDP 傳送 p/v/ω/quality。
- **眼鏡 C + IMU（6DoF）**：只定位使用者頭部/球桌，不承擔高速旋轉辨識；AR 畫面在球**旁**顯示方向箭頭與 RPM。

## 📖 完整設計書（內容就在儲存庫）

1. [系統需求與架構](docs/01_系統需求與架構.md)
2. [硬體選型、晶片與光學公式](docs/02_硬體規格_採購與光學.md)
3. [完整數學推導：透視、三角化、Kabsch、SO3、Kalman、AR](docs/03_數學推導與演算法.md)
4. [詳細接線表：Pico 2、SN74AHCT125N、FLIR 6pin、觸發同步](docs/04_電路與同步接線.md)
5. [Python/PySpin/Unity 軟體工作流](docs/05_軟體架構與操作.md)
6. [實驗驗收：旋轉真值、誤差、延遲、里程碑](docs/06_驗證計畫與里程碑.md)
7. [研究論文、廠商官方技術文件與限制](docs/07_來源_採購核對與開放議題.md)
8. [方案比較、成本規劃、失敗決策](docs/08_決策矩陣_預算與升級.md)

**在 GitHub Pages 開啟互動式說明：** [`engineering.html`](engineering.html)；3D 模型：[`index.html`](index.html)。

## 🔧 安裝／立即執行（未購買任何設備也能執行）

```bash
python -m pip install -r requirements.txt
python scripts/demo_synthetic.py
python -m pytest -q
```

以理想化合成相機資料模擬桌球三角定位與表面標記角速度。該資料**假設每個標記的 ID 已知，且兩攝影機都看得到**。目前實際測試為 `3 passed`，合成示例 RPM 約 3,232 對應真值 3,224、定位誤差約 0.37mm。**不是實機精度**。

另有更接近真實介面的帶標記 2D 像素資料測試：

```bash
python scripts/generate_demo_labeled_markers.py
python scripts/spin_from_labeled_markers.py \
  --input examples/ideal_labeled_markers.json \
  --calib examples/ideal_stereo_table.npz \
  --out examples/spin_results.jsonl
```

## 🧩 程式目錄

- `src/spinar/`：雙目三角化、姿態與轉速、Kalman、物理示意、JSON 封包。
- `scripts/`：合成模擬、外部標記像素資料旋轉估計、雙目棋盤標定、桌面對位、雙影片橘球追蹤、FLIR 取像 bring-up。
- `firmware/pico2_trigger.py`：Pico 2 硬體 500Hz PWM（接線**必須**按 docs/04 檢查）。
- `unity/SpinARReceiver.cs`：Unity 接 UDP 資料、外推球位置、顯示 RPM；需另整合真實 AR SDK/坐標錨點。
- `index.html`：先前可公開部署的 3D 球桌互動概念模型。
- `engineering.html`：完整可在手機、電腦看的工程規格書。

## 🌐 GitHub Pages 公開

1. 把這個資料夾**裡面的所有檔案/資料夾**上傳到已建立的 `Table-Tennis-Spin-Aid-Model` 儲存庫根目錄，確認 `index.html` 在最上層。
2. GitHub → `Settings` → `Pages` → `Deploy from a branch` → `main` → `/(root)` → `Save`。
3. 3D 模擬器：`https://<account>.github.io/Table-Tennis-Spin-Aid-Model/`；研究書：`https://<account>.github.io/Table-Tennis-Spin-Aid-Model/engineering.html`。以 Pages 顯示的公開地址為準。
4. **GitHub Pages 只是展示/靜態檔案**。FLIR USB 擷取、同步器、GPU、Unity 仍須在真實機器執行，不會由 Pages 提供高FPS算力。

## ⚠️ 重大限制

- 普通白色桌球上的旋轉**不一定可觀測**；使用非對稱標記球是第一版設計前提。
- 720×540、522FPS 的相機在全桌畫面下球體像素太少；第一版應只涵蓋有限的「測量門」。
- 真實 marker detection / identity association、自動 AR anchor、實體時鐘同步的軟體仍待開發和測試。
- 電路需示波器/萬用表先驗證，**不要未測試就接貴重攝影機**。
- 不宣稱眼鏡已能在實際接球前顯示正確轉速。

最後查核：2026-12-05。研究資料與廠商規格請見 [來源](docs/07_來源_採購核對與開放議題.md)。
