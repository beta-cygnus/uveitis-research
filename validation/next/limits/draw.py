"""Render the current scheduling graph and its three independent external gates."""
from html import escape
from collections import Counter
from schedule import STAGES, graph
from contrast import ROOT, read, need
import sys

LABEL = {
"01":("Set decision","criteria"),
"02":("Check Shayan","records"),
"03":("Find measured","gain"),
"04":("Check trough","movement"),
"05":("Review outside","evidence"),
"06":("Check published","means"),
"07":("Test repeated","recordings"),
"08":("Simulate gain","changes"),
"09":("Verify the","calculations"),
"10":("Evaluate the","Bristol use case"),
"11":("Time parallel","execution"),
"12":("Verify public","downloads"),
"13":("Test both waves","together"),
"14":("Compare Bristol","scan positions"),
"15":("Build the local","ERG calculator"),
"16":("Test all control","assignments"),
"17":("Recheck access","and new data"),
"18":("Test a Bristol","ERG example"),
"19":("Check signs and","edge cases")
}
STYLES={
 "done":("#e5f4ef","#badad2","#155c55","DONE"),
 "active":("#e0edff","#86b2e4","#144e95","ACTIVE"),
 "planned":("#f4f6f8","#cbd6df","#476272","PLANNED")
}
INK="#173246"
def render():
    d=graph()
    sr={r["id"]:r for r in read(ROOT/"tasks.csv")}
    c=Counter(sr[k]["status"] for k in d)
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1680" height="1050" viewBox="0 0 1680 1050" role="img" aria-labelledby="title desc">',
         '<title id="title">Bristol research task graph</title>',
         '<desc id="desc">Nineteen tasks, four available slots, seven equal-duration stages. Arrows show one longest path. Each card lists every immediate prerequisite. Three external tests remain open.</desc>',
         '<rect width="1680" height="1050" fill="#ffffff"/>']
    def rect(x,y,w,h,fill,line="none",r=12):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{line}" stroke-width="1.5"/>')
    def txt(x,y,t,size=20,color=INK,weight=500,anchor="start",letter=0):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" font-family="Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{weight}" letter-spacing="{letter}">{escape(t)}</text>')
    rect(0,0,1680,171,"#102f43",r=0)
    txt(40,39,"PRECLINICAL UVEITIS    /    BRISTOL    /    30 DEC 2026",18,"#a6e2d9",650,letter=1)
    txt(38,100,"Same-eye research plan",47,"white",680)
    txt(41,142,"Four slots reach the seven-stage minimum if tasks take equal time. Arrows mark one longest path.",22,"#cde1e7")
    for i,(key,title,color) in enumerate([("done","COMPLETE","#9aeadb"),("active","ACTIVE","#abd5ff"),("planned","PLANNED","#dfebf0")]):
        x=1278+i*147
        txt(x,81,str(c[key]),45,color,700,"middle")
        txt(x,110,title,16,color,600,"middle",1)
    xpos=lambda i:34+i*234
    ypos=lambda i:237+i*142
    for i,stage in enumerate(STAGES):
        x=xpos(i)
        txt(x+1,211,"STAGE "+str(i+1),17,"#577180",700,letter=1)
        for row,n in enumerate(stage.split()):
            k="U"+n
            y=ypos(row)
            item=sr[k]
            fill,line,accent,status=STYLES[item["status"]]
            svg.append(f'<g data-task="{k}" data-state="{item["status"]}">')
            rect(x,y,208,128,fill,line)
            txt(x+14,y+25,k,17,accent,720)
            txt(x+194,y+25,status,14,accent,670,"end",0.6)
            for j,v in enumerate(LABEL[n]):
                txt(x+14,y+54+24*j,v,20,INK,640)
            parents=item["requires"].split()
            subs=[p[1:] if p.startswith("U") else p for p in parents]
            pieces=[subs[:4],subs[4:]] if len(parents)>5 else [subs]
            for a,part in enumerate(pieces):
                txt(x+14,y+(100 if len(pieces)>1 else 110)+18*a,("After " if a==0 else "         ")+" · ".join(part),15,"#425f70",500)
            svg.append("</g>")
            if i and row==0:
                prev="U"+STAGES[i-1].split()[0]
                need(prev in d[k],"Invalid path")
                svg.append(f'<g data-from="{prev}" data-to="{k}"><path d="M{x-25} {y+62}h20m-7 -6l7 6 -7 6" stroke="#11786f" stroke-width="3" fill="none" stroke-linejoin="round"/></g>')
    rect(980,674,666,116,"#f1f6f7")
    txt(1001,708,"How to read the graph",21,INK,650)
    txt(1001,740,"Each card lists its direct prerequisites by number.",19)
    txt(1001,768,"K09 is the prior release. Stage lengths are illustrative.",19)
    txt(36,852,"External evidence still needed",28,INK,680)
    for i,(key,name,detail) in enumerate([("Q1","Inflammation and injury","Separate grades in the same eye at two visits."),("Q2","Comparable visibility","Masked field readability at both visits."),("Q3","Retinal function","Accepted absolute ERGs linked to those eyes.")]):
        need(sr[key]["status"]=="external","Update external status")
        x=34+i*544
        rect(x,881,524,126,"#fff7e9","#e9d7b5")
        txt(x+18,909,key+"    /    OPEN",15,"#845011",730,letter=1)
        txt(x+18,947,name,23,INK,660)
        txt(x+18,979,detail,19)
    return "\n".join(svg+["</svg>",""])


if __name__=="__main__":
    output=ROOT/"Limits.svg"
    data=render()
    if "--write" in sys.argv:
        output.write_text(data,encoding="utf8",newline="\n")
    need(data==output.read_text(encoding="utf8"),"Refresh graph")
    print("PASS 19 scheduled tasks and 3 external questions")
