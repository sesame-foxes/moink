# MoInk Fork 改动与同步记录

> 本仓库 fork 自 <https://github.com/atunverse/moink> 。  
> 本文件用于记录本 fork 相对上游 `main` 的自有改动、待上游合入的 PR，以及每次同步主线后的核对项，避免长期合并时丢失改动或忘记处理。

## 分支与远程

| 名称         | 说明                                                 |
| ---------- | -------------------------------------------------- |
| `upstream` | 上游 `https://github.com/atunverse/moink.git`        |
| `origin`   | 本 fork `https://github.com/sesame-foxes/moink.git` |
| `main`     | 跟随上游主线，不在上面直接开发                                    |
| `dev`      | fork 集成分支，包含自有功能与定期合并的主线                           |

PR 分支规则：基于 `main`，只保留对应功能源码，**不提交** `page/index*.html`、`src/index_html.h` 等生成产物。

## Fork 自有改动清单

| 功能 / 改动              | 关键文件                                                                                                                                                                          | 上游状态                                           | 核对要点                                                                      |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------- | ------------------------------------------------------------------------- |
| HEIC/HEIF 本地解码支持     | `page/src/31-pick.js`、`page/src/02-body.html`、`page/vendor/heic2any.min.js`、`src/heic_js.h`、`tools/make_heic_header.py`、`src/main.c`（`GET /heic2any.js`）、`src/CMakeLists.txt` | fork 独有（PR分区占用太大，容量不匹配，不提交上游）                  | `/heic2any.js` 路由存在；`heic_js.h` 参与编译；`accept` 与 `looksLikeHeic` 逻辑在页面源码中  |
| 单槽分区 + 移除网页 OTA      | `partitions.csv`（`ota_0 0x10000/2816 KB`，无 `ota_1`）、删除 `src/ota_web.c/.h`、`src/main.c`、`src/CMakeLists.txt`、`page/src/61-ota.js`、`page/src/02-body.html`、`README.md` 开头说明     | fork 专用设计，不计划提上游                               | 无 `ota_1`、无 `/api/upload`、无 `ota_web` 引用；页面无「更新和恢复」入口                     |
| 自动唤醒间隔自定义（1–1440 分钟） | `page/src/02-body.html`、`page/src/60-device.js`                                                                                                                               | 完成 PR | `wakeSel` 含 `wakecust`、`wakeCustomRow`、`wakeMin`；`saveSleep` 校验并换算秒提交     |
| 按键蓝灯反馈               | `src/status_led.c/.h`、`src/actions.c`、`src/board_variant.h` | 完成 PR      | `status_led_key_flash/tick`、`MOINK_HAS_KEY_LED`、`MOINK_PIN_KEY_LED 8`；按键按下沿和深睡唤醒均触发 |
| CI 自动编译与打包           | `.github/workflows/build-firmware.yml`、`tools/package_flashkit.py`、`tools/extract_release_notes.py`                                                                           | fork 独有工具链，不推上游                                | workflow 构建后产出 `merged.bin` / `app.bin` 并更新 `flash_kit/`                  |
| Fork 说明              | `README.md` 开头「说明 / 注意」                                                                                                                                                       | fork 独有                                        | README 开头声明 OTA 描述无效、HEIC 改动来源                                            |

## 构建约定

- **禁止本地编译**：固件一律由 GitHub Actions（`.github/workflows/build-firmware.yml`）在推送 `dev`、`main` 或 `R*` 标签时编译、打包并发布 Release。
- 本地不要执行 `platformio run` / `pio run`；合并主线后只需按下方「生成产物」重建页面并固化 `src/index_html.h`，提交推送后交给 workflow 编译。
- 本地需要验证时，只运行静态门禁（`python page/build.py --check`、`node tools/smoke_page.js`、`python tools/check_frame.py`、`python tools/check_logargs.py`）。

## 生成产物（不要手工合并）

以下文件由源码自动生成，发生合并冲突时不要手工拼接：

- `page/index.dev.html`
- `page/index.html`
- `src/index_html.h`

统一处理方式：先解决 `page/src/` 源码冲突，再在仓库根目录重新执行：

```bash
python page/build.py
python tools/make_index_header.py
```

Windows 可直接双击根目录的 `固化.bat`（依次执行上面两步）。

## 主线同步记录

| 日期         | 上游 main           | dev 同步后提交              | 说明                                                      |
| ---------- | ----------------- | ---------------------- | ------------------------------------------------------- |
| 2026-12-07 | 合并主线（R1.4.3 时期）   | `848731e`              | 合并主线兼容性调整；**变基后的单父提交**（不是 `git merge` 的双父 merge commit） |
| 2026-12-07 | —                 | `f8823c2`              | 沿用「合并主线，兼容性调整」描述的固化/发布提交（不是变基，也不是主线合并）                  |
| 2026-12-26 | `02e8781`（R1.4.4） | `9a08bb4` → `1b1d8c6`  | `9a08bb4` 合并主线 R1.4.4；`1b1d8c6` 重新固化页面                  |
| 2026-12-29 | `0d34b72`（R1.5.0） | `41de8e88`               | 合并 main：R1.5.0 五类硬件编译期固定 + PR #18 蓝灯 + PR #19 唤醒间隔 + GPL；保留 fork 单槽无 OTA + HEIC；蓝灯改用 status_led 模块；页面移除 GPIO 面板；重新固化页面；待重打 R1.5.0 刷机包 |
| 2026-12-31 | `e39a682`（R1.5.5） | `8c2239e`（tag `R1.5.5`） | 合并 main：上游 R1.5.5（含 R1.5.1 至 R1.5.5 全部变更：负号修复、actions/power_policy 拆分、A1 800x600 画布 + PTL 真窗口 ROI、settings 日志 `%u` 修复、恢复出厂保留屏型/翻转、PR #23~#25；其中 R1.5.2 / R1.5.3 / R1.5.4 未单独打 tag）；保留 fork 单槽无 OTA + HEIC + 蓝灯（迁移至 `actions.c` 调用 `status_led_key_*`）+ 自定义唤醒；删除上游 6 变体 flash_kit bin（沿用 fork 不内置上游固件的策略）；`tools/smoke_page.js` 冲突按「单槽无 OTA」与「HEIC/蓝灯正向断言」解决；已重建页面并固化 `src/index_html.h`；固件交由 GitHub workflow 编译打包 |
|            |                   |                        |                                                         |

> 注：`848731e` 虽然提交信息写「合并主线」，但 rebase 后是单父线性提交，`git log --merges` 看不到；统计主线同步记录时要按提交信息一并计入。`f8823c2` 只是复用了「合并主线，兼容性调整」这句描述，不是变基合并。
