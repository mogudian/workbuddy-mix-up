# mix-up · WorkBuddy 图片混淆与还原

在 WorkBuddy 中打乱一张静态图片的像素，或还原使用相同算法处理的图片。脚本在本地读写文件，保留原图，结果保存为 PNG。技能默认只回复文件路径，不在对话中展示图片。

[下载安装包](./mix-up.zip) · [查看技能说明](./mix-up/SKILL.md) · [查看 Python 源码](./mix-up/scripts/mix.py)

> **请按原文件传输混淆图。** 截图、裁剪、缩放或转成 JPG 都可能破坏还原效果。像素重排没有密钥，不能用于保护机密信息。

## 安装到 WorkBuddy

以下步骤适用于 macOS，已在 WorkBuddy 5.13.2 上验证。

1. 打开上方安装包链接，点击 GitHub 文件页的 **Download raw file**，将 `mix-up.zip` 保存到下载目录。它只包含技能和脚本。仓库首页的 **Code → Download ZIP** 下载的是整个仓库。
2. 在终端运行以下命令。若已安装旧版本，先将原来的 `mix-up` 文件夹移到技能目录外备份，`-n` 会跳过已有文件。

   ```sh
   mkdir -p "$HOME/.workbuddy/skills"
   unzip -n "$HOME/Downloads/mix-up.zip" -d "$HOME/.workbuddy/skills"
   ```

3. 确认文件位于 `~/.workbuddy/skills/mix-up/SKILL.md`，然后打开 **WorkBuddy → 专家·技能·连接器 → 技能 → 已安装 → 用户自定义**，确认 `mix-up` 已启用。

如果已经克隆仓库，也可以直接把仓库里的 [mix-up](./mix-up/) 文件夹复制到 `~/.workbuddy/skills/`。避免解压成 `mix-up/mix-up/SKILL.md` 两层目录。

## 在对话里使用

添加图片附件，在输入框中输入 `/` 并选择 `mix-up`，再写明要执行的操作。下面用 `旅行.png` 演示一次完整往返。

| 输入附件 | 对话指令 | 保存位置 |
| --- | --- | --- |
| `旅行.png` | `/mix-up 混淆` | `output/混淆/旅行-mixed.png` |
| `旅行-mixed.png` | `/mix-up 解混淆` | `output/解混淆/旅行-mixed-restored.png` |
| `旅行-mixed.png` | `/mix-up 解混淆，保存到 ~/Downloads` | `~/Downloads/旅行-mixed-restored.png` |

默认路径相对于当前工作区。默认文件名已存在时，脚本会依次追加 `-2`、`-3` 等编号。每次执行只变换一次，不自动判断图片是否已混淆或混淆了几次。

## 在终端运行

需要 Python 3.9+ 和 Pillow 10+。如果使用 WorkBuddy 自带的 Python，可在存放图片的目录执行以下命令，将 `旅行.png` 替换成自己的文件名。

```sh
PY="$HOME/.workbuddy/binaries/python/envs/default/bin/python3"
SCRIPT="$HOME/.workbuddy/skills/mix-up/scripts/mix.py"

"$PY" "$SCRIPT" encode "旅行.png"
"$PY" "$SCRIPT" decode "output/混淆/旅行-mixed.png" "$HOME/Downloads/旅行-还原.png"
```

终端的可选输出参数必须是完整、未占用的 `.png` 文件路径。脚本自动创建缺失的父目录，成功时向标准输出写入结果的绝对路径。出错时返回非零退出码，错误信息写入标准错误。

没有 WorkBuddy 自带环境时，也可以在仓库根目录使用 [uv](https://docs.astral.sh/uv/) 运行。脚本已声明 Pillow 依赖。

```sh
uv run --script mix-up/scripts/mix.py encode "旅行.png"
uv run --script mix-up/scripts/mix.py decode "output/混淆/旅行-mixed.png"
```

## 还原效果与兼容性

- **支持的图片**　可由 Pillow 读取的单帧图片，例如 PNG、JPEG、WebP。脚本先按 EXIF 方向校正，再以 8 位 RGBA 处理，透明通道随像素一起移动。
- **无损还原的范围**　未经修改的混淆 PNG 可以还原转换后的 RGBA 像素。原文件的压缩编码、高位深和完整元数据无法据此恢复。
- **还原后仍是碎片**　先核对是否拿到了原尺寸混淆图，再确认使用的算法和处理次数。图片若混淆了两次，就对第一次的还原结果再解混淆一次。
- **大图互通**　[小番茄混淆图](https://xiaofanqiehunxiaotu.com/) 在载入超过 800 万像素或单边超过 4000 像素的图片时会缩小图片。本脚本保留尺寸，大图建议在本地完成整个往返。

## 算法与测试

重排规则参考[小番茄的公开实现](https://xiaofanqiehunxiaotu.com/js/tool.js)。脚本用广义希尔伯特曲线（Gilbert）遍历矩形图片，得到包含 `N = 宽 × 高` 个像素的序列。混淆时将序列中的第 `i` 个像素移到 `(i + k) mod N`，还原时反向移动相同的距离，其中 `k = floor(N × (√5 − 1) / 2 + 0.5)`。

在仓库根目录运行以下命令，检查参考像素顺序、RGBA 往返、默认输出路径、重名编号和已有文件保护。测试使用临时生成的数据，无需提供图片。

```sh
uv run --with 'Pillow>=10' python -m unittest discover -s mix-up/scripts -v
```

修改技能后，可在提交前从仓库根目录重新生成安装包。以下命令仅打包技能说明、脚本和测试。

```sh
python3 - <<'PY'
from zipfile import ZIP_DEFLATED, ZipFile

with ZipFile("mix-up.zip", "w", compression=ZIP_DEFLATED) as package:
    for path in ("mix-up/SKILL.md", "mix-up/scripts/mix.py", "mix-up/scripts/test_mix.py"):
        package.write(path)
PY
```
