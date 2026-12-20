import subprocess
repo = r"F:\WhaleGirlPet\build\route_b\patch270"
# commit v263 is HEAD; working tree has updated v270
out = subprocess.check_output(["git","-C",repo,"diff","HEAD","--","hosts/win-shell/main.cpp"])
open(r"F:\WhaleGirlPet\docs\patches\v270-shell-head-click-fallback.patch","wb").write(out)
base = subprocess.check_output(["git","-C",repo,"rev-list","--max-parents=0","HEAD"], text=True).strip()
out2 = subprocess.check_output(["git","-C",repo,"diff",base,"--","hosts/win-shell/main.cpp"])
open(r"F:\WhaleGirlPet\docs\patches\whale3d-shell-v248-v270-cumulative.patch","wb").write(out2)
print("rewritten patch", len(out), "cum", len(out2))
