const data=window.gridmind, board=document.querySelector('#board'), msg=document.querySelector('#status'),
 results=document.querySelector('#results'), bot=document.querySelector('select');
let mode=1,game,turn,colors,heads,timer,step,stale,n;

function state(){
 const masks=[0,0];
 colors.forEach((c,i)=>{if(c>=0)masks[c]|=1<<i});
 return [heads[turn],heads[1-turn],masks[turn],masks[1-turn]];
}
function legal([p,q,a,b]){
 if((a|b)===(1<<(n*n))-1)return [];
 return [p-n,p+1,p+n,p-1].filter(v=>v>=0&&v<n*n&&
   (Math.abs(v-p)===n||Math.floor(v/n)===Math.floor(p/n))&&!(b&(1<<v)));
}
function approach([p,q,a,b]){
 const queue=[[p,null]],seen=new Set([p]);
 for(const [u,first] of queue){
   if(!(a&(1<<u)))return first;
   for(const v of legal([u,q,a,b])){
     if(!seen.has(v)){seen.add(v);queue.push([v,first??v])}
   }
 }
 return null;
}
function count(mask){return mask.toString(2).split('1').length-1}
function value([p,q,a,b],v,depth){
 a|=1<<v;
 if(depth===1||(a|b)===(1<<(n*n))-1)return count(a)-count(b);
 let next=[q,v,b,a],sign=-1;
 if(!legal(next).length){next=[v,q,a,b];sign=1}
 return sign*Math.max(...legal(next).map(w=>value(next,w,depth-1)));
}
function predict([p,q,a,b]){
 let x=[1<<p,1<<q,a,b].flatMap(mask=>colors.map((_,i)=>(mask>>i)&1));
 const weights=game.weights;
 for(let k=0;k<weights.length;k+=2){
   x=weights[k].map((row,i)=>{
     const y=row.reduce((sum,w,j)=>sum+w*x[j],weights[k+1][i]);
     return k===weights.length-2?y:Math.max(0,y);
   });
 }
 return x;
}
function action(){
 const s=state(),moves=legal(s);
 if(!moves.length)return null;
 if(stale>=2*n){
   const v=approach(s);
   if(v!==null)return v;
 }
 if(bot.selectedIndex===0)return game.table[s.join(',')]??moves[0];
 const scores=bot.selectedIndex===1?predict(s):null;
 if(scores)moves.sort((a,b)=>a-b);
 const values=moves.map(v=>scores?scores[v]:value(s,v,5));
 return moves[values.indexOf(Math.max(...values))];
}

function reset(index){
 clearTimeout(timer);
 mode=index;
 document.querySelectorAll('nav button').forEach((b,i)=>b.setAttribute('aria-pressed',i===mode));
 document.querySelector('#opponent').hidden=mode===2;
 if(mode===2){
   step=0;
   results.innerHTML='<h2>Un chemin appris</h2><p>L’agent a effectué 600 épisodes de Q-learning. Les cases grises sont des obstacles. Chaque pas coûte un point, atteindre le gâteau rapporte dix points.</p><p>Le départ et le gâteau sont séparés de quatre lignes et quatre colonnes. Il faut donc au moins huit déplacements.</p>';
   return cake();
 }
 game=data.games[mode];turn=0;heads=[...game.start];
 stale=0;n=game.result.n;
 const r=game.result;
 colors=Array(r.n*r.n).fill(-1);heads.forEach((v,i)=>colors[v]=i);
 results.innerHTML='<h2>À toi de jouer</h2><p>Tu es en bleu. Prends une case libre (+) ou repasse sur une case bleue (↩) sans marquer de point. Seules les cases adverses sont interdites. Même règle pour le rouge.</p><p>La partie se termine uniquement quand toutes les cases sont coloriées. Le plus grand territoire gagne.</p><h2>Accord avec minimax</h2>'+
 ['Q','DQN'].map(k=>'<div class="row"><b>'+k+'</b>'+r[k]+' / '+r.choices+'</div><progress value="'+r[k]+'" max="'+r.choices+'"></progress>').join('')+
 '<p>Minimax anticipe cinq coups. Les positions proviennent de 100 parties aléatoires. Chaque agent a joué '+data.episodes+' parties d’entraînement.</p>';
 draw();
}
function grid(n,cell){
 board.style.gridTemplateColumns='repeat('+n+',1fr)';board.replaceChildren();
 for(let i=0;i<n*n;i++){
   const b=document.createElement('button');b.disabled=true;cell(b,i);
   b.setAttribute('aria-label','Ligne '+(1+Math.floor(i/n))+' colonne '+(1+i%n)+' '+b.textContent);
   board.append(b);
 }
}
function cake(){
 const {n,path,walls}=data.cake;
 grid(n,(b,i)=>{
   if(walls.includes(i))b.className='wall';
   if(path.slice(0,step+1).includes(i))b.className='blue';
   b.textContent=i===24?'🍰':i===path[step]?'●':'';
 });
 msg.textContent='Pas '+step+(path[step]===24?' · Gâteau atteint !':'');
 if(step<path.length-1)timer=setTimeout(()=>{step++;cake()},420);
}
function move(v){
 if(!legal(state()).includes(v))return;
 stale=colors[v]===-1?0:stale+1;
 colors[v]=turn;heads[turn]=v;turn=1-turn;
 if(!legal(state()).length)turn=1-turn;
 draw();
}
function draw(){
 clearTimeout(timer);
 const moves=legal(state());
 grid(game.result.n,(b,i)=>{
   if(colors[i]>=0)b.className=colors[i]?'red':'blue';
   if(heads.includes(i))b.textContent=i===heads[0]?'A':'B';
   if(!turn&&moves.includes(i)){b.textContent=colors[i]===turn?'↩':'+';b.disabled=false;b.onclick=()=>move(i)}
 });
 const [a,b]=[0,1].map(k=>colors.filter(c=>c===k).length);
 const free=colors.length-a-b;
 msg.textContent='Cases libres : '+free+' · Bleu '+a+' · Rouge '+b+' — '+(!free?(a===b?'Égalité':a>b?'Victoire !':'Défaite'):turn?'Tour de l’agent':'Ton tour');
 if(turn&&free)timer=setTimeout(()=>move(action()),350);
}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>reset(+b.dataset.game));
document.querySelector('#restart').onclick=bot.onchange=()=>reset(mode);
reset(mode);
