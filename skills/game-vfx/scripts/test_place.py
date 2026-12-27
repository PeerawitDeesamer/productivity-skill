# python3 test_place.py out.rbxlx Name=file.luau ... : throwaway place, each file a ModuleScript in ReplicatedStorage
import sys
from xml.sax.saxutils import escape
out,*mods=sys.argv[1:]; n=0
def item(c,name,props="",kids=""):
    global n; n+=1
    return f'<Item class="{c}" referent="R{n}"><Properties><string name="Name">{name}</string>{props}</Properties>{kids}</Item>'
ms="".join(item("ModuleScript",a.split("=",1)[0],f'<ProtectedString name="Source">{escape(open(a.split("=",1)[1]).read())}</ProtectedString>') for a in mods)
cf="".join(f"<{k}>{v}</{k}>" for k,v in dict(X=0,Y=-8,Z=0,R00=1,R01=0,R02=0,R10=0,R11=1,R12=0,R20=0,R21=0,R22=1).items())
base=item("Part","Baseplate",f'<bool name="Anchored">true</bool><CoordinateFrame name="CFrame">{cf}</CoordinateFrame><Vector3 name="size"><X>1024</X><Y>16</Y><Z>1024</Z></Vector3><Color3uint8 name="Color3uint8">4283585106</Color3uint8>')
open(out,"w").write('<roblox version="4">'+item("Workspace","Workspace",kids=base)+item("ReplicatedStorage","ReplicatedStorage",kids=ms)+item("Lighting","Lighting",'<string name="TimeOfDay">17:40:00</string>')+'</roblox>')
print(out,len(mods))
