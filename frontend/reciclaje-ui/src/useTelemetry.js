import { useEffect, useRef, useState } from "react";
const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

export function useTelemetry() {
  const [data, setData] = useState({ state:"WELCOME", count:0, last_key:null, code_input:"", ts:0, idle_ms:0 });
  const [alive, setAlive] = useState(false);
  const lastBeat = useRef(Date.now());

  useEffect(()=>{
    const es = new EventSource(`${API_BASE}/api/stream`);
    es.onmessage = (e)=>{
      try{
        const d = JSON.parse(e.data);
        setData(d); lastBeat.current = Date.now(); setAlive(true);
      }catch{}
    };
    es.onerror = ()=> setAlive(false);
    const id = setInterval(()=>{ if(Date.now()-lastBeat.current>3000) setAlive(false); },1000);
    return ()=>{ clearInterval(id); es.close(); };
  },[]);

  const reset = async()=>{ await fetch(`${API_BASE}/api/reset`, {method:"POST"}); };

  return { data, alive, reset, API_BASE };
}
