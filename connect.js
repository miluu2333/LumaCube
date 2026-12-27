async function connect(){
    $('level').value='3';
    $('old').hidden=false;
    $('current').hidden=false;
    $('studentTitle').firstChild.textContent='实体魔方 ';
    $('connection').textContent='正在等待连接…';
    $('start').disabled=true;
    let last='';
    let lastSteps=0;
    async function poll(){
        try{
            const response=await fetch('/state',{cache:'no-store',signal:AbortSignal.timeout(2000)});
            if(!response.ok)throw Error('offline');
            const data=await response.json();
            if(!/^[0-5]{54}$/.test(data.tiles)||!Number.isInteger(data.steps))throw Error('bad frame');
            const state=Array.from(data.tiles,Number);
            if(!state.every((_,i)=>state[9*Math.floor(i/9)+4]===Math.floor(i/9)))throw Error('bad centers');
            const key=data.tiles+':'+data.steps;
            $('connection').textContent=(location.hostname==='127.0.0.1'?'USB':'WiFi')+' 已连接';
            ready=true;
            liveTip=data.guide?data.tip:255;
            if(key!==last){
                const move=last && data.steps===lastSteps+1?identify(actual,state):-1;
                last=key;lastSteps=data.steps;steps=data.steps;
                if(mode==='idle')mode='practice';
                receive(state,move);
            }else updateScreen();
        }catch(e){
            ready=false;last='';
            $('connection').textContent='断开连接 · 正在重试';
            $('start').disabled=$('current').disabled=true;
            if(mode==='practice'){
                $('tip').textContent='等待重新连接';
                $('explain').textContent='右侧保留上次收到的状态。恢复后会按最新颜色继续讲解。';
            }
        }
        setTimeout(poll,230);
    }
    poll();
}
