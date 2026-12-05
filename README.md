# SPIN / AR Lab — GitHub Pages 靜態展示網站

可直接用 GitHub Pages 公開，毋須後端或第三方 3D 模型服務。

## V2 架構

- 外部攝影機 **A + B**：經同步和標定，估計球心 3D 位置、連續位置推得速度；另在能追蹤球面紋理、曝光/幀率足夠時，估計三維角速度與 RPM。**注意：兩台相機不能保證普通無標記桌球的旋轉可測。**
- 運算主機：球體狀態融合、時間戳和延遲補償、傳送顯示內容。
- 眼鏡 **C + IMU**：讀取桌面固定定位標記，追蹤眼鏡 6DoF 姿態；**不參與高速旋轉辨識**。
- AR 投影：將世界座標的球位轉換為眼鏡座標，在球旁顯示方向及 RPM。

目前是一個工程**概念模擬器**：所有 RPM、球路、球速、攝影機光線以及 AR UI 均為示意，沒有接上真實攝影機。C 的定位標記畫面也只是概念示意，不是真正的 AprilTag 偵測器。

## 發布為 GitHub Pages

1. 到 GitHub 點 **New repository**，取名 `spin-ar-lab`，設為 **Public**，Create repository。
2. 選 **Add file → Upload files**，將本資料夾中的 `index.html`, `README.md`, `.nojekyll` 上傳到倉庫**根目錄**，提交。若 `.nojekyll` 隱藏檔不好上傳，先放 `index.html` 即可。
3. 到倉庫 **Settings → Pages**，在 **Build and deployment → Source** 選 **Deploy from a branch**，Branch 選 `main`，Folder 選 `/(root)`，Save。
4. GitHub Pages 網址通常為 `https://<username>.github.io/spin-ar-lab/`，發佈完成後請以 Settings → Pages 顯示的地址為準。

> GitHub Pages 是**靜態網頁託管**，足以展示這個 3D 概念模型。未來若要接攝影機、做高幀率影像運算，需要另外規劃運算端（本地 PC／伺服器）和即時通訊。
