try{(function(){var e=typeof window<`u`?window:typeof global<`u`?global:typeof globalThis<`u`?globalThis:typeof self<`u`?self:{},t=new e.Error().stack;t&&(e._sentryDebugIds=e._sentryDebugIds||{},e._sentryDebugIds[t]=`e7fa13c6-54de-41e0-8ff4-dadcf4b22551`,e._sentryDebugIdIdentifier=`sentry-dbid-e7fa13c6-54de-41e0-8ff4-dadcf4b22551`)})()}catch{}import{$d as e,Ep as t,Hf as n,If as r,Jd as i,Kd as a,Od as o,Xd as s,Xf as c,Yd as l,ap as u,bf as d,ef as f,jp as p,nf as m,pp as h,qd as g,sf as _}from"./vendor-B-Det8BL.js";import{$n as v,Qn as y,Tx as b,VM as x,Wb as S,YC as C,_N as w,_x as T,aM as E,gf as D,iP as O,lP as k,oP as A,tN as j,vP as M}from"./app-CnCXBz45.js";import{t as N}from"./Modal-uiovpb2a.js";_(),n(),h();var P={key:0},F={class:`mb-s`},I={class:`mb-s`},L={class:`action-buttons`},R=`import`,z=k(m({__name:`ChatEmbedModal`,props:{modalBus:{default:()=>w()}},setup(n){let m=n,h=M(),_=C(),w=D(),k=c([{label:`CDN Embed`,value:`cdn`},{label:`Vue Embed`,value:`vue`},{label:`React Embed`,value:`react`},{label:`Other`,value:`other`}]),z=c(`cdn`),B=a(()=>{for(let e of[S,T]){let t=w.value.allNodes.find(t=>t.type===e);if(t){if(e===`@n8n/n8n-nodes-langchain.chatTrigger`&&!t.parameters.public)continue;return{type:e,node:t}}}return null}),V=a(()=>{let e=`${_.webhookUrl}${B.value?`/${B.value.node.webhookId}`:``}`;return B.value?.type===`@n8n/n8n-nodes-langchain.chatTrigger`?`${e}/chat`:e});function H(e,t=`	`){return e.split(`
`).map(e=>`${t}${e}`).join(`
`)}let U=a(()=>({import:`${R} '@n8n/chat/style.css';
${R} { createChat } from '@n8n/chat';`,createChat:`createChat({
	webhookUrl: '${V.value}'
});`,install:`npm install @n8n/chat`})),W=a(()=>`<link href="https://cdn.jsdelivr.net/npm/@n8n/chat/dist/style.css" rel="stylesheet" />
<script type="module">
${R} { createChat } from 'https://cdn.jsdelivr.net/npm/@n8n/chat/dist/chat.bundle.es.js';

${U.value.createChat}
<\/script>`),G=a(()=>`<script lang="ts" setup>
${R} { onMounted } from 'vue';
${U.value.import}

onMounted(() => {
${H(U.value.createChat)}
});
<\/script>`),K=a(()=>`${R} { useEffect } from 'react';
${U.value.import}

export const App = () => {
	useEffect(() => {
${H(U.value.createChat,`		`)}
	}, []);

	return (<div></div>);
};

<\/script>`),q=a(()=>`${U.value.import}

${U.value.createChat}`);function J(){m.modalBus.emit(`close`)}return(a,c)=>(d(),i(N,{"max-width":`960px`,title:u(h).baseText(`chatEmbed.title`),"event-bus":n.modalBus,name:u(b),center:!0},{content:r(()=>[g(`div`,{class:t(a.$style.container)},[f(u(E),{modelValue:z.value,"onUpdate:modelValue":c[0]||=e=>z.value=e,options:k.value},null,8,[`modelValue`,`options`]),z.value===`cdn`?l(``,!0):(d(),s(`div`,P,[g(`div`,F,[f(u(O),null,{default:r(()=>[e(p(u(h).baseText(`chatEmbed.install`)),1)]),_:1})]),f(v,{"model-value":U.value.install,"is-read-only":``},null,8,[`model-value`])])),g(`div`,I,[f(u(O),null,{default:r(()=>[f(u(o),{keypath:`chatEmbed.paste.${z.value}`,scope:`global`},{code:r(()=>[g(`code`,null,p(u(h).baseText(`chatEmbed.paste.${z.value}.file`)),1)]),_:1},8,[`keypath`])]),_:1})]),z.value===`cdn`?(d(),i(v,{key:1,"model-value":W.value,"is-read-only":``},null,8,[`model-value`])):l(``,!0),z.value===`vue`?(d(),i(v,{key:2,"model-value":G.value,"is-read-only":``},null,8,[`model-value`])):l(``,!0),z.value===`react`?(d(),i(y,{key:3,"model-value":K.value,"is-read-only":``},null,8,[`model-value`])):l(``,!0),z.value===`other`?(d(),i(y,{key:4,"model-value":q.value,"is-read-only":``},null,8,[`model-value`])):l(``,!0),f(u(O),null,{default:r(()=>[e(p(u(h).baseText(`chatEmbed.packageInfo.description`))+` `,1),f(u(j),{href:u(h).baseText(`chatEmbed.url`),"new-window":``,bold:``},{default:r(()=>[e(p(u(h).baseText(`chatEmbed.packageInfo.link`)),1)]),_:1},8,[`href`])]),_:1}),f(u(x),{class:`mt-s`},{default:r(()=>[e(p(u(h).baseText(`chatEmbed.chatTriggerNode`)),1)]),_:1})],2)]),footer:r(()=>[g(`div`,L,[f(u(A),{float:`right`,label:u(h).baseText(`chatEmbed.close`),onClick:J},null,8,[`label`])])]),_:1},8,[`title`,`event-bus`,`name`]))}}),[[`__cssModules`,{$style:{container:`_container_9huyq_1`}}]]);export{z as default};