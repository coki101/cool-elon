import {test} from 'node:test';
import assert from 'node:assert/strict';
import {validMint,createServer} from '../server.mjs';

const mint='So11111111111111111111111111111111111111112';
test('Solana address validation',()=>{
  assert.equal(validMint(mint),true);
  assert.equal(validMint('11111111111111111111111111111111'),true);
  assert.equal(validMint('111111111111111111111111111111111'),false);
  assert.equal(validMint('bad'),false);
});
// Test fixtures never read the production CA or contact a live provider.
async function withServer(options,check){
  const server=createServer(options);
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  try{await check('http://127.0.0.1:'+server.address().port)}
  finally{await new Promise(resolve=>server.close(resolve))}
}
test('health, pages and prelaunch market',async()=>{
  await withServer({readConfig:async()=>({contractAddress:''}),fetcher:async()=>assert.fail('Provider should not be called before launch')},async base=>{
    assert.equal((await fetch(base+'/health')).status,200);
    assert.equal((await fetch(base+'/')).status,200);
    assert.equal((await (await fetch(base+'/api/market')).json()).status,'pending_launch');
    assert.equal((await fetch(base+'/missing')).status,404);
    assert.equal((await fetch(base+'/assets/mascot.webp')).status,200);
  });
});
test('launched token returns available data from the highest-liquidity matching pair',async()=>{
  let calls=0;
  const pair=(liquidity,price)=>({chainId:'solana',baseToken:{address:mint},priceUsd:price,liquidity:{usd:liquidity},marketCap:50000,volume:{h24:2000},url:'https://dexscreener.com/solana/example'});
  await withServer({readConfig:async()=>({contractAddress:mint}),fetcher:async url=>{
    calls++;assert.equal(url,'https://api.dexscreener.com/token-pairs/v1/solana/'+mint);
    return new Response(JSON.stringify([pair(10,'0.01'),pair(5000,'0.02'),{...pair(999999,'99'),baseToken:{address:'different'}}]));
  }},async base=>{
    const r=await fetch(base+'/api/market');assert.equal(r.status,200);
    const data=await r.json();assert.equal(data.status,'available');assert.equal(data.price,'0.02');assert.equal(data.liquidity,5000);
    assert.equal((await (await fetch(base+'/api/market')).json()).status,'available');assert.equal(calls,1);
  });
});
test('valid CA without indexed pair returns no_pair',async()=>{
  await withServer({readConfig:async()=>({contractAddress:mint}),fetcher:async()=>new Response('[]')},async base=>{
    const r=await fetch(base+'/api/market');assert.equal(r.status,200);assert.equal((await r.json()).status,'no_pair');
  });
});
test('provider failure is handled without crashing the service',async()=>{
  await withServer({readConfig:async()=>({contractAddress:mint}),fetcher:async()=>new Response('',{status:503})},async base=>{
    const r=await fetch(base+'/api/market');assert.equal(r.status,502);assert.equal((await r.json()).status,'provider_unavailable');assert.equal((await fetch(base+'/health')).status,200);
  });
});
