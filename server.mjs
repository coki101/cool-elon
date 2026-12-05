import http from 'node:http';
import {readFile} from 'node:fs/promises';
import {resolve,extname,sep} from 'node:path';
const root=resolve('public');
const mime={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.webp':'image/webp','.png':'image/png','.ico':'image/x-icon','.svg':'image/svg+xml'};
const send=(res,status,data)=>{res.writeHead(status,{'Content-Type':'application/json','Cache-Control':'no-store'});res.end(JSON.stringify(data))};
// Validate decoded Solana public-key length, not merely the spelling.
export function validMint(v){if(typeof v!=='string'||! /^[1-9A-HJ-NP-Za-km-z]{32,44}$/.test(v))return false;let n=0n;for(const c of v)n=n*58n+BigInt('123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'.indexOf(c));let b=0;while(n){b++;n>>=8n;}return b+v.match(/^1*/)[0].length===32;}
// Each server instance owns its market cache; tests can inject a deterministic provider.
export function createMarketClient(fetcher=globalThis.fetch){
let cache,inflight;
return async function market(mint){
 if(cache?.mint===mint&&Date.now()-cache.time<30000)return cache.data;
 if(inflight?.mint===mint)return inflight.promise;
 const promise=(async()=>{const r=await fetcher('https://api.dexscreener.com/token-pairs/v1/solana/'+mint,{signal:AbortSignal.timeout(8000)});if(!r.ok)throw Error('Provider unavailable');const pairs=await r.json();if(!Array.isArray(pairs))throw Error('Invalid provider response');const p=pairs.filter(x=>x.chainId==='solana'&&x.baseToken?.address===mint).sort((a,b)=>(b.liquidity?.usd||0)-(a.liquidity?.usd||0))[0];const data=p?{status:'available',price:p.priceUsd??null,marketCap:p.marketCap??null,liquidity:p.liquidity?.usd??null,volume:p.volume?.h24??null,source:p.url,updatedAt:new Date().toISOString()}:{status:'no_pair'};cache={mint,time:Date.now(),data};return data})();inflight={mint,promise};try{return await promise}finally{if(inflight?.promise===promise)inflight=null}
}
}
export function createServer({readConfig=async()=>JSON.parse(await readFile(resolve(root,'config.json'),'utf8')),fetcher=globalThis.fetch}={}){
const market=createMarketClient(fetcher);
return http.createServer(async(req,res)=>{try{const u=new URL(req.url,'http://localhost');if(!['GET','HEAD'].includes(req.method))return send(res,405,{error:'Method not allowed'});if(u.pathname==='/health')return send(res,200,{status:'ok'});if(u.pathname==='/api/market'){const cfg=await readConfig();if(!validMint(cfg.contractAddress))return send(res,200,{status:'pending_launch'});try{return send(res,200,await market(cfg.contractAddress))}catch{return send(res,502,{status:'provider_unavailable'})}}const path=resolve(root,'.'+decodeURIComponent(u.pathname==='/'?'/index.html':u.pathname));if(!path.startsWith(root+sep))return send(res,403,{error:'Forbidden'});const data=await readFile(path);res.writeHead(200,{'Content-Type':mime[extname(path)]||'application/octet-stream','Cache-Control':path.includes(sep+'assets'+sep)?'public, max-age=86400':'no-cache','X-Content-Type-Options':'nosniff'});res.end(req.method==='HEAD'?undefined:data)}catch(e){send(res,['ENOENT','EISDIR'].includes(e.code)?404:500,{error:'Resource unavailable'})}});
}
export const server=createServer();
if(process.argv[1]&&resolve(process.argv[1])===resolve('server.mjs'))server.listen(Number(process.env.PORT)||3000,'0.0.0.0',()=>console.log('COOL listening'));
