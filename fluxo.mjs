// Execução destrutiva apenas para os eventos fictícios que este script cria.
import assert from 'node:assert/strict'
import {setTimeout as wait} from 'node:timers/promises'
const base = 'http://127.0.0.1:' + (process.env.PORT || 8408)
const key = process.env.PARTNER_API_KEY || 'parceiro-local-08'
const stamp = Date.now()
const date = new Date(stamp + 31*86400000).toISOString().slice(0,16)
function browser() {
  let cookie = ''
  return async (path, data, expected = data ? 302 : 200) => {
    const res = await fetch(base+path,{redirect:'manual', headers:{cookie},
      method:data?'POST':'GET', body:data ? new URLSearchParams(data) : undefined})
    if (res.headers.has('set-cookie')) cookie = res.headers.get('set-cookie').split(';')[0]
    const body = await res.text()
    assert.equal(res.status,expected,path+' '+body.slice(0,100))
    return res.headers.get('location') || body
  }
}
async function api(path, data, expected=200, auth=key) {
  const res = await fetch(base+'/api/partner/'+path,{
    method:data?'POST':'GET',headers:{'Content-Type':'application/json',...(auth?{'X-Api-Key':auth}:{})},
    body:JSON.stringify(data)})
  const json = await res.json()
  if (expected) assert.equal(res.status,expected,JSON.stringify(json))
  return expected ? json : res.status
}
// O gateway sorteia o atraso dentro da faixa do brief; o roteiro consulta até o prazo
// do critério (5 s para aprovação rápida, 10 s para painel e cancelamento) em vez de dormir fixo.
async function until(check, ms, label) {
  const end = Date.now() + ms
  for (;;) {
    try { if (await check()) return } catch (error) { if (Date.now() > end) throw error }
    if (Date.now() > end) assert.fail(label + ' não ocorreu em ' + ms + ' ms')
    await wait(250)
  }
}
const confirmed = (t, ms=5000) => until(async()=>(await lookup(t)).status==='confirmed', ms, t.code+' confirmado')
const a=browser(), b=browser(), p=browser(), anon=browser(), seed=browser()
const login = (client,name)=>client('/entrar',{email:name+'@example.com',password:'Catraca!08'})
await login(a,'a')
await login(b,'b')
await login(seed,'p')
async function create(client,num,capacity,price) {
  const data={name:'Som '+stamp+' · '+num,startsAt:date,venue:'Palco Sul',capacity,price}
  const url=await client('/gestao',data)
  const id=url.split('/').pop()
  const find=async()=> (await api('events')).find(e=>e.id===id)
  assert.equal(await find(),undefined)
  assert.ok(!(await anon('/')).includes(data.name))
  if(num===1) await client('/gestao',{...data,startsAt:'2020-01-01T20:00'},422)
  await client(url,{action:'publish'})
  assert.ok((await anon('/')).includes(data.name))
  assert.deepEqual(await find(),{id,name:data.name,startsAt:date+':00-03:00',priceCents:price*100,availableSeats:capacity})
  return {url,id,data,find,client}
}
const lookup=t=>api('tickets/'+t.ticketId)
const card=n=>'400000000000000'+n
const payload=n=>({cardNumber:card(n),buyerEmail:'cliente@example.com'})
const path=e=>'events/'+e.id+'/purchases'
async function buy(e,n){
  const t=await api(path(e),payload(n),202)
  assert.equal(t.status,'pending')
  assert.ok(t.ticketId && t.code)
  return t
}
async function panel(e,...values){
  const html=await e.client(e.url)
  ;['Confirmados','Pendentes','Check-ins','Vagas disponíveis','Receita','Estornados'].forEach((k,i)=>{
    assert.ok(html.includes(k+' <strong>'+values[i]+'</strong>'),k)
  })
}
async function check(e,code,msg) {
  await e.client(e.url+'/entrada',{code})
  assert.ok((await e.client(e.url)).includes(msg),msg)
}
const e=await create(a,1,2,100)
await p('/conta',{name:'Clara',email:stamp+'@example.com',password:'demo'})
await p('/comprar/'+e.id,{cardNumber:card(1)})
const page=await p('/ingressos')
assert.ok(page.includes(e.data.name) && page.includes('pendente'))
const c1=page.match(/<code>(.+?)<\/code>/)[1]
await until(async()=>(await p('/ingressos')).includes('confirmado'), 5000, 'C1 confirmado')
const t2=await buy(e,4)
assert.equal((await e.find()).availableSeats,0)
assert.deepEqual(await api(path(e),payload(1),409),{error:'sold_out'})
assert.ok((await p('/')).includes('Ingressos esgotados'))
console.log('01–07 OK · publicação, conta, compra web e esgotamento')
await wait(45000)
assert.equal((await lookup(t2)).status,'declined')
assert.equal((await e.find()).availableSeats,1)
const t3=await buy(e,1)
await confirmed(t3)
await a(e.url,{...e.data,capacity:1},422)
await a(e.url,{...e.data,capacity:3,price:150})
const t4=await buy(e,1)
await confirmed(t4)
await panel(e,3,0,0,0,'R$ 350,00',0)
await check(e,c1,'Entrada liberada')
await check(e,c1,'Ingresso já utilizado')
await check(e,t2.code,'Ingresso não confirmado')
await check(e,'ZZZZZZZZ','Ingresso inválido para este evento')
await panel(e,3,0,1,0,'R$ 350,00',0)
assert.ok(!(await b('/gestao')).includes(e.data.name))
for(const c of [b,seed,anon]) assert.ok(!(await c(e.url,null,c===b?404:403)).includes(e.data.name))
const e2=await create(b,2,1,20)
await check(e,(await buy(e2,1)).code,'Ingresso inválido para este evento')
console.log('08–11 OK · recusa, R$ 350,00, check-in e isolamento')
const e3=await create(a,3,5,50)
await a(e3.url)
const t5=await buy(e3,3), t5at=Date.now(), t6=await buy(e3,1)
await confirmed(t6)
assert.equal((await lookup(t5)).status,'pending')
assert.ok(Date.now()-t5at < 30000, 'cancelamento antes de 30 s da compra de T5')
await a(e3.url+'/cancelar',{})
assert.equal(await e3.find(),undefined)
assert.ok(!(await anon('/')).includes(e3.data.name))
assert.deepEqual(await api(path(e3),payload(1),404),{error:'event_not_available'})
assert.equal((await lookup(t6)).status,'refunded')
assert.equal((await lookup(t5)).status,'cancelled')
await a(e3.url,e3.data,409)
await wait(Math.max(0, t5at + 45000 - Date.now()))
assert.equal((await lookup(t5)).status,'cancelled')
assert.ok((await a(e3.url)).includes('Evento cancelado'))
await panel(e3,0,0,0,0,'R$ 0,00',1)
console.log('12–14 OK · cancelamento preservado após resposta tardia')
for(const n of [4,5]){
  const ev=await create(a,n,5,10)
  const statuses=await Promise.all(Array.from({length:30},(_,i)=>api(path(ev),{...payload(1),buyerEmail:'carga'+i+'@example.com'},0)))
  assert.deepEqual(statuses.sort(),[...Array(5).fill(202),...Array(25).fill(409)])
  await until(async()=>{ await panel(ev,5,0,0,0,'R$ 50,00',0); return true }, 10000, 'painel E'+n)
  console.log('15 OK · E'+n+' 5×202 25×409, 5 confirmados')
}
for(const auth of ['', 'errada']) for(const [route,data] of [['events'],[path(e),{}],['tickets/x']]){
  assert.deepEqual(await api(route,data,401,auth),{error:'unauthorized'})
}
assert.deepEqual(await api(path(e),{...payload(1),cardNumber:'123'},422),{error:'invalid_request'})
assert.deepEqual(await api('tickets/x',undefined,404),{error:'ticket_not_found'})
console.log('16 OK · autenticação, validação e consulta')
