# Harvard Residuals 图源

在仓库根目录运行以下命令。第一条会在临时目录重新生成并逐字节比对 4 张 SVG，第二条将定稿写到 `assets/img/blog/control-data-bus/`。

```sh
python3 _scripts/control-data-bus/build.py --check
python3 _scripts/control-data-bus/build.py
```

| 正文位置 | 布局脚本 | 单图参数 | 输出 |
| --- | --- | --- | --- |
| 图 1 | `architecture.py` | `--figure architecture` | `fig1_harvard_katex.svg` |
| 图 2 横排 | `probe.py` | `--figure probe` | `fig1_cka_probe.svg` 和同名 PNG |
| 图 2 竖排 | `probe.py` | `--figure mobile` | `fig1_cka_probe_mobile.svg` |
| 图 4 | `feedback.py` | `--figure feedback` | `harvard_feedback_two_tokens_v2.svg` |

单独预览反馈图时，可以指定输出目录，保留正文中的现有图片。

```sh
python3 _scripts/control-data-bus/build.py --figure feedback --output /tmp/harvard-preview
```

## 生成环境

需要 macOS、Python 3.9 或更高版本、Xcode Command Line Tools 和 KaTeX 字体。Python 仅使用标准库。渲染器使用系统的 STIXGeneral、Helvetica Neue 和苹方，另需 KaTeX 的 `KaTeX_Main-Regular.ttf` 与 `KaTeX_Main-Bold.ttf`。

脚本优先使用 `KATEX_FONTS` 指定的目录。未设置时会查找脚本目录、仓库根目录下的 `node_modules/katex/dist/fonts`，以及 macOS 版 VS Code 自带的字体。如果没有本地副本，可通过 npm 安装定稿使用的 KaTeX 版本。

```sh
npm install --prefix "$HOME/.cache/harvard-figures" katex@0.16.22
export KATEX_FONTS="$HOME/.cache/harvard-figures/node_modules/katex/dist/fonts"
```

## 修改图稿

- `drawing.py` 定义通用图元、颜色和文字样式。`render.mm` 使用 Core Text 和 Core Graphics 将文字转成路径，浏览器无需额外字体。系统字体版本差异可能影响逐字节比对。
- 图 2 的两种布局共用 [all_plot_data.json](../../assets/img/blog/control-data-bus/plot_data/all_plot_data.json) 中的 `fig1_probe`。改数据时一起检查分层标签、趋势文案及正文图注，运行完整生成命令以同步两个布局和 PNG。
- 渲染器只在本地重新出图时编译。博客直接引用已提交的图片，Jekyll 构建无需编译这些脚本。
