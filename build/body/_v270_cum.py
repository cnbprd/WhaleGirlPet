import subprocess, os
repo = r"F:\WhaleGirlPet\build\route_b\patch270"
base = subprocess.check_output(["git","-C",repo,"rev-list","--max-parents=0","HEAD"], text=True).strip()
out = subprocess.check_output(["git","-C",repo,"diff",base,"--","hosts/win-shell/main.cpp"])
dst = r"F:\WhaleGirlPet\docs\patches\whale3d-shell-v248-v270-cumulative.patch"
open(dst,"wb").write(out)
print("written", len(out), dst)
