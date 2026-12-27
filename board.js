const $=id=>document.getElementById(id);
const names=['上','右','前','下','左','后'];
const palette=['#f2f5ff','#fc544a','#24cd86','#ffa12c','#fddd48','#5292ff'];
const labels=['白','红','绿','橙','黄','蓝'];
const faceAngles=['rotateX(90deg)','rotateY(90deg)','rotateY(0deg)','rotateX(-90deg)','rotateY(-90deg)','rotateY(180deg)'];
const views=[[-90,0],[0,-90],[0,0],[90,0],[0,90],[0,180],[-20,-29]];
const remote=location.pathname==='/lesson' && location.protocol!=='file:';
const initial=()=>Array.from({length:54},(_,i)=>Math.floor(i/9));
function rotate(m,state){
    for(const [a,b,c,d] of cycles[m>>1]){
        if(m&1) [state[a],state[b],state[c],state[d]]=[state[b],state[c],state[d],state[a]];
        else [state[a],state[b],state[c],state[d]]=[state[d],state[a],state[b],state[c]];
    }
}
const after=(state,m)=>{const copy=state.slice();rotate(m,copy);return copy;};
const same=(a,b)=>a.every((x,i)=>x===b[i]);
const solved=state=>same(state,initial());
function identify(before,state){
    for(let m=0;m<12;m++) if(same(after(before,m),state)) return m;
    return -1;
}
function button(name,onClick){
    const b=document.createElement('button');
    b.textContent=name;
    b.onclick=onClick;
    return b;
}
class Board{
    constructor(id,onMove){
        this.stage=$(id);
        this.root=document.createElement('div');
        this.root.className='cube';
        this.stage.append(this.root);
        this.faces=[];this.cells=[];this.rails=[];this.keys=[];
        this.pitch=0;this.yaw=0;this.active=2;
        this.state=initial();this.tip=-1;
        for(let f=0;f<6;f++){
            const face=document.createElement('div');
            face.className='face';
            face.style.transform=faceAngles[f]+' translateZ(calc(var(--size) / 2))';
            face.innerHTML='<div class="tiles">'+ '<div class="cell"></div>'.repeat(9)+'</div>';
            this.root.append(face);
            this.faces.push(face);
            this.cells.push(...face.querySelectorAll('.cell'));
        }
        for(let k=0;k<2;k++){
            const key=button(k?'↺':'↻',()=>onMove(this.active*2+k));
            key.className='key';key.style.left=k?'58.5%':'41.5%';
            key.disabled=!onMove;
            this.keys.push(key);
        }
        for(let i=0;i<4;i++){
            const strip=document.createElement('div');
            strip.className='edge';
            strip.style.transform='rotate('+i*90+'deg)';
            strip.innerHTML='<div class="window"><div class="rail">'+ '<i></i>'.repeat(6)+'</div></div>';
            this.rails.push(strip);
        }
        this.view(6);
        if(onMove || id==='student') this.bind();
    }
    view(f){
        let [pitch,yaw]=views[f];
        this.pitch=pitch;
        this.yaw=yaw+Math.round((this.yaw-yaw)/360)*360;
        this.orient(f===6?2:f);
    }
    orient(f){
        this.root.style.transform='rotateX('+this.pitch+'deg) rotateY('+this.yaw+'deg)';
        this.active=f;
        this.paint();
    }
    bind(){
        for(let i=0;i<7;i++) $('views').append(button(names[i]||'立体',()=>this.view(i)));
        let drag=null;
        this.stage.onpointerdown=e=>{
            if(e.target.closest('button') || e.button!==0) return;
            this.stage.setPointerCapture(e.pointerId);
            drag=[e.clientX,e.clientY];
            this.root.style.transition='none';
        };
        this.stage.onpointermove=e=>{
            if(!drag)return;
            this.pitch=Math.max(-90,Math.min(90,this.pitch-(e.clientY-drag[1])*.55));
            this.yaw+=(e.clientX-drag[0])*.55;
            drag=[e.clientX,e.clientY];
            const a=this.pitch*Math.PI/180,b=this.yaw*Math.PI/180;
            const x=-Math.sin(b)*Math.cos(a),y=-Math.sin(a),z=Math.cos(b)*Math.cos(a);
            const scores=[y,x,z,-y,-x,-z];
            this.orient(scores.indexOf(Math.max(...scores)));
        };
        this.stage.onlostpointercapture=()=>{drag=null;this.root.style.transition='';};
    }
    paint(){
        const f=this.active;
        this.cells.forEach((c,i)=>c.style.background=palette[this.state[i]]);
        this.faces[f].firstChild.append(...this.keys);
        this.keys.forEach((key,k)=>{
            key.style.setProperty('--color',palette[f]);
            key.classList.toggle('wanted',this.tip===f*2+k);
            key.setAttribute('aria-label',labels[f]+'面'+(k?'右键':'左键'));
        });
        this.rails.forEach((strip,i)=>{
            this.faces[f].append(strip);
            strip.querySelectorAll('i').forEach((el,j)=>el.style.background=palette[this.state[edges[f][3*i+j%3]]]);
        });
    }
    show(state,tip=-1,focus=true){
        this.state=state.slice();this.tip=tip;
        if(focus && tip>=0)this.view(tip>>1);
        else this.paint();
    }
    turn(before,m){
        const f=m>>1,d=m&1?-1:1;
        this.show(after(before,m),m);
        for(let i=0;i<4;i++){
            const rail=this.rails[i].firstChild.firstChild;
            const colors=edges[f].slice(3*i,3*i+3);
            const incoming=edges[f].slice(3*((i-d+4)%4),3*((i-d+4)%4)+3);
            const items=d===1?[...incoming,...colors]:[...colors,...incoming];
            for(let j=0;j<6;j++) rail.children[j].style.background=palette[before[items[j]]];
            const start=d===1?-50:0;
            rail.animate([{transform:'translateX('+start+'%)'},{transform:'translateX('+(-50-start)+'%)'}],{duration:560,easing:'ease-in-out'});
            for(let j=0;j<3;j++){
                const frames=Array.from({length:4},(_,step)=>({backgroundColor:palette[before[edges[f][(3*i+j-d*step+12)%12]]]}));
                this.cells[colors[j]].animate(frames,{duration:560,easing:'ease-in-out'});
            }
        }
    }
}
