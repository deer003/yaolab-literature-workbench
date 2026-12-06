# YAO LAB · 四组文献情报工作台

基于腾讯 ima「**Yaolab**」知识库（2,444 条沉淀文献与子刊分析范式）梳理的四组研究画像构建的**双模式科研文献工作台**：
- **细胞组（细胞调控组）** — 王洪辉老师（DNA纳米技术、膜受体逻辑编程、DNA-PAINT、细胞力学传感、合成受体）
- **蛋白组** — 黄燕老师（AI蛋白从头设计、RFdiffusion/AlphaFold 3、Lanmodulin 稀土/铀酰结合蛋白、蛋白自组装与表达纯化）
- **探针组** — 旷实老师（荧光RNA适配体、活细胞/超分辨成像、RNA相分离、近红外/AIE/多模态探针、生物/化学发光）
- **Cas 组** — 雷春阳老师（CRISPR-Cas12a/13a 反式切割诊断、无细胞生物传感器、POCT、Cas 蛋白与 PAM 工程化）

数据源聚合 **PubMed E-utilities** 与 **OpenAlex**（含 *Nature/Science/Cell* 系列、*JACS*、*Angew*、*NAR*、*Anal Chem* 及 *bioRxiv / ChemRxiv* 预印本），零第三方 Python 依赖。

---

## 模式一：本地全功能工作台（Local Workbench）

适合个人电脑日常科研使用，支持**页面内一键抓新**、**收藏/已读/笔记持久化到 `data/user_state.json`** 及组会 Markdown 导出。

1. **启动工作台**（直接双击运行）：
   ```bat
   start_local_workbench.bat
   ```
   或命令行启动：
   ```bash
   python server.py --port 8765
   ```
   浏览器访问：`http://127.0.0.1:8765/`

2. **手动命令行刷新最近 7 天文献**：
   ```bash
   python scripts/fetcher.py --days 7
   ```

3. **开启 Windows 每日定时自动抓取（每天 08:30）**：
   在 PowerShell 中执行一次即可：
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\setup_daily_schedule.ps1
   ```

---

## 模式二：GitHub Pages 静态网页 + Actions 每日自动更新

适合全实验室 60+ 成员通过网页直接查看每日自动更新的四象限文献。

1. **推送到 GitHub 仓库**：
   将本文件夹 `yaolab-workbench` 推送至你的 GitHub 仓库（如 `yaolab-literature-workbench`）。
2. **开启 GitHub Pages**：
   打开仓库 `Settings -> Pages -> Build and deployment`：
   - Source 选择 **Deploy from a branch**
   - Branch 选择 `main`，目录选择 **`/docs`**，保存。
3. **开启 GitHub Actions 自动写入权限**：
   - 进入 `Settings -> Actions -> General -> Workflow permissions`，勾选 **Read and write permissions**。
   - `.github/workflows/daily-update.yml` 将在每天 **北京时间 08:30（UTC 00:30）** 自动抓取最新文献并更新 `docs/data/papers.json` 与 `docs/data/papers.js`；你也可以在 `Actions` 页面点击 **Run workflow** 手动触发。

> 提示：你也可以直接双击打开 `docs/index.html`（离线 `file://` 模式），页面会自动读取 `docs/data/papers.js` 完整展示。

---

- **按月分片永久归档（只增不删）**：每天抓取的最新一周文献默认展示于首屏（`papers.json` 保持轻量化），同时自动去重合并至 `data/archive/YYYY-MM.json` 与 `docs/data/archive/YYYY-MM.json`，并维护 `archive_index.json` 索引。前端顶栏支持一键切换历史月份归档，或勾选「含全部历史」跨月联合检索；收藏的文献会自动保存快照永不沉底。
- **自定义检索词、期刊权重与三段式中文深度总结**（不限字数，结果缓存于 `data/summaries_cache.json`）：
- 如需后续每日自动抓取时调用大模型生成深度中文总结：
  - **本地模式**：复制 `.env.example` 为 `.env`，填入 `GEMINI_API_KEY` 或 `DEEPSEEK_API_KEY` / `OPENAI_API_KEY` 即可；
  - **GitHub Actions 模式**：在仓库 `Settings -> Secrets and variables -> Actions` 添加同名 Secret 即可；未配置 Key 时会自动使用结构化规则摘要兜底。
- 所有四组检索式、加权关键词（标题 2.5× / 摘要 1.0×）、中文细分方向标签及期刊分级规则均集中定义在 `scripts/config.py`，修改后重新运行 `python scripts/fetcher.py` 即可生效。
