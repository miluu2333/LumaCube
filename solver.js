const letters='URFDLB';
const faceColors=['白','红','绿','橙','黄','蓝'];
let plan=[],worker,requestId=0,pending='',notice='',physicalTip=null;
function reducePath(moves){
    const path=[];
    for(const m of moves){
        const f=m>>1;
        let start=path.length;
        while(start && (path[start-1]>>1)%3===f%3) start--;
        let angle=m&1?-1:1;
        const axis=path.splice(start);
        for(const p of axis){
            if((p>>1)===f) angle+=p&1?-1:1;
            else path.push(p);
        }
        angle=(angle+4)%4;
        if(angle) path.push(2*f+Number(angle===3));
        if(angle===2) path.push(2*f);
    }
    return path;
}
function expandTurns(text){
    const turns=[];
    for(const token of text.trim().split(/\s+/)){
        if(!/^[URFDLB][2']?$/.test(token)) throw Error('Invalid move');
        const base=letters.indexOf(token[0])*2;
        turns.push(base+Number(token.endsWith("'")));
        if(token.endsWith('2')) turns.push(base);
    }
    return turns;
}
function validates(path){
    const copy=tiles.slice();
    path.forEach(m=>rotate(m,copy));
    return copy.every((t,i)=>t===Math.floor(i/9));
}
function acceptRoute(result){
    if(result.id!==requestId || result.state!==tiles.join('')) return;
    pending='';
    try{
        const candidate=expandTurns(result.answer);
        if(!validates(candidate)) throw Error('Invalid solution');
        if(!plan.length || candidate.length<plan.length) plan=candidate;
    }catch(error){
        notice=plan.length?'已使用本局记录':'当前颜色无法求解';
    }
    draw(!flow && !drag);
}
function requestSolution(){
    const state=tiles.join('');
    if(pending===state) return;
    pending=state;
    const id=++requestId;
    const faces=tiles.map(t=>letters[t]).join('');
    const data={id,state,faces};
    const fallback=()=>{
        try{acceptRoute({...data,answer:min2phase.solve(faces)});}
        catch(e){acceptRoute({...data,answer:'Error'});}
    };
    try{
        if(!worker){
            const script=document.getElementById('engine');
            const source=script.textContent+'\nmin2phase.initFull();\nself.onmessage=({data})=>{try{self.postMessage({...data,answer:min2phase.solve(data.faces)})}catch(e){self.postMessage({...data,answer:"Error"})}}';
            const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
            worker=new Worker(url);
            URL.revokeObjectURL(url);
            worker.onmessage=e=>acceptRoute(e.data);
            worker.onerror=()=>{
                worker.terminate();
                worker=null;
                if(pending) {pending='';notice='求解暂不可用';draw(false);}
            };
        }
        worker.postMessage(data);
    }catch(error){
        // Some embedded browsers disable workers. Use the local engine if present.
        if(typeof min2phase==='undefined'){
            pending='';notice='求解暂不可用';
        }else setTimeout(fallback,0);
    }
}
function syncRoute(move=-1){
    if(guide && physicalTip===null && move>=0 && plan[0]===move && !pending){
        plan.shift();
        return;
    }
    ++requestId;
    pending=notice='';
    plan=[];
    if(!guide || solved()) return;
    if(physicalTip!==null){
        if(physicalTip<12) plan=[physicalTip];
        notice='跟随实体灯光';
        return;
    }
    if(!remote){
        plan=reducePath(log).reverse().map(m=>m^1);
        if(plan.length<=3) return;
    }
    requestSolution();
}
function showRoute(){
    const out=$('route');
    out.replaceChildren();
    out.hidden=!guide || solved();
    if(out.hidden) return;
    const head=document.createElement('div');
    head.textContent=pending?'正在计算复原路线…':notice||('还需 '+plan.length+' 次按键');
    out.append(head);
    if(!plan.length) return;
    const row=document.createElement('div');
    row.className='queue';
    for(const m of plan.slice(0,5)){
        const item=document.createElement('span');
        item.textContent=faceColors[m>>1]+(m&1?' ↺':' ↻');
        item.style.setProperty('--face',colors[m>>1]);
        row.append(item);
    }
    out.append(row);
}
