const socket = io();
let myRoom = null, myName = "Player", roomData = null, selectedCategory = "All";
const $ = id => document.getElementById(id);
const categories = ["All","Strategy","Battle","Brain","Word","Puzzle","Arcade","Skill"];
$("filters").innerHTML = categories.map(c=>`<button class="${c==="All"?"active":""}" data-filter="${c}">${c}</button>`).join("");
$("filters").addEventListener("click",e=>{
 const b=e.target.closest("[data-filter]"); if(!b)return;
 selectedCategory=b.dataset.filter;
 document.querySelectorAll("[data-filter]").forEach(x=>x.classList.toggle("active",x===b));
 document.querySelectorAll(".game-card").forEach(card=>card.style.display=(selectedCategory==="All"||card.dataset.category===selectedCategory)?"":"none");
});
function notice(msg){$("notice").textContent=msg||""}
$("createBtn").onclick=()=>{myName=$("createName").value.trim()||"Player 1";socket.emit("create_room",{name:myName});notice("Creating your room...")};
$("joinBtn").onclick=()=>{myName=$("joinName").value.trim()||"Player 2";const code=$("roomCode").value.trim();if(!/^\d{6}$/.test(code)){notice("Please enter a valid 6-digit code.");return}socket.emit("join_room",{code,name:myName});notice("Joining room...")};
$("copyBtn").onclick=()=>{if(myRoom)navigator.clipboard.writeText(myRoom).then(()=>notice("Room code copied!")).catch(()=>notice("Room code: "+myRoom))};
socket.on("error_message",d=>notice(d.message));
socket.on("room_update",d=>{roomData=d;myRoom=d.code;renderRoom(d);notice("")});
function renderRoom(d){
 $("roomPanel").classList.remove("hidden");$("roomCodeView").textContent=d.code;
 $("players").innerHTML=d.players.map(p=>`<span class="player-chip">👤 ${escapeHtml(p)}</span>`).join("");
 $("roomStatus").textContent=d.players.length<2?"Waiting for your friend. Share the room code!":`Connected: ${d.players.length}/2 players`;
 const area=$("gameArea");
 if(!d.game){
  area.innerHTML=`<h3>Choose a game to start</h3><p class="muted">Select any game card below. Both players will enter the same challenge.</p>`;
  return;
 }
 const gameName=document.querySelector(`[data-game="${d.game}"]`)?.querySelector(".game-name")?.textContent||"Game";
 const scoreRows=Object.entries(d.scores).map(([sid,score],i)=>`<span class="score">Player ${i+1}: <b>${score} XP</b></span>`).join("");
 let html=`<div class="panel-title"><h3>${gameName} · Round ${d.round}</h3><span class="live">${d.status==="playing"?"● IN PROGRESS":"● ROUND COMPLETE"}</span></div><div class="scoreboard">${scoreRows}</div>`;
 if(d.status==="round_done"){
  html+=`<p class="result-line">Round complete! ${Object.keys(d.results).length} player(s) submitted.</p><div class="answer-row"><button class="primary" id="nextRound">Next round</button></div>`;
 } else {
  const already=Object.keys(d.results||{}).length;
  const challenge=d.challenge||{};
  html+=`<p class="muted">Both players submit an answer. Correct answers earn 10 XP.</p><div class="game-prompt">${escapeHtml(challenge.question||"Get ready!")}</div>`;
  if(challenge.type==="choice"){
   html+=`<div class="answer-row">${(challenge.options||[]).map(o=>`<button class="choice" data-answer="${escapeHtml(o)}">${escapeHtml(o)}</button>`).join("")}</div>`;
  } else {
   html+=`<div class="answer-row"><input id="answerInput" placeholder="Type your answer..." autocomplete="off"><button id="submitAnswer" class="primary" style="width:auto">Submit</button></div>`;
  }
  html+=`<p class="hint">Hint: ${escapeHtml(challenge.hint||"Try your best.")}</p><p class="result-line">${already} player(s) have submitted. Your answer is private until the round ends.</p>`;
 }
 area.innerHTML=html;
 const submit=answer=>socket.emit("submit_answer",{code:myRoom,answer});
 area.querySelectorAll("[data-answer]").forEach(b=>b.onclick=()=>submit(b.dataset.answer));
 if($("submitAnswer"))$("submitAnswer").onclick=()=>{const v=$("answerInput").value.trim();if(v)submit(v)};
 if($("answerInput"))$("answerInput").addEventListener("keydown",e=>{if(e.key==="Enter")$("submitAnswer").click()});
 if($("nextRound"))$("nextRound").onclick=()=>socket.emit("next_round",{code:myRoom});
}
document.querySelectorAll(".game-card").forEach(card=>card.addEventListener("click",()=>{
 if(!myRoom){notice("First create a room or join your friend's room.");$("roomPanel").scrollIntoView({behavior:"smooth"});return}
 socket.emit("start_game",{code:myRoom,game:card.dataset.game});
 $("roomPanel").scrollIntoView({behavior:"smooth"});
}));
function escapeHtml(s){return String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
