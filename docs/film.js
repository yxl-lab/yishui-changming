'use strict';
const find = selector => document.querySelector(selector);
const all = selector => Array.from(document.querySelectorAll(selector));
const menu = find('#menu'), nav = find('#nav');
function showMenu(on){
  menu.setAttribute('aria-expanded',String(on));
  menu.setAttribute('aria-label',on?'收起导航':'展开导航');
  nav.classList.toggle('open',on);
}
menu.onclick=()=>showMenu(!nav.classList.contains('open'));
document.addEventListener('click',e=>{ if(!menu.contains(e.target))showMenu(false); });
document.addEventListener('keydown',e=>{
  if(e.key==='Escape' && nav.classList.contains('open')){showMenu(false);menu.focus();}
});
const slides=all('.landscapes img');
const names=['福海灯影','石桥听桨','方壶胜境','水上晨光'];
let shown=0;
function move(delta){
  shown=(shown+slides.length+delta)%slides.length;
  slides.forEach((slide,i)=>slide.classList.toggle('shown',i===shown));
  find('.viewname').textContent=names[shown];
  find('.count em').textContent=String(shown+1).padStart(2,'0');
  find('.count i').style.setProperty('--end',(shown+1)*100/slides.length+'%');
}
find('.prev').onclick=()=>move(-1);
find('.next').onclick=()=>move(1);
const range = find('.compare input');
function compare(){
  range.parentElement.style.setProperty('--split',range.value+'%');
  range.setAttribute('aria-valuetext','盛景 '+range.value+'%，遗址 '+(100-range.value)+'%');
}
range.addEventListener('input',compare);
compare();
const player=find('#player'), video=find('video'), toc=find('.toc'), links=all('.chapters [data-time]');
const cue=links.map(item=>Number(item.dataset.time));
let pending=null;
let current=-1;
const controls=links.map((item,i)=>{
  const button=document.createElement('button');
  button.textContent=item.querySelector('h3').lastChild.textContent;
  button.onclick=()=>screenFilm(cue[i]);
  toc.append(button);
  return button;
});
function reflectPosition(){
  const time=pending??video.currentTime;
  const which=cue.reduce((s,t,i)=>time>=t?i:s,0);
  if(current===which)return;
  current=which;
  controls.forEach((el,i)=>el.setAttribute('aria-current',String(i===which)));
  if(toc.scrollWidth>toc.clientWidth){
    const el=controls[which];
    toc.scrollLeft=el.offsetLeft-toc.offsetLeft+el.offsetWidth/2-toc.clientWidth/2;
  }
}
function jump(){
  if(pending!==null && video.readyState>=1){
    video.currentTime=pending;
    pending=null;
  }
  reflectPosition();
}
function screenFilm(time){
  pending=time;
  if(!player.open)player.showModal();
  if(video.error)video.load();
  jump();
  video.play().catch(()=>{if(video.error)find('.error').hidden=false;});
}
all('[data-time]').forEach(a=>a.addEventListener('click',e=>{
  if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||typeof player.showModal!=='function')return;
  e.preventDefault();
  screenFilm(Number(a.dataset.time));
}));
video.addEventListener('loadedmetadata',jump);
video.addEventListener('timeupdate',reflectPosition);
video.addEventListener('playing',()=>{find('.error').hidden=true;});
video.addEventListener('error',()=>{find('.error').hidden=false;});
video.querySelector('source').addEventListener('error',()=>{find('.error').hidden=false;});
find('.close').onclick=()=>player.close();
player.addEventListener('click',e=>{
  if(e.target!==player)return;
  const r=player.getBoundingClientRect();
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)player.close();
});
player.addEventListener('close',()=>{video.pause();pending=null;});
if(location.hash==='#watch')screenFilm(0);
