# OnePiece Studio · 工业级项目文件目录规范

为保证**全仓 35+ 项历史工程与几何测试零破坏**，同时彻底解决早期目录（`build/`、`action/`、`out/`、`manga/`）散乱、实验素材与定版正片混杂的问题，本项目采用 **双层兼容工业架构**：

- **规范工业视图层（`pipeline/`）**：面向导演、审核与自动化门禁的唯一权威目录树，按 7 个独立生产阶段严格分层，每层内置 `STAGE_MANIFEST.json` 清单，严格隔离正片主线与 AI 实验沙箱。
- **底层工具与兼容层（`studio/`、`action/`、`engine/`、`tests/`）**：保留全部既有脚本与 C++ 几何引擎入口，`studio/` 作为统一编排与 Web UI 控制面。

```text
OnePiece-3D/
├── pipeline/                        # 【工业级权威目录树 · 7 步分层】
│   ├── ARCHITECTURE.md              # 本目录与分层规范
│   ├── standards.json               # 工业级动漫量化质检标准（画质/排版/响度/隔离门禁）
│   ├── 01_bible/                    # STG-01 角色设定与画风基准库 + 官方声优索引
│   ├── 02_core_master/              # STG-02 第二幕 75.85s 定版正片（锁定保护）
│   ├── 03_storyboard_panels/        # STG-03 17 张尾田风 2400×1350 Jump 原画池
│   ├── 04_overlays_subtitles/       # STG-04 30 套 1902×1080 RGBA 图层 + 无重影 Act-2 软字幕
│   ├── 05_audio_master/             # STG-05 180s 48kHz 广播级母带音轨 + 18 句官方对白表
│   ├── 06_sandbox_lab/              # STG-06 AI 扩充实验沙箱（严格隔离，禁止直入主线）
│   ├── 07_deliverables/             # STG-07 终审交付成片（H.264 / HEVC / 海报 / 20格总览 / 审计）
│   └── _archive/                    # 历史废弃试错目录索引（如旧版 AI 序幕 build/ext）
├── studio/                          # 【OnePiece Studio 控制面 & Web UI 工作台】
│   ├── pipeline_spec.py             # 7 步 DAG 定义与资产注册表
│   ├── build_pipeline_layout.py     # 一键重建/同步 pipeline/ 工业目录与阶段清单
│   ├── qa_engine.py                 # 基于 standards.json 的自动化量化质检引擎
│   ├── state_store.py               # 原子状态机、定版锁、审计日志与可逆回收站
│   ├── runner.py                    # 独立阶段执行器与实时日志流
│   ├── server.py                    # HTTP/REST + Byte-Range 206 视频流服务端
│   ├── state/                       # 运行态持久化 (pipeline_state.json, audit_log.jsonl)
│   ├── trash/                       # 可逆回收站（丢弃素材安全归档，支持一键恢复）
│   └── web/                         # Web UI 前端 + 品牌 Logo/Favicon
├── action/                          # 音视频恢复、混音、60fps GPU 渲染执行脚本
├── engine/ & film/ & scripts/       # 底层 3D/几何校验与既有管线模块
├── manga/ & punk-hazard/            # 漫画与官方原声库素材
├── out/                             # 底层成片物理输出目录（供历史放映页与测试兼容）
└── tests/                           # 35+ 项全仓自动化回归测试
```
