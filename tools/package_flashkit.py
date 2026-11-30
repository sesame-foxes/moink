#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把编译产物装入 flash_kit/ 并打包成一键刷机包 zip。

用法：
    python tools/package_flashkit.py [tag]        # tag 默认 R1.4.1

流程：
    1. 把根目录的 moink_<tag>_app.bin / moink_<tag>_merged.bin 复制到 flash_kit/
    2. 把整个 flash_kit/ 打包成 MoInk-FlashKit-<tag>.zip

设计要点：
    * zip 条目强制 UTF-8 标志位（bit 11），Windows 资源管理器解压中文文件名不乱
    * 只打包文件，不递归子目录、不含 __pycache__，保持刷机包干净
"""
import os
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KIT = os.path.join(ROOT, "flash_kit")


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "R1.4.1"
    app = os.path.join(ROOT, "moink_%s_app.bin" % tag)
    merged = os.path.join(ROOT, "moink_%s_merged.bin" % tag)

    for p in (app, merged):
        if not os.path.isfile(p):
            print("!! 缺少编译产物：%s" % p)
            print("   请先运行 python tools/package_bins.py %s" % tag)
            return 1

    # 1. 固件装入 flash_kit/
    for p in (app, merged):
        dst = os.path.join(KIT, os.path.basename(p))
        shutil.copyfile(p, dst)
        print("装入 flash_kit/: %s (%d B)" % (os.path.basename(dst), os.path.getsize(dst)))

    # 2. 打包 zip
    out = os.path.join(ROOT, "MoInk-FlashKit-%s.zip" % tag)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(os.listdir(KIT)):
            path = os.path.join(KIT, name)
            if not os.path.isfile(path):
                continue
            # 跳过 Python 缓存与临时文件
            if name.startswith("__pycache__") or name.endswith((".pyc", ".tmp")):
                continue
            zi = zipfile.ZipInfo("flash_kit/" + name)
            zi.flag_bits |= 0x800          # UTF-8 文件名标志，Windows 解压不乱
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = (0o644 & 0xFFFF) << 16
            with open(path, "rb") as fp, zf.open(zi, "w") as zout:
                shutil.copyfileobj(fp, zout)
            print("  打包: flash_kit/%s" % name)

    print("wrote %s (%d B)" % (out, os.path.getsize(out)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
