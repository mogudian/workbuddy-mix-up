---
name: mix-up
description: 在本地混淆或解混淆静态图片。适用于“图片混淆”“解混淆”“还原混淆图”“小番茄解图”和 Gilbert 曲线像素重排。
---

# 图片混淆与还原

在用户当前工作区运行，保留该目录作为工作目录。使用附件的本地路径，混淆选 `encode`，解混淆选 `decode`。每张图按请求处理一次。

```sh
PY="$HOME/.workbuddy/binaries/python/envs/default/bin/python3"
SCRIPT="$HOME/.workbuddy/skills/mix-up/scripts/mix.py"
"$PY" "$SCRIPT" decode "输入图片.jpg"
```

若技能安装在其他位置，使用本 SKILL.md 同级的 `scripts/mix.py`。若内置环境不可用，选用带 Pillow 10+ 的 Python 3.9+ 或 `uv run --script`。

- 默认输出到工作区的 `output/混淆/` 或 `output/解混淆/`，重名自动编号。
- 指定位置时，在输入路径后追加完整 PNG 路径。若只给目录，先展开 `~`，再追加原文件主名和 `-mixed.png` 或 `-restored.png`，重名时追加编号。保留原文件。
- 只保存最终 PNG。成功时仅用行内代码回复脚本打印的绝对路径，每行一个。失败时简述原因。不在聊天中展示图片、缩略图或内容描述，不自动打开结果。
- 仅支持单帧图，按 EXIF 方向输出 8 位 RGBA。仅在排错时核对原始尺寸和混淆次数，裁剪、缩放和有损压缩都可能影响还原。
