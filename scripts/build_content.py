#!/usr/bin/env python3
"""把《机器人学笔记》仓库里的分卷 Markdown 转成 Starlight 能读的内容。

用法：python3 scripts/build_content.py <教程仓库根目录> [卷名 ...]
  不给卷名时转全书八个目录（卷首加七卷），按书里的卷序。

原文一个字不改，只做网站需要的几处机械转换：
  1. 补 frontmatter：标题取正文第一个一级标题，正文里去掉这个标题（Starlight 自己会显示），
     并去掉紧跟其后的“> 所属卷：……”一行（左侧目录已经承担这个作用）；
  2. 提示框 `> [!TYPE]` + 粗体标题行 → Starlight 提示框 `:::类型[标题]`；
     标题是“证明”的改成可折叠块（默认收起）；
  3. 站内链接 `xx.md#锚点` → 网站路径；没收进网站的卷，链到 GitHub 上的原文；
  4. KaTeX 不认识的两个矩阵环境（bsmallmatrix、psmallmatrix）换成等价写法；
  5. 把每卷的 assets/ 原样复制过去；
  6. 每页记下 GitHub 上原文的地址（页脚“查看本页原文”）。
同时写出 src/generated/volumes.json（左侧目录用）。
"""
import json
import urllib.parse
import re
import shutil
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
DOCS = SITE / "src" / "content" / "docs"
GEN = SITE / "src" / "generated"
GITHUB_BLOB = "https://github.com/Michael-Jetson/Robotics_Tutorial/blob/main/volumes"
ALL_VOLUMES = ["前言与记号约定", "数学基础", "状态估计", "SLAM与感知", "移动规划与决策", "控制理论", "机器人学基础", "强化学习运动控制"]

# 提示框类型 → Starlight 的四种提示框
ASIDE = {"NOTE": "note", "TIP": "tip", "WARNING": "caution", "CAUTION": "danger", "IMPORTANT": "note"}

H1 = re.compile(r"^#\s+(.+?)\s*$")
CALLOUT = re.compile(r"^>\s*\[!([A-Z]+)\]\s*$")
BOLD_TITLE = re.compile(r"^\*\*(.+)\*\*\s*$")
LINK = re.compile(r"\]\(([^)\s]+?\.md)(#[^)\s]*)?\)")


def page_slug(volume: str, stem: str) -> str:
    return volume if stem == "README" else f"{volume}/{stem}"


def rewrite_links(text: str, volume: str, included: set) -> str:
    def repl(m):
        target, anchor = m.group(1), m.group(2) or ""
        if target.startswith(("http://", "https://")):
            return m.group(0)
        parts = Path(volume, target).parts  # 相对本卷目录解析
        norm = []
        for p in parts:
            if p == "..":
                if norm:
                    norm.pop()
                else:
                    norm.append("..")
            elif p != ".":
                norm.append(p)
        if norm == ["..", "README.md"]:  # 全书总目录 → 网站首页
            return f"](/{anchor})"
        if len(norm) == 2:
            vol, fname = norm
            stem = Path(fname).stem
            if vol in included:
                return f"](/{page_slug(vol, stem)}/{anchor})"
            return f"]({GITHUB_BLOB}/{vol}/{fname}{anchor})"
        return m.group(0)

    return LINK.sub(repl, text)


def fix_math(text: str) -> str:
    text = text.replace(r"\begin{bsmallmatrix}", r"\left[\begin{smallmatrix}")
    text = text.replace(r"\end{bsmallmatrix}", r"\end{smallmatrix}\right]")
    text = text.replace(r"\begin{psmallmatrix}", r"\left(\begin{smallmatrix}")
    text = text.replace(r"\end{psmallmatrix}", r"\end{smallmatrix}\right)")
    return text


def convert_callouts(lines):
    out, i, stats = [], 0, {"aside": 0, "proof": 0}
    while i < len(lines):
        m = CALLOUT.match(lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        kind = ASIDE.get(m.group(1), "note")
        body = []
        i += 1
        while i < len(lines) and lines[i].startswith(">"):
            body.append(re.sub(r"^> ?", "", lines[i]))
            i += 1
        title = ""
        while body and not body[0].strip():
            body.pop(0)
        if body:
            t = BOLD_TITLE.match(body[0].strip())
            if t:
                title = t.group(1)
                body.pop(0)
        while body and not body[0].strip():
            body.pop(0)
        if title.startswith("证明") and "$" not in title:
            stats["proof"] += 1
            out += [f'<details class="proof"><summary>{title}</summary>', ""] + body + ["", "</details>"]
        else:
            stats["aside"] += 1
            label = f"[{title}]" if title else ""
            out += [f":::{kind}{label}"] + body + [":::"]
    return out, stats


def convert_page(src: Path, volume: str, included: set):
    lines = src.read_text(encoding="utf-8").split("\n")
    title, body, seen_h1 = src.stem, [], False
    k = 0
    while k < len(lines):
        line = lines[k]
        m = H1.match(line)
        if not seen_h1 and m:
            title, seen_h1 = m.group(1), True
            k += 1
            # 去掉标题后的空行与“所属卷”一行
            while k < len(lines) and not lines[k].strip():
                k += 1
            if k < len(lines) and lines[k].startswith("> 所属卷："):
                k += 1
            continue
        body.append(line)
        k += 1
    body, stats = convert_callouts(body)
    text = "\n".join(body)
    text = rewrite_links(text, volume, included)
    text = fix_math(text)
    fm = ["---", f"title: {json.dumps(title, ensure_ascii=False)}",
          f"slug: {json.dumps(page_slug(volume, src.stem), ensure_ascii=False)}",
          f"editUrl: {GITHUB_BLOB}/{urllib.parse.quote(volume)}/{urllib.parse.quote(src.name)}", "---", ""]
    return title, "\n".join(fm) + text, stats


PART_HEAD = re.compile(r"^###\s+第\s*(\d+)\s*部[：:]\s*(.+?)\s*$")
TOC_LINK = re.compile(r"^\s*[-*]\s+\[([^\]]+)\]\(([^)#]+\.md)\)")


def parts_from_readme(readme: Path, vol: str, pages: list) -> list:
    """按卷导读“章节目录”一节里的“### 第 N 部：名称”与其下的章链接分部；
    目录里没列到的章放在最后一组。只有一部（或没有分部）时返回一个不带名字的组。"""
    by_slug = {p["slug"]: p for p in pages}
    parts, used, cur, in_toc = [], set(), None, False
    if readme.exists():
        for line in readme.read_text(encoding="utf-8").split("\n"):
            if line.startswith("## "):
                in_toc = line.strip() == "## 章节目录"
                continue
            if not in_toc:
                continue
            m = PART_HEAD.match(line)
            if m:
                cur = {"label": f"第 {m.group(1)} 部　{m.group(2)}", "pages": []}
                parts.append(cur)
                continue
            m = TOC_LINK.match(line)
            if m and cur is not None:
                slug = page_slug(vol, Path(m.group(2)).stem)
                if slug in by_slug and slug not in used:
                    cur["pages"].append({"label": m.group(1).strip(), "slug": slug})
                    used.add(slug)
    rest = [p for p in pages if p["slug"] not in used]
    if len(parts) <= 1:
        return [{"label": None, "pages": (parts[0]["pages"] if parts else []) + rest}]
    if rest:
        parts.append({"label": "其他", "pages": rest})
    return parts


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]) / "volumes"
    volumes = sys.argv[2:] or ALL_VOLUMES
    included = set(volumes)
    nav, total = [], {"pages": 0, "aside": 0, "proof": 0}
    for vol in volumes:
        src_dir, dst_dir = root / vol, DOCS / vol
        dst_dir.mkdir(parents=True, exist_ok=True)  # 同名文件直接覆盖，不删除旧文件
        pages = []
        for src in sorted(src_dir.glob("*.md")):
            title, content, stats = convert_page(src, vol, included)
            name = "index.md" if src.stem == "README" else src.name
            (dst_dir / name).write_text(content, encoding="utf-8")
            total["pages"] += 1
            total["aside"] += stats["aside"]
            total["proof"] += stats["proof"]
            if src.stem != "README":
                pages.append({"label": title, "slug": page_slug(vol, src.stem)})
            else:
                overview = {"label": "本卷导读", "slug": page_slug(vol, "README")}
        if (src_dir / "assets").is_dir():
            shutil.copytree(src_dir / "assets", dst_dir / "assets", dirs_exist_ok=True)
        nav.append({"volume": vol, "overview": overview, "parts": parts_from_readme(src_dir / "README.md", vol, pages)})
    GEN.mkdir(parents=True, exist_ok=True)
    (GEN / "volumes.json").write_text(json.dumps(nav, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"转了 {len(volumes)} 卷 {total['pages']} 页；提示框 {total['aside']} 个，可折叠证明 {total['proof']} 个")


if __name__ == "__main__":
    main()
