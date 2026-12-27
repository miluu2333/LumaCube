const fs=require('fs');
const vm=require('vm');
const assert=require('assert');
const solver=require('./min2phase.js');
const source=['turns.js','solver.js','demo.js'].map(f=>fs.readFileSync(f,'utf8')).join('\n');
const ctx=vm.createContext({solver,assert,console});
vm.runInContext(source+`
solver.initFull();
let seed=163;
function randomMove(){
    seed=(Math.imul(1664525,seed)+1013904223)>>>0;
    return (seed>>>16)%12;
}
const results=[];
for(let trial=0;trial<500;trial++){
    reset();
    const input=[];
    for(let i=0;i<60;i++){
        let m=randomMove();
        if(i%15===2)m=input[i-2]^1;
        if(i%15===1)m=(input[i-1]+6)%12;
        input.push(m);rotate(m);
    }
    const reduced=reducePath(input).reverse().map(m=>m^1);
    assert(validates(reduced));
    const start=performance.now();
    const solution=expandTurns(solver.solve(tiles.map(t=>letters[t]).join('')));
    const elapsed=performance.now()-start;
    assert(validates(solution));
    assert(validates(input.slice().reverse().map(m=>m^1)));
    results.push({reduced:reduced.length,solution:solution.length,elapsed});
}
const mean=k=>results.reduce((acc,v)=>acc+v[k],0)/results.length;
console.log('500 cases',mean('reduced'),mean('solution'),mean('elapsed'));
console.log('Shorter',results.filter(v=>v.solution<v.reduced).length);
console.log('max',Math.max(...results.map(v=>v.solution)));
`,Object.assign(ctx,{performance}));
