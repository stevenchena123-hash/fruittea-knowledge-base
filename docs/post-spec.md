# YaYa Goodthings FB / IG 貼文生成規格（摘要）

完整版：[FB-IG-post-spec.pdf](./FB-IG-post-spec.pdf)（2026-12-13 起適用）
流程：GitHub fruittea-knowledge-base → Meta Business Suite 建草稿（FB 粉專 YaYa Goodthings、IG @yayagoodthings），只存草稿，不直接發布。
草稿先放 `Inbox/`，審核通過後移到 `Library/`；自動化從 `Library/` 讀取。

## 1. 圖片
- **1080 × 1350 px（4:5 直式）**，JPG、sRGB，每張 200 KB～1 MB（上限 8 MB）。**不要用 3:4 或 9:16**。一組 4 張必須同尺寸。
- 生圖工具可選 `1120x1440 ( 7:9 )`，`scripts/add_text.py` 會置中裁成 4:5，並縮到 1080×1350。
- 4 張，順序固定：
  1. 封面：大標題＋主視覺，3 秒內看懂主題
  2. 步驟／配方
  3. 情境／感受
  4. 產品實拍＋品牌名＋網址
- 文字安全區：上下左右各留至少 8%（腳本已處理）。封面標題最多 2 行，每行約 4～6 個英文單字。
- AI prompt 一律加上：`vertical 4:5 composition, clean empty space at the top for title text, no text, no logo, no brand label, no watermark, no people faces`。文字全部後製，不讓 AI 生成文字。
- 寫實風格 AI 圖在 FB／IG 都要開 AI 標示；post.md 要註明哪幾張是 AI 生成、哪幾張是實拍。

## 2. Facebook 文案
- 英文、第一人稱、生活感，不要廣告腔。**80～130 字**。
- 結構：
  1. 第一行 hook（情境＋時間點）
  2. 條列配方（•），寫份量、溫度、時間
  3. 一段感受
  4. 變化版 1～2 行
  5. 一句互動問題
  6. **3～5 個 hashtag**，含 #yayagoodthings
- 可放官網連結（不要多）。不寫功效（detox、immunity、boost、cure 等）。

## 3. Instagram 文案
- 英文，**50～90 字**。第一行就是 hook＋swipe 提示，重點放在前 125 字元內。
- 結構：hook → 一句話配方 → 一句感受 → 一句變化版 → **二選一**互動問題 → `Shop link in bio → @yayagoodthings`
- **最多 5 個 hashtag**：品類 1＋主題 2＋情境 1＋品牌 1，例如 `#fruittea #teatime #cozyseason #winterdrinks #yayagoodthings`。
- 不貼網址。關鍵字直接寫進文案本文。

## 4. post.md
- FB 和 IG 的 slug 相同，日期前綴用建立日期。
- frontmatter：date／platform／topic／product／status（可另加 design）
- `## FB 貼文文案` 或 `## IG 貼文文案`：**只放要貼上的英文文案**（含 hashtag），自動化只擷取這一段。註解、說明不要放這裡。
- `## 配圖預覽`（依序 image-1～4，註明 AI 生成或實拍）
- `## 中文對照`
- `## 圖片上的文案`
- `## AI 生圖 Prompt`（含 seed）
- `## 發布前檢查`：品項名稱、第一人稱是否屬實（FTC）、AI 標示、無功效宣稱
