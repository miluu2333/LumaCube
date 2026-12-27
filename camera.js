const faceAngles=['rotateX(90deg)','rotateY(90deg)','rotateY(0deg)','rotateX(-90deg)','rotateY(-90deg)','rotateY(180deg)'];
const views=[[-90,0],[0,-90],[0,0],[90,0],[0,90],[0,180],[-18,-24]];
const remote=location.protocol!=='file:' && location.pathname==='/monitor';
let pitch=-24,yaw=-33,drag=null,selected=6,stageIndex=0;
function orient(){
    $('net').style.transform='rotateX('+pitch+'deg) rotateY('+yaw+'deg)';
    [...$('views').children].forEach((b,i)=>b.classList.toggle('selected',selected===i));
}
function view(f){
    finishFlow();
    selected=f;
    setFace(f===6?2:f);
    pitch=views[f][0];
    yaw=views[f][1]+360*Math.round((yaw-views[f][1])/360);
    orient();
}
function bindCamera(){
    const stage=$('stage');
    for(let f=0;f<7;f++){
        const b=document.createElement('button');
        b.textContent=names[f]||'立体';
        b.onclick=()=>view(f);
        $('views').append(b);
    }
    stage.onpointerdown=e=>{
        if(e.target.closest('button')||e.button!==0) return;
        finishFlow();
        drag={x:e.clientX,y:e.clientY,id:e.pointerId};
        stage.setPointerCapture(e.pointerId);
        $('net').style.transition='none';
    };
    stage.onpointermove=e=>{
        if(!drag||drag.id!==e.pointerId) return;
        yaw+=(e.clientX-drag.x)*.55;
        pitch=Math.max(-90,Math.min(90,pitch-(e.clientY-drag.y)*.55));
        drag.x=e.clientX;drag.y=e.clientY;selected=-1;
        const a=pitch*Math.PI/180,b=yaw*Math.PI/180;
        const x=-Math.sin(b)*Math.cos(a),y=-Math.sin(a),z=Math.cos(b)*Math.cos(a);
        const scores=[y,x,z,-y,-x,-z];
        const f=scores.indexOf(Math.max(...scores));
        if(f!==active) setFace(f);
        orient();
    };
    stage.onlostpointercapture=()=>{drag=null;$('net').style.transition='';};
    view(6);
}
async function monitor(){
    guide=false;
    $('link').textContent='正在连接魔方…';
    $('level').hidden=true;
    document.querySelector('.actions').hidden=true;
    $('help').textContent='白面双键长按切换灯光提示。关闭后，点“屏幕指导”按当前颜色求解。';
    $('screenGuide').hidden=false;
    $('screenGuide').onclick=()=>{
        guide=!guide;
        syncRoute();draw();
    };
    $('tip').textContent='等待状态';
    let last='';
    async function poll(){
        try{
            const response=await fetch('/state',{cache:'no-store',signal:AbortSignal.timeout(2000)});
            if(!response.ok) throw Error('offline');
            const data=await response.json();
            if(!/^[0-5]{54}$/.test(data.tiles)||![0,1,2,3].includes(data.stage)||
               !Number.isInteger(data.steps)||![0,1].includes(data.guide)||
               !Number.isInteger(data.tip)||!(data.tip===255||data.tip>=0&&data.tip<12)) throw Error('frame');
            $('link').textContent=(location.hostname==='127.0.0.1'?'USB 串口':'WiFi')+' 已连接 · 实体魔方';
            $('link').classList.remove('offline');
            const value=JSON.stringify(data);
            if(value!==last){
                last=value;
                finishFlow();
                const before=tiles.slice();
                const changed=data.steps===steps+1 && data.stage===stageIndex;
                tiles=Array.from(data.tiles,Number);
                const wasPhysical=physicalTip!==null;
                physicalTip=data.guide?data.tip:null;
                if(data.guide || wasPhysical) guide=!!data.guide;
                $('screenGuide').hidden=!!data.guide;
                steps=data.steps;stageIndex=data.stage;
                const move=changed?detectMove(before,tiles):-1;
                syncRoute(move);
                if(move>=0){
                    view(move>>1);
                    draw(false);
                    roll(move,before);
                }else draw();
            }
        }catch(e){
            $('link').textContent='连接中断 · 等待重连';
            $('link').classList.add('offline');
            $('tip').textContent='上次状态已过期';
            $('look').hidden=true;
            next=255;
            ++requestId;plan=[];pending='';$('route').hidden=true;
            $('screenGuide').hidden=true;physicalTip=null;guide=false;
            last='';
        }
        setTimeout(poll,300);
    }
    poll();
}
