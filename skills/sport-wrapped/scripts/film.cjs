'use strict'
const fs=require('node:fs'), os=require('node:os'), path=require('node:path'),{pathToFileURL}=require('node:url')
const {spawn,spawnSync}=require('node:child_process'),{once}=require('node:events')
const [folder,mode]=process.argv.slice(2)
const loc=name=>path.resolve(folder,name)
function start(){
 let pw
 try{ pw=require(require.resolve('playwright',{paths:[__dirname,process.cwd(),path.resolve(folder)]})) }
 catch(e){throw Error('Playwright missing. Run npm install --no-save playwright in the working directory, then npx playwright install chromium.')}
 const options={headless:true,args:['--disable-background-networking','--disable-sync']}
 if(process.env.SPORT_CHROME)options.executablePath=process.env.SPORT_CHROME
 return pw.chromium.launch(options)
}
function tile(files,w,h,name){
 const cols=Math.min(4,files.length),rows=Math.ceil(files.length/cols)
 const result=spawnSync('ffmpeg',['-v','error','-nostdin','-y','-f','image2pipe','-vcodec','mjpeg','-i','pipe:0','-vf',
  'scale='+w+':'+h+':flags=lanczos,tile='+cols+'x'+rows+':padding=6:color=0x16141b','-frames:v','1','-q:v','2',loc(name)],
 {input:Buffer.concat(files),stdio:['pipe','ignore','inherit']})
 if(result.status!==0)throw Error('Contact sheet failed. Check FFmpeg.')
}
async function main(){
 const browser=await start()
 try{
  if(folder==='--doctor'){console.log('Chromium',browser.version());return}
  const plan=JSON.parse(fs.readFileSync(loc('timeline.json'),'utf8'))
  const errors=[]
  const p=await browser.newPage({offline:true,viewport:{width:650,height:1060}})
  p.on('pageerror',e=>errors.push(e.message))
  p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('Unexpected network request')})
  await p.goto(pathToFileURL(loc('preview.html')).href)
  if(!await p.evaluate(()=>window.ready))throw Error('Player failed to load. '+errors.join(', '))
  await p.evaluate(()=>{
   const text=g.fillText.bind(g),cache=new Map(),issues=new Set()
   window.report={count:0,issues:[]}
   g.fillText=(s,x,y,w)=>{
    if(s==null||String(s).includes('NaN'))throw Error('Empty field in scene '+(idx+1))
    const key=[s,g.font,g.textAlign,g.textBaseline].join('/')
    let m=cache.get(key)
    if(!m){m=g.measureText(String(s));cache.set(key,m)}
    const ratio=Math.min(1,(w||Infinity)/m.width),a=g.getTransform()
    let xx=[],yy=[]
    for(const l of [x-m.actualBoundingBoxLeft*ratio,x+m.actualBoundingBoxRight*ratio]){
     for(const t of [y-m.actualBoundingBoxAscent,y+m.actualBoundingBoxDescent]){
      xx.push(a.a*l+a.c*t+a.e);yy.push(a.b*l+a.d*t+a.f)
     }
    }
    const left=Math.min(...xx),top=Math.min(...yy),right=Math.max(...xx),bottom=Math.max(...yy)
    const fail=reason=>issues.add((idx+1)+' '+reason+' · '+String(s).slice(0,55))
    if(left<54||top<114||right>1026||bottom>1620)fail('outer edge')
    if(right>902&&bottom>906)fail('buttons')
    if(top<236&&bottom>173&&(left<462||right>915))fail('header')
    if(ratio<.57)fail('condensed')
    report.count++
    report.issues=[...issues]
    return w===undefined?text(s,x,y):text(s,x,y,w)
   }
   window.take=(n,quality)=>{paint(n);return cv.toDataURL('image/jpeg',quality).split(',')[1]}
  })
  const snaps=[],mock=[]
  for(let i=0;i<plan.scenes.length;i++){
   const frame=Math.round(plan.frames[i]*.34+plan.frames[i+1]*.66)
   snaps.push(Buffer.from(await p.evaluate(n=>take(n,.97),frame),'base64'))
   await p.evaluate(n=>{show(n);mode('mock')},frame)
   mock.push(await p.locator('#board').screenshot({type:'jpeg',quality:94}))
  }
  await p.evaluate(()=>mode('clean'))
  fs.writeFileSync(loc('cover.jpg'),snaps[0])
  tile(snaps,324,576,'slides.jpg')
  tile(mock,322,700,'reels-check.jpg')
  await p.evaluate(end=>{for(let n=0;n<end;n+=9)paint(n)},plan.frames.at(-1))
  function validate(report,full){
   const obj={...report,full,errors}
   fs.writeFileSync(loc('qa.json'),JSON.stringify(obj,null,2))
   if(errors.length||report.issues.length)throw Error('Review qa.json and shorten text or adjust layout. '+[...errors,...report.issues].slice(0,6).join(' / '))
  }
  validate(await p.evaluate(()=>report),false)
  if(mode!=='film')return
  const tmp=loc('.working.mp4')
  const enc=spawn('ffmpeg',['-v','error','-nostdin','-y','-f','image2pipe','-vcodec','mjpeg','-framerate','30','-i','pipe:0',
   '-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,setsar=1',
   '-c:v','libx264','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
   '-threads','4','-preset','veryfast','-crf','15','-maxrate','18M','-bufsize','36M','-g','60','-an',tmp],{stdio:['pipe','ignore','inherit']})
  const end=once(enc,'exit')
  let streamError
  enc.stdin.on('error',e=>streamError=e)
  try{
   for(let j=0;j<plan.scenes.length;j++){
    console.log(j+1,plan.scenes[j])
    for(let n=plan.frames[j];n<plan.frames[j+1];n++){
     const bytes=Buffer.from(await p.evaluate(n=>take(n,.993),n),'base64')
     if(streamError||enc.exitCode!==null)throw Error('FFmpeg stopped')
     if(!enc.stdin.write(bytes))await once(enc.stdin,'drain')
    }
   }
  }finally{enc.stdin.end()}
  if((await end)[0]!==0)throw Error('FFmpeg failed')
  validate(await p.evaluate(()=>report),true)
  fs.renameSync(tmp,loc('video-only.mp4'))
  fs.writeFileSync(loc('film.json'),JSON.stringify(plan,null,2))
 }finally{await browser.close()}
}
main().catch(e=>{console.error(String(e.message).slice(0,600));process.exitCode=1})
