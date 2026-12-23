const data=window.gridmind, board=document.querySelector('#board'), msg=document.querySelector('#status'),
 results=document.querySelector('#results'), bot=document.querySelector('select');
let mode=1,game,node,turn,colors,heads,timer,step;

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
 game=data.games[mode];node=0;turn=0;heads=[...game.start];
 const r=game.result;
 colors=Array(r.n*r.n).fill(-1);heads.forEach((v,i)=>colors[v]=i);
 results.innerHTML='<h2>À toi de jouer</h2><p>Tu es en bleu. Clique sur une case voisine marquée +. Toute case coloriée est bloquée. Un joueur sans coup passe son tour. Le plus grand territoire gagne.</p><h2>Décisions optimales</h2>'+
 ['Q','DQN'].map(k=>'<div class="row"><b>'+k+'</b>'+r[k].correct+' / '+r.choices+'</div><progress value="'+r[k].correct+'" max="'+r.choices+'"></progress>').join('')+
 '<p>Comparaison avec minimax sur les positions à plusieurs choix parmi '+r.states+' états jouables. Une expérience de '+data.episodes+' parties par agent, graine '+data.seed+'.</p><small>Écart final si les deux jouent parfaitement : '+(r.score===0?'égalité.':'+'+r.score+' pour le premier joueur.')+'</small>';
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
 const [next,sign]=game.nodes[node][0][v];
 colors[v]=turn;heads[turn]=Number(v);node=next;
 if(sign===-1)turn=1-turn;
 draw();
}
function draw(){
 const moves=node<0?{}:game.nodes[node][0];
 grid(game.result.n,(b,i)=>{
   if(colors[i]>=0)b.className=colors[i]?'red':'blue';
   if(heads.includes(i))b.textContent=i===heads[0]?'A':'B';
   if(!turn&&Object.hasOwn(moves,i)){b.textContent='+';b.disabled=false;b.onclick=()=>move(i)}
 });
 const [a,b]=[0,1].map(k=>colors.filter(c=>c===k).length);
 msg.textContent='Bleu '+a+' · Rouge '+b+' — '+(node<0?(a===b?'Égalité':a>b?'Victoire !':'Défaite'):turn?'Tour de l’agent':'Ton tour');
 if(turn&&node>=0)timer=setTimeout(()=>move(game.nodes[node][bot.selectedIndex+1]),350);
}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>reset(+b.dataset.game));
document.querySelector('#restart').onclick=bot.onchange=()=>reset(mode);
reset(mode);
