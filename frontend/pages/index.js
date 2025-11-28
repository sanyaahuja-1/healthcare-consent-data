import {useState} from 'react';
export default function Home(){
  const [msg,setMsg]=useState('');
  return (
    <div style={{maxWidth:800, margin:'40px auto', fontFamily:'system-ui'}}>
      <h1>Consent Demo</h1>
      <p>Use the forms below to grant, check, and revoke consents (backend at /api/v1).</p>
      <section style={{marginTop:24}}>
        <GrantForm setMsg={setMsg}/>
      </section>
      <section style={{marginTop:24}}>
        <CheckForm setMsg={setMsg}/>
      </section>
      <section style={{marginTop:24}}>
        <RevokeForm setMsg={setMsg}/>
      </section>
      <pre style={{background:'#f6f8fa', padding:12}}>{msg}</pre>
    </div>
  )
}

function GrantForm({setMsg}){
  const [form,setForm]=useState({
    granter_user_id:'11111111-1111-1111-1111-111111111111',
    grantee_id:'org:research:acme',
    subject_patient_id:'22222222-2222-2222-2222-222222222222',
    resource_type:'record',
    resource_id:null,
    purpose:'research',
    attributes:['lab_results','diagnosis'],
    allowed_actions:['read'],
    start_ts:new Date().toISOString(),
    end_ts:new Date(new Date().setFullYear(new Date().getFullYear()+1)).toISOString()
  })
  async function submit(e){
    e.preventDefault();
    const res = await fetch('/api/consents', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(form)});
    const data = await res.json();
    setMsg(JSON.stringify(data,null,2));
  }
  return <form onSubmit={submit}>
    <h3>Grant Consent</h3>
    <button type="submit">Grant</button>
  </form>
}

function CheckForm({setMsg}){
  const [token,setToken]=useState('');
  async function submit(e){
    e.preventDefault();
    const body = {
      requester_id:'org:research:acme',
      subject_id:'22222222-2222-2222-2222-222222222222',
      resource:'record:lab_report:1234',
      action:'read',
      purpose:'research',
      attributes:['lab_results'],
      consent_token: token || undefined
    };
    const res = await fetch('/api/consents/check', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
    const data = await res.json();
    setMsg(JSON.stringify(data,null,2));
  }
  return <form onSubmit={submit}>
    <h3>Check Consent</h3>
    <textarea placeholder="Paste consent token (optional)" onChange={e=>setToken(e.target.value)} style={{width:'100%', height:80}}/>
    <button type="submit">Check</button>
  </form>
}

function RevokeForm({setMsg}){
  const [id,setId]=useState('');
  async function submit(e){
    e.preventDefault();
    if(!id){ setMsg('enter consent id'); return;}
    const res = await fetch('/api/consents/'+id+'/revoke', {method:'POST'});
    const data = await res.json();
    setMsg(JSON.stringify(data,null,2));
  }
  return <form onSubmit={submit}>
    <h3>Revoke Consent</h3>
    <input placeholder="Consent ID" value={id} onChange={e=>setId(e.target.value)} style={{width:'100%'}}/>
    <button type="submit">Revoke</button>
  </form>
}
