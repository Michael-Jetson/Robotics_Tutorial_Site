# 机器人学笔记 · 网站

[《机器人学笔记》](https://github.com/Michael-Jetson/Robotics_Tutorial)的在线阅读网站，用 [Starlight](https://starlight.astro.build)（Astro）搭建。

本仓库只放网站框架与转换脚本。各卷正文每次编译时从 Robotics_Tutorial 现取，原文不改，所以这里不存书的内容；书的许可协议见原仓库（CC BY-NC 4.0）。

## 功能

- 中文宋体正文、坐标轴配色（x 红、y 绿、z 蓝），深浅色切换；
- 公式编译时用 KaTeX 排好，选中复制得到 LaTeX 源码；
- 左侧全书目录按卷、按“第 N 部”分组，可整栏收起；右侧本页目录小节可折叠、跟随阅读位置；
- 阅读设置：版心宽度、字号、正文字体、证明默认展开或收起（存在浏览器本地）；
- 式、表、节的引用（本章与跨章）悬停预览；点图放大；阅读进度条；
- 章首所属卷与分卷 PDF；页脚“查看本页原文”“报告错误”；中文全文搜索（Pagefind）。

## 发布流程

全书编译时内存峰值约 7–8 GB、成品约 400 MB，超过 Vercel 免费版编译机（8 GB）与命令行上传（100 MB）的上限，所以：

1. GitHub Actions（`.github/workflows/deploy.yml`）在 main 有推送、手动运行、收到 `content-updated`，或每 30 分钟查到书有新提交时，取书的最新版并编译；
2. 成品推到 `site-dist` 分支（每次覆盖，只留最新一份）；
3. Vercel 只部署 `site-dist`，作为现成的静态网站，不再编译（main 上的 `vercel.json` 关掉了 main 的自动部署）。

## 本地

```bash
npm ci
ROBOTICS_TUTORIAL_DIR=<Robotics_Tutorial 本地副本> bash scripts/build_site.sh   # 不给就自动浅克隆
npx astro preview --host 127.0.0.1 --port 4321                                  # 停止：npx astro preview stop
```

- 转换脚本：`scripts/build_content.py`（补标题、改链接、提示框与证明、两处 KaTeX 不认的矩阵环境、复制插图、按卷导读分部）；
- 卷号、卷名与分卷 PDF：`src/volumes.mjs`；首页主图：`scripts/make_hero_svg.py`。
