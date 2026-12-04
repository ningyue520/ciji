"""把真程序的 CSS 抽出来，作用域收进 .phone，拼成「首页版式调节器」。

为什么要抽而不是手抄：
  调节器必须和 App 用同一套样式（--hx-* 四主题、.sp2-* 卡片、.hf-* 底部），
  手抄一份必然漂移；直接读源码里的 <style> 才能保证「调出来的数就是真机上的效果」。

作用域改写：
  body / html / :root  →  .phone     （App 是整页，调节器里手机只是一个盒子）
  .card-body 这类带连字符的类名不受影响（正则加了前后边界保护）。
"""
import re
import pathlib

ROOT = pathlib.Path(r"D:/软件实现/单词记忆软件")
SRC = ROOT / "下方中文释义版/源码/词记主程序.html"
TPL = ROOT / "改进/_regulator.src.html"
OUT = ROOT / "改进/首页版式调节器.html"

html = SRC.read_text(encoding="utf-8")
m = re.search(r"<style>(.*?)</style>", html, re.S)
if not m:
    raise SystemExit("找不到 <style> 块")
css = m.group(1)

# 作用域收窄：只在「独立单词」时替换，避免 .card-body / -webkit-body 之类被误伤
css = re.sub(r"(?<![\w-])body(?![\w-])", ".phone", css)
css = re.sub(r"(?<![\w-])html(?![\w-])", ".phone", css)
css = css.replace(":root", ".phone")

tpl = TPL.read_text(encoding="utf-8")
if "/*__APP_CSS__*/" not in tpl:
    raise SystemExit("模板缺少占位符")

# 装饰图内联成 base64：调节器可能被内置预览面板用 http 打开、也可能双击走 file://，
# 相对路径在两种环境下不一定都解析得到，取景框会空白（用户 2026-10-27：「怎么没有图片」）。
import base64

def data_uri(p: pathlib.Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")

INK = ROOT / "下方中文释义版/源码/deco_ink.webp"
MECHA = ROOT / "下方中文释义版/源码/deco_mecha.webp"
for ph, f in (("__DECO_INK__", INK), ("__DECO_MECHA__", MECHA)):
    if not f.exists():
        raise SystemExit(f"缺图片 {f}")
    if ph not in tpl:
        raise SystemExit(f"模板缺少占位符 {ph}")
    tpl = tpl.replace(ph, data_uri(f, "image/webp"))

out = tpl.replace("/*__APP_CSS__*/", css)
OUT.write_text(out, encoding="utf-8")

print("写入", OUT)
print("CSS 行数", css.count("\n") + 1, "文件大小", len(out.encode("utf-8")), "字节")
