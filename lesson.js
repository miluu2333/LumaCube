const letters='URFDLB';
const projection=null;
function publish(before,move){
    if(!projection)return;
    fetch('/project',{method:'POST',headers:{'X-Classroom':projection,'Content-Type':'application/json'},
        body:JSON.stringify({before,move})}).then(response=>{
        if(!response.ok)throw Error('busy');
    }).catch(()=>{$('connection').textContent='LED 屏暂未接收这一步';});
}
const student=new Board('student',remote?null:m=>receive(after(actual,m),m));
const teacher=new Board('teacher');
let actual=initial(),ready=!remote,steps=0;
let mode='idle',course=[],index=0,origin=initial(),timer=0;
let note='',lastMove=-1,correct=0,previewTimer=0;
let liveTip=255;
function solve(state,known=[]){
    if(solved(state))return [];
    const text=min2phase.solve(state.map(t=>letters[t]).join(''));
    const moves=[];
    for(const t of text.trim().split(/\s+/)){
        if(!/^[URFDLB][2']?$/.test(t))throw Error('无法识别这个局面');
        const m=letters.indexOf(t[0])*2+Number(t.endsWith("'"));
        moves.push(m);
        if(t.endsWith('2'))moves.push(m);
    }
    if(!solved(moves.reduce(after,state)))throw Error('复原路线校验失败');
    return known.length&&known.length<=moves.length?known:moves;
}
function scramble(){
    const path=[];
    while(path.length<Number($('level').value)){
        const m=Math.floor(Math.random()*12);
        if(!path.length || (path.at(-1)>>1)!==(m>>1))path.push(m);
    }
    return path;
}
function action(m){
    return labels[m>>1]+'色面 · '+(m&1?'右键 ↺':'左键 ↻');
}
function explanation(m){
    const order=[0,1,2,3].map(i=>labels[Math.floor(edges[m>>1][i*3]/9)]);
    if(m&1)order.reverse();
    const direction=m&1?'逆时针':'顺时针';
    return '正对'+labels[m>>1]+'色中心，'+direction+'转 90°。相邻三格依次流向 '+[...order,order[0]].join(' → ')+'。';
}
function stop(){
    clearTimeout(timer);timer=0;
    $('pause').textContent='播放';
}
function setCourse(start,moves,type){
    clearTimeout(previewTimer);
    stop();origin=start.slice();course=moves;index=0;mode=type;
    note='';lastMove=-1;correct=0;
    teacher.show(origin,course[0]??-1);
    render();
}
function updateScreen(){
    const m=course[index]??-1;
    const practice=mode==='practice';
    const completed=mode!=='idle'&&index===course.length;
    const title=mode==='auto'?'自动演示':practice?'跟练':'';
    $('progress').textContent=title?' '+title+' · '+index+' / '+course.length:'';
    $('counter').textContent=steps+' 次操作 · '+actual.filter((t,i)=>t===Math.floor(i/9)).length+' / 54 格归位';
    $('tip').textContent=mode==='idle'?(remote?'等待实体状态':'选择练习或观看演示'):completed?'六面已复原':lastMove>=0?'撤回 · '+action(lastMove^1):action(m);
    $('explain').textContent=note || (completed?(practice?'跟练完成，正确跟随 '+correct+' 步。':'演示结束。点“跟着练”亲手试一次。'):m>=0?explanation(m):'先看一次演示，再按颜色和方向跟着练。');
    $('route').replaceChildren();
    for(const step of (lastMove>=0?[lastMove^1]:course.slice(index,index+5))){
        const item=document.createElement('span');
        item.style.setProperty('--color',palette[step>>1]);
        item.textContent=labels[step>>1]+(step&1?' ↺':' ↻');
        $('route').append(item);
    }
    $('back').disabled=mode!=='auto'||index===0;
    $('forward').disabled=mode!=='auto'||completed;
    $('pause').disabled=mode!=='auto'||completed;
    $('repeat').disabled=mode==='idle'||(completed&&index===0);
    $('start').disabled=!ready;
    $('current').disabled=!ready||solved(actual);
    $('current').hidden=false;
    $('replan').hidden=!(practice&&lastMove>=0);
    $('help').textContent=remote?'实体按键会同步到右侧。长按绿面双键打乱，白面双键切换灯光提示。':'拖动右侧魔方换面。正对目标面，左键顺时针，右键逆时针。';
    if(remote && liveTip<12 && practice && liveTip!==m)
        $('help').textContent='实体灯光和课堂路线不同。长按白面双键关闭灯光提示，再按屏幕上的指引操作。';
}
function render(){
    const m=course[index]??-1;
    student.show(actual,mode==='practice'?m:-1,mode==='practice');
    updateScreen();
}
function displayStep(i,animate){
    const before=course.slice(0,i).reduce(after,origin);
    const m=course[i];
    if(animate)teacher.turn(before,m);
    else teacher.show(before,m??-1);
    if(animate) publish(before,m);
}
function advance(){
    if(index>=course.length)return;
    note='';displayStep(index,true);index++;
    updateScreen();
    if(index===course.length)stop();
}
function playDemo(){
    if(timer){stop();return;}
    $('pause').textContent='暂停';
    const run=()=>{
        advance();
        if(index<course.length)timer=setTimeout(run,1550);
    };
    run();
}
function newDemo(){
    const path=scramble();
    const start=path.reduce(after,initial());
    setCourse(start,solve(start,path.reverse().map(m=>m^1)),'auto');
    note='已打乱。先看示范，右侧保留你的局面。';
    updateScreen();
    timer=setTimeout(()=>{timer=0;playDemo();},900);
    $('pause').textContent='暂停';
}
function startPractice(){
    if(!ready)return;
    if(!remote && mode==='auto'){
        actual=origin.slice();steps=0;
        setCourse(actual,course.slice(),'practice');
    }else if(!remote){
        const path=scramble();
        actual=path.reduce(after,initial());steps=0;
        setCourse(actual,solve(actual,path.reverse().map(m=>m^1)),'practice');
    }else if(solved(actual)){
        note='请在实体上长按绿面两个键，打乱后开始跟练。';
        stop();mode='practice';course=[];index=0;updateScreen();
        $('tip').textContent='等待你打乱魔方';
    }else followCurrent();
}
function followCurrent(){
    setCourse(actual,solve(actual),'practice');
}
function receive(state,m){
    const before=actual;
    actual=state;
    if(!remote)steps++;
    if(mode==='practice'){
        clearTimeout(previewTimer);
        if(m<0 || index===course.length){
            followCurrent();
        }else if(lastMove>=0 && same(actual,course.slice(0,index).reduce(after,origin))){
            lastMove=-1;
            note='已回到示范的起点。继续按提示操作。';
        }else if(lastMove>=0 || m!==course[index]){
            lastMove=m;
            note='刚才按了'+action(m)+'。请按'+action(m^1)+'撤回，或从当前颜色重新规划。';
        }else{
            displayStep(index,true);
            index++;correct++;
            note='';
            previewTimer=setTimeout(()=>displayStep(index,false),800);
        }
        if(solved(actual)){index=course.length;note='';lastMove=-1;}
    }
    render();
    if(m>=0)student.turn(before,m);
    if(mode==='practice' && m>=0){
        const expected=course[index]??-1;
        student.tip=expected;
        if(lastMove>=0)student.show(actual,m^1);
        else if(expected>=0)setTimeout(()=>{
            if(student.tip===expected && same(actual,state)) student.view(expected>>1);
        },650);
    }
}
$('demo').onclick=newDemo;
$('start').onclick=startPractice;
$('current').onclick=()=>{
    if(!ready||solved(actual))return;
    setCourse(actual,solve(actual),'auto');
    note='示范从你当前的颜色开始。点播放逐步复原，或点跟着练亲手操作。';
    updateScreen();
};
$('replan').onclick=followCurrent;
$('pause').onclick=playDemo;
$('forward').onclick=()=>{stop();advance();};
$('back').onclick=()=>{stop();index--;note='';displayStep(index,false);updateScreen();};
$('repeat').onclick=()=>{
    stop();
    const i=mode==='practice'&&index<course.length?index:Math.max(0,index-1);
    clearTimeout(previewTimer);
    displayStep(i,true);
    if(mode==='practice')previewTimer=setTimeout(()=>displayStep(index,false),1450);
};
if(remote)connect();
else startPractice();
