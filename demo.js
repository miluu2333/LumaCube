const names=['上','右','前','下','左','后'], colors=['#f2f5ff','#fc4d47','#22c781','#ff9827','#fddd48','#4484fd'];
let tiles,log,guide=true,steps=0;
function reset(){
    tiles=Array.from({length:54},(_,i)=>Math.floor(i/9));
    log=[];steps=0;
}
function rotate(m,state=tiles){
    for(const [a,b,c,d] of cycles[m>>1]){
        if(m&1) [state[a],state[b],state[c],state[d]]=[state[b],state[c],state[d],state[a]];
        else [state[a],state[b],state[c],state[d]]=[state[d],state[a],state[b],state[c]];
    }
}
const solved=()=>tiles.every((t,i)=>t===Math.floor(i/9));
function play(m){
    log.push(m);
    rotate(m);
    if(solved()) log=[];
    return true;
}
reset();
const $=id=>document.getElementById(id);
const cells=[],keys=[],panels=[],strips=[];
let next=255,phase=0,active=2,flow=null;
function side(face,edge){
    return edges[face].slice(edge*3,edge*3+3);
}
function setFace(f){
    active=f;
    panels.forEach((p,i)=>p.classList.toggle('active',i===f));
    panels[f].firstChild.append(...keys);
    keys.forEach((k,i)=>{
        k.style.setProperty('--key-color',colors[f]);
        k.title=names[f]+'面'+(i?'逆':'顺')+'时针';
        k.setAttribute('aria-label',k.title);
        k.classList.toggle('wanted',guide && next===2*f+i);
    });
    strips.forEach((strip,i)=>{
        panels[f].append(strip);
        const ids=side(f,i);
        strip.querySelectorAll('i').forEach((el,j)=>el.style.background=colors[tiles[ids[j%3]]]);
    });
}
function draw(focus=true){
    next=guide && plan.length?plan[0]:255;
    showRoute();
    $('screenGuide').textContent=guide?'关闭屏幕指导':'屏幕指导';
    phase=0;
    $('look').hidden=!guide||next>=12;
    cells.forEach((c,i)=>c.style.background=colors[tiles[i]]);
    if(focus && guide && next<12) view(next>>1);
    setFace(active);
    $('tip').textContent=solved()?'六面已复原':guide&&next<12?faceColors[next>>1]+'色面 · '+(next%2?'右键 ↺':'左键 ↻'):pending?'计算中…':guide?'等待提示':'独立练习';
    $('status').textContent='已操作 '+steps+' 步 · '+tiles.filter((t,i)=>t===Math.floor(i/9)).length+' / 54 格归位';
    $('undo').disabled=!log.length;
    $('auto').disabled=guide?next>=12:solved();
    if(remote) $('status').textContent+=' · '+['入门','初级','进阶','挑战'][stageIndex];
    $('guide').textContent=guide?'隐藏提示':'显示提示';
}
function finishFlow(){
    if(!flow) return;
    clearTimeout(flow.timer);
    for(const a of flow.animations) a.cancel();
    flow=null;
    draw(false);
}
function roll(m,before){
    const f=m>>1;
    const direction=m&1?-1:1;
    const animations=[];
    const duration=530;
    for(let edge=0;edge<4;edge++){
        const ids=side(f,edge);
        const previous=side(f,(edge-direction+4)%4);
        const rail=strips[edge].querySelector('.rail');
        const items=direction>0?[...previous,...ids]:[...ids,...previous];
        const initial=direction>0?-50:0;
        const final=direction>0?0:-50;
        for(let i=0;i<6;i++) rail.children[i].style.background=colors[before[items[i]]];
        animations.push(rail.animate([{transform:'translateX('+initial+'%)'},{transform:'translateX('+final+'%)'}],{duration,easing:'ease-in-out',fill:'forwards'}));
        // Each of the three physical edge cells shows a moving colour boundary.
        for(let i=0;i<3;i++){
            const frames=[];
            for(let step=0;step<=3;step++){
                const old=colors[before[edges[f][(edge*3+i-direction*step+12)%12]]];
                frames.push({backgroundColor:old,offset:step/3});
            }
            animations.push(cells[ids[i]].animate(frames,{duration,easing:'ease-in-out'}));
        }
    }
    flow={animations,timer:setTimeout(()=>{
        finishFlow();
        if(guide && next<12 && !drag) view(next>>1);
    },duration)};
}
function detectMove(before,after){
    for(let m=0;m<12;m++){
        const copy=before.slice();
        rotate(m,copy);
        if(copy.every((c,i)=>c===after[i])) return m;
    }
    return -1;
}
function move(m,undo=false){
    finishFlow();
    if(!Number.isInteger(m) || m<0 || m>=12) return;
    const before=tiles.slice();
    if(undo) rotate(m);
    else if(!play(m)) return;
    steps++;
    syncRoute(m);
    if(active!==m>>1) view(m>>1);
    draw(false);
    roll(m,before);
}
function mount(){
    $('look').onclick=()=>view(next>>1);
    for(let f=0;f<6;f++){
        const face=document.createElement('div');
        face.className='face';face.style.transform=faceAngles[f]+' translateZ(calc(var(--side) / 2))';
        face.innerHTML='<div class="tiles"></div>';
        panels.push(face);
        for(let i=0;i<9;i++){
            const cell=document.createElement('div');cell.className='tile';
            face.firstChild.append(cell);cells.push(cell);
        }
        $('net').append(face);
    }
    for(let k=0;k<2;k++){
        const key=document.createElement('button');
        key.className='key';
        key.style.left=k?'58.5%':'41.5%';key.textContent=k?'↺':'↻';
        if(remote) key.disabled=true;
        else key.onclick=()=>move(active*2+k);
        keys.push(key);
    }
    for(let i=0;i<4;i++){
        const strip=document.createElement('div');
        strip.className='strip';
        strip.style.transform='rotate('+90*i+'deg)';
        strip.innerHTML='<div class="window"><div class="rail">'+ '<i></i>'.repeat(6)+'</div></div>';
        strips.push(strip);
    }
    bindCamera();
    $('start').onclick=()=>{
        finishFlow();reset();guide=true;
        while(log.length<Number($('level').value)){
            const m=Math.floor(Math.random()*12);
            if(!log.length || (m>>1)!==(log.at(-1)>>1)) play(m);
        }
        syncRoute();
        draw();
    };
    $('auto').onclick=()=>{if(!guide){guide=true;syncRoute();draw();}else move(next);};
    $('undo').onclick=()=>{
        const old=log.pop();
        if(old===undefined) return;
        move(old^1,true);
    };
    $('reset').onclick=()=>{finishFlow();reset();syncRoute();draw()};
    $('guide').onclick=()=>{finishFlow();guide=!guide;syncRoute();draw()};
    if(remote) monitor();
    else draw();
    setInterval(()=>{
        cells.forEach(c=>c.classList.remove('hot'));
        if(guide && next<12 && !flow) cells[edges[next>>1][next%2?11-phase:phase]].classList.add('hot');
        phase=(phase+1)%12;
    },110);
}
if(typeof document!=='undefined') mount();
