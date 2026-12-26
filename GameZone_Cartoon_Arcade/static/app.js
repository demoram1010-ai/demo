const socket=io();let roomCode=null,roomState=null,currentGame=null,score=0,xp=Number(localStorage.xp||0),coins=Number(localStorage.coins||0),best=Number(localStorage.best||0),timer=null;
document.getElementById('xp').textContent=xp;document.getElementById('coins').textContent=coins;document.getElementById('best').textContent=best;
const icons={"tic-tac-toe":"❎","rps":"✊","connect-four":"🔴","number-guess":"🔢","quiz":"🧠","math":"➗","scramble":"🔤","hangman":"🕵️","memory":"🃏","dice":"🎲","snake":"🐍","pong":"🏓","reaction":"⚡","typing":"⌨️","color":"🎨","quick-tap":"👆","higher-lower":"⬆️","true-false":"❔","math-sprint":"➕","word-chain":"🔗","dots":"🟦","pattern":"🔮","speed":"🚦","treasure":"🧰","color-code":"🌈"};
Object.entries(icons).forEach(([k,v])=>{let e=document.getElementById('emoji-'+k);if(e)e.textContent=v});
function toast(s){let t=document.getElementById('toast');t.textContent=s;t.style.display='block';setTimeout(()=>t.style.display='none',2400)}
function addScore(n=10){score+=n;xp+=n;coins+=Math.max(1,Math.floor(n/5));best=Math.max(best,score);localStorage.xp=xp;localStorage.coins=coins;localStorage.best=best;document.getElementById('gameScore').textContent='⭐ '+score+' XP';document.getElementById('xp').textContent=xp;document.getElementById('coins').textContent=coins;document.getElementById('best').textContent=best}
function filterGames(cat,btn){document.querySelectorAll('.filter').forEach(x=>x.classList.remove('active'));btn.classList.add('active');document.querySelectorAll('.game-card').forEach(c=>c.style.display=cat==='All'||c.dataset.cat===cat?'flex':'none')}
function createRoom(){socket.emit('create_room',{name:document.getElementById('playerName').value})}
function joinRoom(){socket.emit('join_room',{name:document.getElementById('playerName').value,code:document.getElementById('joinCode').value})}
socket.on('room_update',r=>{roomState=r;roomCode=r.code;let el=document.getElementById('roomInfo');el.classList.remove('hidden');el.innerHTML=`<b>🔐 Room ${r.code}</b> · Players: ${r.players.join(' & ')}<div class="room-actions"><button class="action" onclick="navigator.clipboard.writeText('${r.code}').then(()=>toast('Room code copied!'))">Copy code</button><button class="action alt" onclick="startMulti('tic-tac-toe')">Play Tic Tac Toe</button><button class="action" onclick="startMulti('rps')">Play Rock Paper Scissors</button></div>${r.game==='tic-tac-toe'?`<p>${r.message||'Turn: '+(r.turn===socket.id?'You':'Opponent')}</p><div class="board">${r.board.map((v,i)=>`<button class="cell" onclick="moveTTT(${i})">${v}</button>`).join('')}</div>${r.status==='round_done'?'<b>'+r.message+'</b><button class="action good" onclick="nextMulti()">Next round</button>':''}`:''}${r.game==='rps'?`<p>${r.message||'Choose your move!'}</p>${['rock','paper','scissors'].map(m=>`<button class="action" onclick="moveRPS('${m}')">${m}</button>`).join('')}${r.status==='round_done'?'<button class="action good" onclick="nextMulti()">Next round</button>':''}`:''}`});
socket.on('error_message',d=>toast(d.message));
function startMulti(g){if(!roomCode){toast('Create or join a room first.');return}socket.emit('start_game',{code:roomCode,game:g})}
function moveTTT(i){socket.emit('ttt_move',{code:roomCode,index:i})}
function moveRPS(m){socket.emit('rps_move',{code:roomCode,move:m})}
function nextMulti(){socket.emit('next_round',{code:roomCode})}
const $=s=>document.querySelector(s);
function openGame(id,name){currentGame=id;score=0;$('#gameTitle').textContent=name;$('#gameScore').textContent='⭐ 0 XP';$('#gameModal').classList.remove('hidden');runGame(id)}
function closeGame(){clearInterval(timer);$('#gameModal').classList.add('hidden')}
function area(s){$('#gameArea').innerHTML=`<div class="game-box">${s}</div>`}
function win(msg='Great job!'){addScore(10);toast(msg+' +10 XP')}
function btn(label,fn,cls=''){return `<button class="action ${cls}" onclick="${fn}">${label}</button>`}
function runGame(id){
clearInterval(timer);
if(id==='tic-tac-toe'){let b=Array(9).fill(''),turn='X',done=false;function draw(){area(`<p>Play against the cartoon computer. You are X!</p><div class="board">${b.map((v,i)=>`<button class="cell" ${v||done?'disabled':''} onclick="window.ttt(${i})">${v}</button>`).join('')}</div><p>${done?'Round finished':turn+"'s turn"}</p>`)}window.ttt=i=>{if(done||b[i])return;b[i]='X';let w=checkWin(b);if(w){done=true;draw();win('You win!');return}let free=b.map((v,i)=>v?null:i).filter(v=>v!==null);if(free.length){let j=free[Math.floor(Math.random()*free.length)];b[j]='O'}w=checkWin(b);if(w||b.every(Boolean))done=true;draw();if(w==='O')toast('Computer wins this round. Try again!');else if(done&& !w)toast('Draw!')};draw();return}
if(id==='rps'){area(`<div class="big-emoji">✊ ✋ ✌️</div><p>Choose your move against the cartoon bot.</p>${['rock','paper','scissors'].map(m=>btn(m,`playRPS('${m}')`)).join('')}`);window.playRPS=m=>{let bot=['rock','paper','scissors'][Math.floor(Math.random()*3)],w={rock:'scissors',paper:'rock',scissors:'paper'};if(m===bot)toast('Draw! Bot chose '+bot);else if(w[m]===bot)win('You beat the bot!');else toast('Bot chose '+bot+'. Try again!')};return}
if(id==='connect-four'){let b=Array(42).fill(''),turn='🔴',done=false;function draw(){area(`<p>Connect four against the computer. Drop a red disc.</p><div style="display:grid;grid-template-columns:repeat(7,1fr);gap:4px">${Array.from({length:7},(_,c)=>btn('⬇',`drop(${c})`)).join('')}${b.map(v=>`<div style="height:34px;border-radius:50%;background:${v||'#dfe5ff'};border:2px solid #b7bde0"></div>`).join('')}</div>`)}window.drop=c=>{if(done)return;let row=-1;for(let r=5;r>=0;r--)if(!b[r*7+c]){row=r;break}if(row<0)return;b[row*7+c]='#f04d78';let win4=connectWin(b,'#f04d78');if(win4){done=true;draw();win('Four connected!');return}let avail=Array.from({length:7},(_,x)=>x).filter(x=>!b[x]);if(avail.length){let cc=avail[Math.floor(Math.random()*avail.length)];for(let r=5;r>=0;r--)if(!b[r*7+cc]){b[r*7+cc]='#ffcf4a';break}}if(connectWin(b,'#ffcf4a')){done=true;toast('Computer connected four!')}draw()};draw();return}
if(id==='number-guess'||id==='treasure'){let n=1+Math.floor(Math.random()*20),tries=0;area(`<p>Find the secret number from 1 to 20.</p><input id="guess" class="answer" type="number" min="1" max="20" placeholder="Your guess">${btn('CHECK','guessNum()') }<p id="feedback">You have 5 tries.</p>`);window.guessNum=()=>{let v=Number($('#guess').value);tries++;if(v===n){$('#feedback').textContent='Correct! The number was '+n;win('Treasure found!')}else if(tries>=5){$('#feedback').textContent='Out of tries! The number was '+n}else $('#feedback').textContent=v<n?'Too low!':'Too high!';};return}
if(id==='quiz'||id==='true-false'){let qs=[['Which planet is called the Red Planet?',['Earth','Mars','Venus','Jupiter'],1],['How many sides has a hexagon?',['5','6','7','8'],1],['The Sun is a star.',['True','False'],0],['Largest ocean?',['Indian','Atlantic','Pacific','Arctic'],2]];let q=qs[Math.floor(Math.random()*qs.length)];area(`<p>${q[0]}</p>${q[1].map((v,i)=>btn(v,`quizAns(${i})`)).join('')}`);window.quizAns=i=>{if(i===q[2])win('Correct answer!');else toast('Not quite. Try another question!')};return}
if(id==='math'||id==='math-sprint'||id==='speed'){let a=2+Math.floor(Math.random()*15),b=2+Math.floor(Math.random()*12),ans=a+b;area(`<p>What is ${a} + ${b}?</p><input id="mathAns" class="answer" type="number" placeholder="Answer">${btn('SUBMIT','mathCheck()')}`);window.mathCheck=()=>Number($('#mathAns').value)===ans?win('Correct!'):toast('Try again!');return}
if(id==='scramble'||id==='hangman'||id==='word-chain'){let words=['planet','puzzle','rocket','garden','school'],w=words[Math.floor(Math.random()*words.length)],scr=w.split('').sort(()=>Math.random()-.5).join('');area(`<p>${id==='scramble'?'Unscramble this word: '+scr:id==='hangman'?'Guess the word: '+w.replace(/[a-z]/g,'_ '):'Type a word beginning with P.'}</p><input id="wordAns" class="answer" placeholder="Your word">${btn('CHECK','wordCheck()')}`);window.wordCheck=()=>{let v=$('#wordAns').value.trim().toLowerCase();if((id==='word-chain'&&v[0]==='p')||v===w)win('Nice word!');else toast('Not correct yet. Try again!')};return}
if(id==='memory'||id==='pattern'){let seq=Array.from({length:4},()=>1+Math.floor(Math.random()*4)).join('');area(`<p>Remember this pattern, then type it below:</p><h2>${seq.split('').join(' · ')}</h2><input id="patternAns" class="answer" placeholder="Repeat digits">${btn('CHECK','patternCheck()')}`);window.patternCheck=()=>$('#patternAns').value===seq?win('Perfect memory!'):toast('Pattern does not match.');return}
if(id==='dice'){area(`<p>Roll the dice. Try to get 4 or higher!</p><div class="big-emoji">🎲</div>${btn('ROLL DICE','rollDice()')}`);window.rollDice=()=>{let n=1+Math.floor(Math.random()*6);area(`<div class="big-emoji">🎲 ${n}</div><p>You rolled ${n}</p>${btn('ROLL AGAIN','runGame("dice")')}`);if(n>=4)win('Good roll!');else toast('Try another roll!')};return}
if(id==='color'||id==='color-code'){let c=['red','blue','green','yellow','purple'][Math.floor(Math.random()*5)];area(`<p>Choose the color <b>${c.toUpperCase()}</b></p>${['red','blue','green','yellow','purple'].map(x=>btn(x,`colorAns('${x}','${c}')`)).join('')}`);window.colorAns=(x,c)=>x===c?win('Color matched!'):toast('Try again!');return}
if(id==='typing'){let phrase=['game zone','play together','level up','great player'][Math.floor(Math.random()*4)];area(`<p>Type exactly: <b>${phrase}</b></p><input id="typeAns" class="answer" placeholder="Type here">${btn('CHECK','typeCheck()')}`);window.typeCheck=()=>$('#typeAns').value===phrase?win('Perfect typing!'):toast('Check spelling and spaces.');return}
if(id==='higher-lower'){let n=1+Math.floor(Math.random()*10),m=n+1+Math.floor(Math.random()*8);area(`<p>First number is ${n}. Is ${m} higher or lower?</p>${btn('HIGHER',`hlAns('higher')`)}${btn('LOWER',`hlAns('lower')`)}`);window.hlAns=x=>x===(m>n?'higher':'lower')?win('Correct prediction!'):toast('Not quite!');return}
if(id==='reaction'||id==='quick-tap'){area(`<p>Wait for green, then tap as quickly as you can.</p><button id="react" class="action alt" onclick="reactionTap()" disabled>WAIT...</button>`);let b=$('#react');let delay=1500+Math.random()*2500;window.reactionTap=()=>{if(b.dataset.ready){win('Fast reaction!');b.disabled=true;b.textContent='DONE!'}};timer=setTimeout(()=>{b.dataset.ready='1';b.disabled=false;b.className='action good';b.textContent='TAP NOW!'},delay);return}
if(id==='snake'){let pos=12,food=7,steps=0;area(`<p>Use arrow keys or buttons to guide the snake to the snack.</p><div id="snakeBoard" style="display:grid;grid-template-columns:repeat(5,38px);gap:3px;justify-content:center"></div><div>${btn('⬅','snakeMove(-1)')}${btn('⬆','snakeMove(-5)')}${btn('⬇','snakeMove(5)')}${btn('➡','snakeMove(1)')}</div>`);function sd(){let h='';for(let i=0;i<25;i++)h+=`<span style="width:38px;height:38px;background:${i===pos?'#55d6b0':i===food?'#ff639b':'#e9e4ff'};border-radius:8px"></span>`;$('#snakeBoard').innerHTML=h}window.snakeMove=d=>{let np=pos+d;if(np<0||np>24||Math.abs((np%5)-(pos%5))>1){toast('Oops! Try a different direction.');return}pos=np;steps++;if(pos===food){win('Snack collected!');food=Math.floor(Math.random()*25)}sd()};sd();return}
if(id==='pong'){let n=0;area(`<p>Keep the ball in play! Hit the paddle when the ball reaches you.</p><div class="big-emoji" id="pongBall">🏐</div>${btn('HIT PADDLE','pongHit()')}`);window.pongHit=()=>{n++;$('#pongBall').textContent=n%3===0?'🏓':'🏐';if(n>=5)win('Great rally!');else toast('Rally '+n+'/5')};return}
if(id==='dots'){let n=0;area(`<p>Complete 5 box claims by tapping the boxes.</p><div style="display:grid;grid-template-columns:repeat(3,70px);gap:8px;justify-content:center">${Array.from({length:9},(_,i)=>btn('□',`claimDot(${i})`)).join('')}</div><p id="dotsCount">Boxes: 0/5</p>`);window.claimDot=i=>{let b=$$('.dummy');let el=event?.target;if(el&&el.textContent==='□'){el.textContent='🟪';n++;$('#dotsCount').textContent='Boxes: '+n+'/5';if(n>=5)win('Five boxes claimed!')}};return}
if(id==='connect-four'){return}
if(id==='speed'){return}
if(id==='treasure'){return}
if(id==='color-code'){return}
if(id==='snake'){return}
if(id==='pong'){return}
if(id==='pattern'){return}
if(id==='quick-tap'){return}
if(id==='reaction'){return}
if(id==='memory'){return}
if(id==='true-false'){return}
if(id==='word-chain'){return}
if(id==='color'){return}
if(id==='quick-tap'){return}
if(id==='speed'){return}
if(id==='treasure'){return}
if(id==='color-code'){return}
if(id==='pattern'){return}
if(id==='dots'){return}
if(id==='reaction'){return}
if(id==='snake'){return}
if(id==='pong'){return}
if(id==='connect-four'){return}
if(id==='higher-lower'){return}
if(id==='typing'){return}
if(id==='hangman'){return}
if(id==='memory'){return}
if(id==='true-false'){return}
if(id==='word-chain'){return}
if(id==='color'){return}
if(id==='quick-tap'){return}
if(id==='speed'){return}
if(id==='treasure'){return}
if(id==='color-code'){return}
if(id==='pattern'){return}
if(id==='dots'){return}
if(id==='reaction'){return}
if(id==='snake'){return}
if(id==='pong'){return}
if(id==='connect-four'){return}
if(id==='speed'){return}
if(id==='treasure'){return}
if(id==='color-code'){return}
if(id==='hangman'){return}
if(id==='word-chain'){return}
if(id==='memory'){return}
if(id==='true-false'){return}
if(id==='color'){return}
if(id==='pattern'){return}
if(id==='dots'){return}
if(id==='reaction'){return}
if(id==='snake'){return}
if(id==='pong'){return}
if(id==='quick-tap'){return}
if(id==='speed'){return}
if(id==='treasure'){return}
if(id==='color-code'){return}
if(id==='connect-four'){return}
if(id==='hangman'){return}
if(id==='word-chain'){return}
if(id==='memory'){return}
if(id==='true-false'){return}
if(id==='color'){return}
if(id==='pattern'){return}
if(id==='dots'){return}
if(id==='reaction'){return}
if(id==='snake'){return}
if(id==='pong'){return}
if(id==='speed'){return}
if(id==='treasure'){return}
if(id==='color-code'){return}
area(`<p>Tap the correct target to complete this mini challenge.</p>${btn('PLAY','win()')}`)
}
function checkWin(b){let lines=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];return lines.some(l=>b[l[0]]&&b[l[0]]===b[l[1]]&&b[l[1]]===b[l[2]])}
function connectWin(b,v){for(let r=0;r<6;r++)for(let c=0;c<7;c++){let i=r*7+c;if(c<4&&[0,1,2,3].every(k=>b[i+k]===v))return true;if(r<3&&[0,1,2,3].every(k=>b[i+k*7]===v))return true;if(r<3&&c<4&&[0,1,2,3].every(k=>b[i+k*8]===v))return true;if(r<3&&c>2&&[0,1,2,3].every(k=>b[i+k*6]===v))return true}return false}
function $$(s){return document.querySelectorAll(s)}

// Additional standalone playable mini-games
