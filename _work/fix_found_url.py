import os, glob

ROOT = r"D:\YoYo\YoYo-study\YoYo-study\RRR\00 Fundation 26字母"
MARK = "/* 兼容旧链接：目录分隔符被编码为 %2F 时自动纠正，保证相对图片/音频路径正确 */"
SNIPPET = """<script>
%s
if(/%%2F/i.test(location.pathname)){
  location.replace(location.pathname.replace(/%%2F/gi,'/')+location.search+location.hash);
}
</script>
""" % MARK

files = sorted(glob.glob(os.path.join(ROOT, "A*_Fundation_*", "*.html")))
changed = []
for f in files:
    with open(f, "r", encoding="utf-8") as fh:
        s = fh.read()
    if MARK in s:
        continue
    anchor = '<meta charset="UTF-8">'
    if anchor not in s:
        print("NO ANCHOR:", f)
        continue
    s = s.replace(anchor, anchor + "\n" + SNIPPET.rstrip("\n"), 1)
    with open(f, "w", encoding="utf-8", newline="") as fh:
        fh.write(s)
    changed.append(os.path.basename(f))

print("total=%d changed=%d" % (len(files), len(changed)))
print("\n".join(changed[:40]))
