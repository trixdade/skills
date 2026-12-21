// A 540 × 960 stage, painted at 2x. Only the lower right has a control rail.
const C='#16141b',L='#dcff3a',P='#bcabff',R='#ff572d',W='#fff9eb',B='#3227bd',G='#15392c',T='#8cfaff'
const tau=2*Math.PI,clamp=x=>Math.max(0,Math.min(x,1)),ease=x=>1-(1-clamp(x))**4,zo=x=>.5-.5*Math.cos(Math.PI*clamp(x)),sin=Math.sin
const progress=x=>ease((u-x)/.75),pad=x=>String(x).padStart(2,'0')
const count=n=>Math.round(n*ease(u/1.5)),dec=n=>Number(n.toFixed(2)).toString().replace('.',D.lang==='en'?'.':',')
const uppercase=s=>String(s).toUpperCase()
let idx=0,u=0
function box(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function bg(c){box(0,0,540,960,c)}
function frame(x,y,a,s,fn){g.save();g.translate(x,y);g.rotate(a);g.scale(s,s);fn();g.restore()}
function circle(x,y,r,c){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,tau);g.fill()}
function line(x,y,X,Y,c,w=1){g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke()}
function grad(y1,y2,c='#000000b5'){let h=g.createLinearGradient(0,y1,0,y2);h.addColorStop(0,'transparent');h.addColorStop(1,c);box(0,Math.min(y1,y2),540,Math.abs(y2-y1),h)}
function ink(text,x,y,w,h,color=C,font='Unbounded',weight=900,align='left',stretch=true){
 text=String(text);if(w<=0||h<=0)return
 g.save();g.font=weight+' 100px '+font;g.textBaseline='alphabetic';g.textAlign='left';g.fillStyle=color
 const m=g.measureText(text), width=m.actualBoundingBoxLeft+m.actualBoundingBoxRight,height=m.actualBoundingBoxAscent+m.actualBoundingBoxDescent
 let sy=h/height,sx=w/width;if(!stretch){sy=sx=Math.min(sx,sy)}
 g.translate(x+(align=='right'?1:align=='center'?.5:0)*(w-sx*width),y+(h-height*sy)/2);g.scale(sx,sy);g.fillText(text,m.actualBoundingBoxLeft,m.actualBoundingBoxAscent);g.restore()
}
function txt(s,x,y,w,sz,color=C,weight=550,align='left',font='GolosText'){
 g.save();g.font=weight+' '+sz+'px '+font;g.textBaseline='middle';g.textAlign=align;g.fillStyle=color;g.fillText(s,x,y,w);g.restore()
}
function num(n,x,y,w,h,col){ink(n,x,y,w,h,col,'Oswald',700)}
function caps(s,x,y,w,sz,col=C,a='left'){txt(s,x,y,w,sz,col,750,a,'Unbounded')}
function badge(x,y,w,h,text,fill,fg,a=0,sz=15){
 frame(x,y,a,1,()=>{g.beginPath();g.roundRect(-w/2,-h/2,w,h,h/2);g.fillStyle=fill;g.fill();caps(text,0,1,w-30,sz,fg,'center')})
}
function star(x,y,r,col,t,spikes=14){frame(x,y,t,1,()=>{g.fillStyle=col;g.beginPath();for(let j=0;j<2*spikes;j++){let R1=j%2?r*.76:r;g.lineTo(R1*Math.cos(j*Math.PI/spikes),R1*sin(j*Math.PI/spikes))}g.closePath();g.fill()})}
function bolt(x,y,col,scale=1){frame(x,y,0,scale,()=>{for(let j=0;j<3;j++){g.beginPath();let a=j*10;g.moveTo(a,10);g.lineTo(a+9,-10);g.lineTo(a+16,-10);g.lineTo(a+7,10);g.fillStyle=col;g.fill()}})}
function rings(x,y,w,h,a,co,n=15,wd=3){frame(x,y,a,1,()=>{for(let j=0;j<n;j++){let j1=j+((u*.52)%1);g.beginPath();g.ellipse(0,0,w*(.16+j1/n),h*(.16+j1/n),0,0,tau);g.strokeStyle=co;g.lineWidth=wd;g.stroke()}})}
function bands(y,h,fg,bgc,a=0){frame(270,y,a,1,()=>{let q=h/2;box(-420,-q,840,2*q,bgc);for(let j=-20;j<20;j++)for(let i=0;i<2;i++)if((i+j)%2==0)box(j*q+((u*q*1.5)%(q*2)),(i-1)*q,q+.25,q+.25,fg)})}
function wave(y,w,col,speed=1){g.beginPath();g.moveTo(-10,y);for(let x=-10;x<=550;x+=2)g.lineTo(x,y+sin(x/36+u*speed)*12+sin(x/89-u)*8);g.lineWidth=w;g.strokeStyle=col;g.stroke()}
const heading=(label,col=C)=>{
 bolt(37,72,col,.79)
 caps(label.toUpperCase(),76,73,336,13.5,col)
 caps(pad(idx+1)+' / '+pad(D.scenes.length),502,73,76,13.5,col,'right')
}
function shadeBelow(y,fadeEnd,col){
 const fade=g.createLinearGradient(0,y,0,fadeEnd)
 fade.addColorStop(0,'transparent');fade.addColorStop(1,col)
 box(0,y,540,960-y,fade)
}
function checkers(y,col,fill,sz=23,slope=-.05){
 frame(270,y,slope,1,()=>{
  box(-345,-sz,690,sz*2,fill)
  for(let j=-30;j<30;j++)for(let i=0;i<2;i++)if((i+j)%2==0)
   box(sz*j+(u*14)%(sz*2),(i-1)*sz,sz+.4,sz+.2,col)
 })
}
function trackLines(x,y,col,slant,spacing=21,n=9){
 frame(x,y,slant,1,()=>{for(let i=0;i<n;i++){
  const v=i*spacing
  g.beginPath();g.moveTo(-430,v-10)
  g.bezierCurveTo(-50,v-138+10*sin(u),8,v+94,396,v-28)
  g.strokeStyle=col;g.lineWidth=3;g.stroke()
 }})
}
function keepsake(id,x,y,w,h,ang,delay,date,what,fl,py,below=false){
 const q=progress(delay);if(!q)return
 frame(x,y+2*sin(u+delay*7),ang+.01*sin(u+delay),.76+.24*q,()=>{
  g.save();g.shadowColor='#0004';g.shadowOffsetY=6;g.shadowBlur=18
  box(-w/2-6,-h/2-(below?6:32),w+12,h+38,fl);g.restore()
  pic(id,-w/2,-h/2,w,h,.5,py,1.01+u*.005,below?2:ang<0?0:1)
  caps(what,-w/2,below?h/2+16:-h/2-15,ang>0?w-6:w,14,C)
  box(-w/2,-h/2,61,26,C);caps(date,-w/2+30.5,-h/2+13,54,13.2,fl,'center')
 })
}

function poster(style){
 const a=u*.55
 const palettes=[['#142a47',R,T],['#27187c',P,L],['#09616e',T,W],['#092b55','#268ff5',L]]
 const [base,mid,top]=palettes[style%4]
 bg(base)
 if(style===0){
  circle(350,368,209,R)
  for(let j=0;j<13;j++){
   let y=388+j*34
   g.fillStyle=j===0?T:j%2?base:'#186069';g.beginPath();g.moveTo(-8,950)
   for(let x=-8;x<557;x+=6)g.lineTo(x,y+73*sin(x/105+j*.05)-68*Math.abs(sin(x/89+.5+j*.01))+16*sin(x/34+j/4))
   g.lineTo(555,965);g.fill()
  }
 }else if(style===1){
  frame(250,515,-.92,1,()=>{
   for(let j=0;j<14;j++){g.beginPath();g.roundRect(-580+j*26,-365+j*26,1160-j*52,730-j*52,365-j*26);g.strokeStyle=j===3?top:mid;g.lineWidth=j===3?20:4;g.stroke()}
   circle(163+105*sin(a),-286,18,C)
   circle(-188+116*sin(a+.7),-180,12,T)
  })
 }else{
  circle(353,style===3?477:416,style===3?129:143,style===2?R:top)
  for(let i=0;i<25;i++){
   let y=439+i*22
   g.beginPath();g.moveTo(-9,995)
   for(let x=-9;x<560;x+=7)g.lineTo(x,y+27*sin(x/72+i*.1-a)+20*sin(x/131+i*.21+a))
   g.lineTo(556,995);g.fillStyle=i===0?base:i%2?base:mid;g.fill()
  }
 }
}
function pic(id,x,y,w,h,px,py,z=1,style=1){
 const im=images[id]
 if(!im){
  g.save();g.beginPath();g.rect(x,y,w,h);g.clip()
  const f=Math.max(w/540,h/960)
  g.translate(x+(w-540*f)/2,y+(h-960*f)/2);g.scale(f,f)
  poster(style)
  g.restore();return
 }
 const f=Math.max(w/im.width,h/im.height)*z,sw=w/f,sh=h/f
 const src=D.images[id]
 g.drawImage(im,(im.width-sw)*(src.x??px),(im.height-sh)*(src.y??py),sw,sh,x,y,w,h)
}
function ball(x,y,r,t){
 frame(x,y,t,1,()=>{
  circle(0,0,r,L)
  g.beginPath();g.arc(0,0,r,0,tau);g.clip()
  for(let sign of [-1,1]){
   g.beginPath();g.ellipse(0,sign*r*1.05,r*1.08,r*.74,0,0,tau);g.lineWidth=3;g.strokeStyle=C;g.stroke()
  }
 })
}
function cover(s){
 pic(s.image,0,0,540,960,.5,.44,1.01+.009*u,1)
 grad(387,0,'#11101bec');shadeBelow(557,950,'#09061ceb')
 bolt(37,72,L,.89);caps(uppercase(s.label),81,73,221,17,W);caps(s.period,502,73,192,16,W,'right')
 frame(271,232,-.062+.004*sin(u),1,()=>{
  ink('SPORT',-227-7*(1-progress(0)),-94,456,99,L)
  ink('WRAPPED',-228+5*(1-progress(.04)),16,455,82,W)
 })
 star(417,576,54,R,u*.45)
 frame(417,576,.16,1,()=>bolt(-27,0,C,1.58))
 frame(239,709,-.06,1,()=>{
  for(let k=3;k>=0;k--)ink(D.year,-199+k*1.6,-76+7*k,397,134,k==0?L:k%2?C:R)
 })
}
function calendar(s){
 bg(L)
 g.save();g.beginPath();g.rect(0,91,540,303);g.clip();rings(522,220,237,136,-.83,'#829b0c',15,3.5);g.restore()
 heading(s.label)
 num(count(s.value),36,130,s.value>9?421:219,249,C)
 ink(uppercase(s.unit),37,403,228,76,C)
 badge(367,435,158,56,uppercase(s.tag),R,C,-.103,16)
 txt(s.note,38,518,407,22,C,640)
 const mx=Math.max(1,...s.months)
 s.months.forEach((m,j)=>{
  const x=38+j*34.45,h=m/mx*164*progress(.38+.063*j)
  box(x,730-h,28.3,h,j===s.highlight?R:C)
  txt(m,x+14.2,714-h,28.2,18,C,730,'center')
  txt((s.labels||'ЯФМАМИИАСОНД')[j],x+14.2,751,28.2,16,C,670,'center')
 })
 line(38,772,445,772,C,1.4);caps(s.period,38,793,310,14);bolt(414,792,C,.85)
 trackLines(254,925,'#adca1b',-.23,13,14)
}
function rank(s){
 bg(C);rings(418,74,321,76,.7,'#5a4b93',16,2.9);heading(s.label,P)
 ink(s.title[0],37,129,266,62,W);ink(s.title[1],37,205,466,75,L)
 const step=410/s.rows.length,h=step-8
 s.rows.forEach(([name,n],i)=>{
  const t=progress(.12+i*.18),col=[L,P,W,R,T][i%5],y=308+i*step
  if(!t)return
  g.save()
  g.beginPath();g.rect(0,y,540*t,h);g.clip()
  box(0,y,540,h,col)
  txt(pad(i+1),39,y+h/2,35,21,C,730)
  caps(uppercase(name),89,y+h/2+1,n>99?226:257,28,C)
  const ht=Math.min(h-20,71)
  ink(n,318,y+(h-ht)/2,125,ht,C,'Oswald',700,'right',false)
  g.restore()
 })
 txt(s.lines[0],38,751,405,22,W,590)
 txt(s.lines[1],38,786,405,22,W,590)
 rings(310,1020,341,123,-.22,'#493f83',16,3)
}
function album(s){
 bg(P);rings(380,540,375,206,-.9,'#5846bc',21,3.7);heading(s.label)
 ink(s.title[0],37,129,466,72,C);ink(s.title[1],37,215,358,65,C)
 star(456,246,44,L,u*.4)
 const pose=[[165,490,222,291,-.108,.04],[373,504,212,292,.129,.43],[226,664,283,200,-.06,.83]]
 s.cards.forEach(([stamp,label,id],j)=>keepsake(id,...pose[j],stamp,uppercase(label),j===1?L:W,.5,j===2))
}
function surf(s){
 pic(s.image,0,0,540,960,.441,.5,1+.008*u,3)
 grad(409,0,'#001944c4');shadeBelow(487,805,'#05223ff2');heading(s.label,W)
 num(count(s.value),36,128,203,163,L);ink(uppercase(s.unit),256,206,247,84,W)
 g.save();g.shadowColor='#071934';g.shadowBlur=8;txt(s.note,38,325,456,23,W,640);g.restore()
 caps(uppercase(s.lines[0]),37,617,409,26,L)
 txt(s.lines[1],38,658,405,24,W,610)
 line(38,689,445,689,W,1.25)
 s.details.forEach(([n,k],i)=>{
  ink(n,37+232*i,711,i?157:180,47,W,'Unbounded',900,'left',false)
  txt(k,38+232*i,788,i?176:204,19,W)
 })
 for(let j=0;j<5;j++)wave(850+j*16,3,j===0?L:W,1.65)
}
function combo(s){
 bg(R);heading(s.label)
 ink(s.title[0],37,129,351,73,C);ink(s.title[1],37,215,466,66,C)
 const h=426/s.rows.length
 s.rows.forEach(([name,info],j)=>{
  const t=progress(.2+j*.46);if(!t)return
  frame(262,314+h*(j+.5),(j%2?.042:-.042)+.008*sin(u+j),1,()=>{
   const rh=h/2-11
   g.save();g.beginPath();g.rect(j==1?308-625*t:-310,-rh,625*t,2*rh);g.clip()
   box(-310,-rh,625,2*rh,[L,P,W][j]);circle(-170,0,45,C)
   frame(-170,0,0,.89,()=>{
    if(!j){g.beginPath();g.ellipse(0,0,43,12,-.79,0,tau);g.fillStyle=L;g.fill();line(-34,31,31,-34,C,2.3)}
    if(j==1)star(0,0,36,L,u*.59,9)
    if(j==2)bolt(-31,0,W,1.76)
   })
   caps(uppercase(name),-103,-17,282,36,C)
   txt(info,-102,26,281,26,C,630)
   g.restore()
  })
 })
 txt(s.note,37,783,408,23,C,680)
 checkers(903,C,R,28,-.095)
}
function spot(s){
 pic(s.image,0,0,540,960,.51,.4,1+.006*u,1);grad(518,0,'#092619ef');shadeBelow(527,846,'#071b14eb');heading(s.label,W)
 ink(uppercase(s.title),37,134,462,81,W)
 num(count(s.value),37,241,s.value<10?150:277,205,L)
 ink(uppercase(s.unit),37,474,408,65,L)
 line(37,652,503,652,W,1.4)
 txt(s.lines[0],38,701,405,26,W,670)
 txt(s.lines[1],38,756,405,24,W,600)
}

function strength(s){
 bg(P);heading(s.label)
 frame(270,183,-.05,1,()=>{
  box(-300,-55,600,110,C)
  ink(uppercase(s.date),-230,-34,460,68,L)
 })
 txt(s.note,270,289,463,27,C,670,'center')
 frame(201,460,-.035,.84+.16*progress(.08),()=>{
  for(let j=3;j>=0;j--)num(s.value,-159+j*2,-134+j*5,305,262,j===0?C:j===2?P:W)
 })
 star(432,437,70,R,u*.35,16)
 frame(432,437,-.14+.12*sin(2*u),1,()=>bolt(-36,0,C,2.02))
 ink(uppercase(s.unit),37,632,410,104,C)
 frame(270,845+12*sin(u*3.14),-.069+.046*sin(u*3.14),1,()=>{
  box(-304,-11,608,22,C)
  for(let sign of [-1,1])frame(0,0,sign==1?0:Math.PI,1,()=>{
   for(let k=0;k<3;k++){
    let h=166-k*35;box(114+49*k,-h/2,46,h,C);box(119+49*k,-h/2+5,30,h-10,k==1?L:W)
   }
  })
  for(let j=0;j<13;j++)line(-98+j*15,9,-85+j*15,-9,P,2)
 })
}
function streak(s){
 bg(C);heading(s.label,L)
 g.save();g.beginPath();g.rect(0,94,540,508);g.clip()
 for(let i=0;i<19;i++){
  let y=110+i*26;g.beginPath();g.moveTo(-15,y)
  g.bezierCurveTo(193,y-101+28*sin(u),326,y+185,560,y-50);g.strokeStyle=i%3==1?P:'#584496';g.lineWidth=5;g.stroke()
 }
 g.restore()
 frame(249,332,-.088,1,()=>{
  const n=count(s.value)
  for(let j=2;j>=0;j--)num(n,-167+5*j,-183+6*j,343,330,j==0?L:C)
  box(-279,163,626,88,L);ink(uppercase(s.unit),-223,182,398,49,C)
 })
 caps(uppercase(s.dates),38,632,408,26,W)
 txt(s.lines[0],38,690,406,24,W,580)
 txt(s.lines[1],38,735,406,23,W,550)
 const dots=Math.min(15,s.value)
 for(let j=0;j<dots;j++)circle(49+j*386/Math.max(dots-1,1),791,11,j<Math.floor(u*7)?j===dots-1?R:L:'#5c5866')
}
function distance(s){
 bg(R);heading(s.label)
 bands(258,83,C,W,-.22)
 frame(270,272,-.069,1,()=>{
  const n=dec(s.value*ease(u/1.55))
  for(let j=3;j>=0;j--)num(n,-222+2*j,-132+5*j,438,258,j===0?W:C)
 })
 ink(uppercase(s.unit),37,441,409,52,C)
 badge(356,530,180,39,uppercase(s.tag),C,L,-.065,15)
 txt(s.lines[0],37,583,409,24,C,690)
 txt(s.lines[1],37,616,409,24,C,690)
 const peak=Math.max(...s.rows.map(row=>row[1]))
 s.rows.forEach(([label,km],i)=>{
  const [fill,fg]=i?[L,C]:[C,W]
  const y=650+i*84,w=470*km/Math.max(.001,peak),p=ease((u-.4-i*.45)/1.15)
  box(30,y,470,68,'#ff724b')
  g.save();g.beginPath();g.rect(30,y,470*p,68);g.clip()
  box(30,y,470,68,fill);box(30,y+64,w,4,i?C:W)
  caps(uppercase(label),46,y+35,219,18,fg)
  caps(dec(km)+' '+(s.suffix||'км'),442,y+35,148,25,fg,'right')
  g.restore()
 })
}

function records(s){
 bg(C);pic(s.image,0,0,540,482,.5,.39,1+.007*u,2);grad(190,0,'#100d1ce3');grad(372,484,C)
 heading(s.label,W)
 frame(266,413,-.046,1,()=>{
  box(-315,-45,660,90,L);ink(uppercase(s.title),-227,-27,451,54,C)
 })
 s.rows.forEach(([name,info,score],i)=>{
  let y=532+i*117,c=[P,W,L][i]
  frame(74,y,-.08,.77+.23*progress(i*.3),()=>{
   circle(0,0,34,c);ink(i+1,-17,-20,34,40,C,'Oswald',700,'center',false)
  })
  caps(uppercase(name),125,y-19,144,14,c);txt(info,124,y+15,143,21,W,690)
  ink(score,270,y-23,175,46,c,'Oswald',700,'right',false)
  if(i!=2)line(37,y+57,497,y+57,'#514e59')
 })
 checkers(916,L,C,22,-.055)
}
function hike(s){
 pic(s.image,0,0,540,960,.5,.62,1.01+.008*u,0)
 grad(525,0,'#10102791');shadeBelow(579,862,'#111022d1');heading(s.label,W)
 ink(uppercase(s.title),37,131,466,58,W)
 num(dec(s.value*ease(u/1.68)),37,222,366,151,L)
 caps(uppercase(s.unit),425,351,77,31,L)
 for(let j=0;j<3;j++){
  g.beginPath();g.moveTo(-5,670+j*11)
  g.bezierCurveTo(106,557+j*11+10*sin(u),96,545+j*11,240,520+j*11)
  g.bezierCurveTo(279,513+j*11,322,486+j*11,344,457+j*11);g.strokeStyle=L;g.lineWidth=2.7;g.stroke()
 }
 caps(uppercase(s.note),38,685,344,20,W)
 ink(uppercase(s.stat),37,718,304,79,W)
}
function week(s){
 bg(B);heading(s.label,W)
 num(count(s.value),37,127,268,202,L)
 ink(uppercase(s.unit),324,272,173,56,W)
 ink(uppercase(s.title),37,371,460,62,W)
 txt(s.note,37,485,406,22,W,640)
 const mx=Math.max(1,...s.counts)
 s.counts.forEach((n,i)=>{
  const x=37+59*i,h=n/mx*171*progress(.15+i*.11),c=i===s.highlight?L:P
  box(x,746-h,49,h,c)
  txt(n,x+24,725-h,49,21,W,700,'center')
  caps((s.labels||['ПН','ВТ','СР','ЧТ','ПТ','СБ','ВС'])[i],x+24,777,48,17,c,'center')
 })
 trackLines(263,902,'#6859f0',-.095,17,14)
}
function recap(s){
 bg(L);heading(s.label)
 ink('SPORT',37,129,463,72,C)
 ink('WRAPPED',37,212,465,64,C)
 frame(265,409,-.051,1,()=>{
  box(-310,-96,620,192,C)
  for(let j=0;j<3;j++)pic(s.images[j],-277+j*187,-90,182,180,.5,.5,1.01+.005*u,[1,3,0][j])
 })
 frame(403,306,-.122+.016*sin(u),1,()=>{box(-97,-30,194,60,R);ink(D.year,-76,-20,152,40,C)})
 const step=290/s.rows.length
 s.rows.forEach(([title,val],j)=>{
  let y=520+(j+.5)*step,p=progress(.05+j*.09)
  txt(title,38,y,198,s.rows.length>4?22:24,C,610)
  if(p)frame(445,y,0,.52+.48*p,()=>caps(val+'',0,0,195,27,C,'right'))
  if(j+1<s.rows.length)line(37,y+step*.5,502,y+step*.5,C,1.3)
 })
 bands(900,55,C,L,-.053)
}
const layouts={cover,calendar,rank,album,surf,combo,spot,strength,streak,distance,records,hike,week,recap}
function paint(n){
 idx=0
 while(idx<D.scenes.length-1 && n>=D.frames[idx+1])idx++
 const left=D.frames[idx],right=D.frames[idx+1],d=right-left
 u=(n-left)/d*6
 const scene=D.scenes[idx]
 g.setTransform(cv.width/540,0,0,cv.height/960,0,0)
 g.save()
 if(!Object.hasOwn(layouts,scene.kind))throw Error('Unknown layout '+scene.kind)
 layouts[scene.kind](scene)
 if(D.disclosure){
   frame(341,102,0,1,()=>{
    box(-92,-12,184,24,C)
    caps(uppercase(D.disclosure),0,0,173,12,L,'center')
   })
 }
 g.restore()
 if(idx+1<D.scenes.length&&right-n<=10){
  const k=zo(1-(right-n)/10)
  frame(270,1150-1360*k,-.26,1,()=>{
   box(-800,0,1600,1300,[L,P,R,T][idx%4])
   for(let j=0;j<3;j++)box(-800,62+j*24,1600,10,C)
   box(-800,182,1600,1150,C)
  })
 }
}
