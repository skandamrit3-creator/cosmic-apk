(()=>{"use strict";
if(window.COSMIC_MYRAA_INTEGRATION)return;
function install(){
 if(document.getElementById("cosmicMyraaNav"))return;
 const sidebar=document.querySelector(".sidebar");
 const nav=document.createElement("button");
 nav.id="cosmicMyraaNav";nav.type="button";nav.className="nav-btn";
 nav.innerHTML='<span aria-hidden="true">✦</span><b>MYRAA</b>';
 nav.title="Open MYRAA inside COSMIC AI";nav.setAttribute("aria-label","Open MYRAA assistant");
 const overlay=document.createElement("section");
 overlay.id="cosmicMyraaOverlay";overlay.setAttribute("role","dialog");overlay.setAttribute("aria-modal","true");
 overlay.setAttribute("aria-label","COSMIC AI MYRAA assistant");overlay.hidden=true;
 overlay.innerHTML='<header class="cosmic-myraa-head"><div class="cosmic-myraa-brand"><span class="cosmic-myraa-mark">✦</span><div><strong>MYRAA</strong><small> COSMIC AI · LIVE ASSISTANT</small></div></div><div class="cosmic-myraa-actions"><span id="cosmicMyraaConnection">READY</span><button id="cosmicMyraaClose" type="button" aria-label="Close MYRAA">Close ✕</button></div></header><iframe id="cosmicMyraaFrame" title="MYRAA assistant" allow="microphone; camera; autoplay; clipboard-read; clipboard-write" referrerpolicy="same-origin"></iframe>';
 const css=document.createElement("style");
 css.textContent=`
 #cosmicMyraaOverlay{position:fixed;inset:62px 0 0 82px;z-index:99970;background:#070817;display:none;grid-template-rows:58px minmax(0,1fr);overflow:hidden}
 #cosmicMyraaOverlay.open{display:grid}
 .cosmic-myraa-head{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:0 16px;background:rgba(10,7,31,.97);border-bottom:1px solid rgba(139,92,246,.42);color:#fff}
 .cosmic-myraa-brand{display:flex;align-items:center;gap:10px}.cosmic-myraa-mark{width:34px;height:34px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#22d3ee,#8b5cf6);font-size:20px}
 .cosmic-myraa-brand strong{display:block;letter-spacing:2px;font-size:14px}.cosmic-myraa-brand small{display:block;color:#a5b4fc;font-size:9px;letter-spacing:1.6px;margin-top:2px}
 .cosmic-myraa-actions{display:flex;align-items:center;gap:12px}.cosmic-myraa-actions>span{font-size:10px;letter-spacing:1px;color:#67e8f9}
 #cosmicMyraaClose{border:1px solid rgba(167,139,250,.5);background:#211642;color:#fff;border-radius:10px;padding:9px 13px;font-weight:700}
 #cosmicMyraaFrame{display:block;width:100%;height:100%;border:0;background:#080b16}
 @media(max-width:1050px){#cosmicMyraaOverlay{left:66px}}
 @media(max-width:620px){#cosmicMyraaOverlay{left:0;top:62px}.cosmic-myraa-brand small{display:none}.cosmic-myraa-actions>span{display:none}}
 `;
 document.head.append(css);document.body.append(overlay);
 if(sidebar)sidebar.append(nav);else{const top=document.querySelector(".topbar");(top||document.body).append(nav);nav.style.cssText="padding:9px 14px;border-radius:10px;background:#6549c7;color:white;font-weight:700"}
 const frame=overlay.querySelector("#cosmicMyraaFrame"),close=overlay.querySelector("#cosmicMyraaClose"),status=overlay.querySelector("#cosmicMyraaConnection");
 let loaded=false;
 function open(){overlay.hidden=false;overlay.classList.add("open");document.documentElement.style.overflow="hidden";if(!loaded){frame.src="/myraa";loaded=true}nav.classList.add("active");close.focus()}
 function shut(){overlay.classList.remove("open");overlay.hidden=true;document.documentElement.style.overflow="";nav.classList.remove("active");nav.focus()}
 nav.addEventListener("click",open);close.addEventListener("click",shut);
 document.addEventListener("keydown",e=>{if(e.key==="Escape"&&!overlay.hidden)shut()});
 window.addEventListener("message",e=>{if(e.origin!==location.origin||e.source!==frame.contentWindow)return;const d=e.data;if(d?.namespace==="COSMIC_MYRAA_LIVE"&&d.event==="cosmic:live-state")status.textContent=String(d.detail?.state||"READY").toUpperCase()});
 window.COSMIC_MYRAA_INTEGRATION=Object.freeze({open,close:shut,get frame(){return frame},version:"2.0.0"});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",install,{once:true});else install();
})();