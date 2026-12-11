"""使用汇总 JSON 重绘五幅论文图。"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

D = Path(__file__).resolve().parent
OUT = D / "figures"
OUT.mkdir(exist_ok=True)
groups = json.loads((D/"summary.json").read_text("utf8"))["groups"]
plt.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Microsoft YaHei","Noto Sans CJK SC","SimHei","DejaVu Sans"],
                     "font.size":10,"axes.spines.top":False,"axes.spines.right":False,"axes.unicode_minus":False,
                     "savefig.facecolor":"white"})
labels = ["A  人工","B  单轮","C  多轮"]
colors = ["#a1a9ad","#416e91","#147961"]


def bars(ax, key, unit, percent=False):
    values = [groups[g][key]*(100 if percent else 1) for g in "BC"]
    ax.bar([1,2],values,color=colors[1:],width=.54)
    ax.set_xticks(range(3), labels)
    ax.set_xlim(-.55,2.55)
    top = 105 if percent else max(1,max(values))*1.25
    ax.set_ylim(0,top)
    ax.set_axisbelow(True)
    ax.grid(axis="y",alpha=.18)
    ax.set_ylabel(unit)
    ax.text(0, top*.045,"未测量",ha="center",color="#676e72")
    for x,v in enumerate(values,1):
        fmt = f"{v:.2f}" if key.endswith("seconds") else f"{v:g}"
        ax.text(x,v+top*.025,fmt+("%" if percent else ""),ha="center",fontweight="bold")


def finish(fig, title, note, filename):
    fig.suptitle(title,x=.07,ha="left",fontsize=15,fontweight="bold",color="#182f3b")
    fig.subplots_adjust(top=.80,bottom=.23,left=.12,right=.95,wspace=.42)
    fig.text(.07,.04,note,fontsize=9,color="#44555d")
    fig.savefig(OUT/filename,dpi=180)
    plt.close(fig)


for key,unit,title,note,name,pct in [
    ("detection_rate","检出率（%）","同一组五个植入缺陷的检出率","每个缺陷最多计一次；A 组没有人工实验记录。","01-detection.png",True),
    ("cases","用例数（项）","最终测试套件的用例数","按最后一轮累计计划计数；保留的历史用例只计一次。","02-cases.png",False)]:
    fig,ax=plt.subplots(figsize=(6.8,3.55))
    bars(ax,key,unit,pct)
    finish(fig,title,note,name)
fig,axes=plt.subplots(1,2,figsize=(8,3.85))
for ax,key,title in zip(axes,["pytest_seconds","elapsed_seconds"],["被测副本 Pytest 累计","整次实验墙钟时间"]):
    bars(ax,key,"秒")
    ax.set_title(title,fontsize=11)
finish(fig,"执行时间的两个口径","左右图各用独立秒轴；右图含模型等待、WASI 启动和独立评分。","03-time.png")
rows=groups["C"]["rounds"]
fig,ax=plt.subplots(figsize=(6.8,3.55))
x=[r["round"] for r in rows]
y=[len(r["found"]) for r in rows]
ax.plot(x,y,marker="o",color=colors[2],lw=2.5)
for a,b in zip(x,y):
    ax.annotate(f"{b}/5",(a,b),xytext=(0,9),textcoords="offset points",ha="center")
ax.set(xlim=(.8,3.2),ylim=(-.2,5.3),xticks=x,xticklabels=["第1轮","第2轮","第3轮"],ylabel="累计确认缺陷（个）")
ax.yaxis.set_major_locator(MaxNLocator(integer=True))
ax.grid(axis="y",alpha=.18)
finish(fig,"C 组的缺陷首次检出轮次","按对照实验回溯见证用例；同一缺陷的后续见证不再增加计数。","04-iterations.png")
fig,ax=plt.subplots(figsize=(7.4,3.9))
for i,g in enumerate("ABC"):
    if g=="A":
        ax.text(.3,i,"未测量",va="center",color="#676e72")
        continue
    row=groups[g]
    start=0
    for count,col,label in [(row["witness_tests"],"#147961","有效且见证缺陷"),
                            (row["valid"]-row["witness_tests"],"#83aec4","有效、无见证"),
                            (row["wrong"],"#c68b55","参考版失败")]:
        ax.barh(i,count,left=start,color=col,height=.48,label=label if g=="B" else None)
        if count: ax.text(start+count/2,i,str(count),ha="center",va="center",color="black")
        start+=count
ax.set_yticks(range(3),labels)
ax.invert_yaxis()
ax.set_xlabel("最终套件（项）")
ax.legend(loc="lower center",bbox_to_anchor=(.5,1.0),ncol=3,frameon=False,fontsize=9)
finish(fig,"正确参考版本上的测试有效性","“有效”指预期与参考实现一致；“见证”还需在相应缺陷版本失败。","05-validity.png")
