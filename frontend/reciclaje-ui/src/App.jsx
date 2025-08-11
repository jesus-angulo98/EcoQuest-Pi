import { BrowserRouter, Routes, Route, useNavigate } from "react-router-dom";
import { useEffect, useRef, useState } from "react";
import { useTelemetry } from "./useTelemetry";
import Modal from "./Modal";
import "./index.css";

function Header({ onReset, alive }) {
  return (
    <header className="header">
      <div className="brand">EcoSmart � Reciclaje</div>
      <div style={{display:"flex",gap:10,alignItems:"center"}}>
        <span className="badge"><span className="dot" style={{opacity: alive ? 1 : .3}}></span> conectado</span>
        <button className="btn" onClick={onReset}>Reiniciar</button>
      </div>
    </header>
  );
}

function Home() {
  const { data, alive, reset, API_BASE } = useTelemetry();
  const [showAsk, setShowAsk] = useState(false);
  const prevCount = useRef(null);
  const navigate = useNavigate();

  // si el conteo sube por primera vez ? preguntar
  useEffect(()=>{
    if(prevCount.current===null){ prevCount.current=data.count; return; }
    if(data.state==="ASK_QUIZ") setShowAsk(true);
    prevCount.current=data.count;
  },[data.count, data.state]);

  // si backend manda THANKS ? cerrar modales
  useEffect(()=>{ if(data.state==="THANKS"){ setShowAsk(false); } },[data.state]);

  const Welcome = (
    <section className="card" style={{marginTop:24}}>
      <h2 className="h1">�Hola, reciclador(a)! ???</h2>
      <p className="lead">
        �Juntos cuidamos el planeta! Acerca tu botella a la ranura y cuando la detectemos
        empezaremos a contar. Luego podr�s jugar un <b>mini-quiz</b> y ganar estrellas. ?
      </p>
      <div className="footer">API: {API_BASE} � Estado: <b>{data.state}</b></div>
    </section>
  );

  const Count = (
    <section className="card" style={{marginTop:24, textAlign:"center"}}>
      <div className="h1" style={{marginBottom:0}}>�Sigue reciclando! ??</div>
      <div className="counter">{data.count}</div>
      <p className="lead" style={{marginTop:8}}>botella(s) registradas</p>
      <div style={{marginTop:16, display:"flex", gap:12, justifyContent:"center", flexWrap:"wrap"}}>
        <button className="btn" onClick={()=>setShowAsk(true)}>Responder preguntas</button>
        <button className="btn ghost" onClick={reset}>Reiniciar conteo</button>
      </div>
    </section>
  );

  return (
    <div className="container">
      <Header onReset={reset} alive={alive} />
      <div className="grid">
        <div>{(data.state==="WELCOME" || data.state==="RANKINGS") ? Welcome : Count}</div>
        <div className="card" style={{minHeight:140}}>
          <b>Tip verde:</b> aplasta la botella para ahorrar espacio. ??
          <div style={{opacity:.7, marginTop:8, fontSize:12}}>
            Usa el teclado: A=S�, D=No, * borrar, # men�.
          </div>
        </div>
      </div>

      <Modal
        open={showAsk || data.state==="ASK_QUIZ"}
        onClose={()=>setShowAsk(false)}
        title="�Jugamos un mini-quiz?"
        actions={
          <>
            <button className="btn ghost" onClick={()=>setShowAsk(false)}>Despu�s (D)</button>
            <button className="btn" onClick={()=>navigate("/quiz")}>�S�! (A)</button>
          </>
        }
      >
        Responde unas preguntas y gana estrellas. �Aprender + reciclar = incre�ble! ??
        <div className="footer">Pulsa <b>A</b> en el teclado para aceptar, <b>D</b> para seguir sin quiz.</div>
      </Modal>
    </div>
  );
}

function Quiz() {
  const { data } = useTelemetry();
  const navigate = useNavigate();

  useEffect(()=>{
    // cuando backend acabe (pasa a CODE_ENTRY) ? ir a /code
    if(data.state==="CODE_ENTRY") navigate("/code");
    if(data.state==="WELCOME") navigate("/");
  },[data.state]);

  const q = data.quiz;
  return (
    <div className="container">
      <div className="card">
        <div className="h1">Mini-quiz ??</div>
        {!q ? <p className="lead">Preparando pregunta� usa teclas A/B/C/D para responder.</p> :
          <>
            <p className="lead">{q.idx} / {q.total}</p>
            <div className="card" style={{marginTop:12}}>{q.text}</div>
            <div className="grid" style={{marginTop:12}}>
              <div className="card">A) {q.A}</div>
              <div className="card">B) {q.B}</div>
              <div className="card">C) {q.C}</div>
              <div className="card">D) {q.D}</div>
            </div>
            <p className="lead" style={{marginTop:12}}>Responde con el teclado f�sico: A/B/C/D</p>
          </>
        }
      </div>
    </div>
  );
}

function CodeEntry() {
  const { data } = useTelemetry();
  const navigate = useNavigate();

  useEffect(()=>{ if(data.state==="THANKS") navigate("/thanks"); },[data.state]);

  return (
    <div className="container">
      <div className="card" style={{textAlign:"center"}}>
        <div className="h1">Ingresa tu c�digo</div>
        <p className="lead">Usa el teclado. * borra, A confirma, D cancela.</p>
        <div className="card" style={{fontSize:"clamp(24px,6vw,40px)", letterSpacing:"2px", marginTop:12}}>
          {data.code_input || "�"}
        </div>
      </div>
    </div>
  );
}

function Thanks() {
  const { data } = useTelemetry();
  const navigate = useNavigate();
  useEffect(()=>{ if(data.state==="WELCOME") navigate("/"); },[data.state]);
  return (
    <div className="container">
      <div className="card" style={{textAlign:"center"}}>
        <div className="h1">�Gracias por reciclar! ??</div>
        <p className="lead">Tus puntos se han sumado.</p>
      </div>
    </div>
  );
}

function Rankings() {
  const [rows, setRows] = useState({students:[],classrooms:[]});
  const { API_BASE, data } = useTelemetry();
  const navigate = useNavigate();

  useEffect(()=>{
    fetch(`${API_BASE}/api/rankings`).then(r=>r.json()).then(setRows);
  },[API_BASE]);

  useEffect(()=>{ if(data.state!=="RANKINGS") navigate("/"); },[data.state]);

  return (
    <div className="container">
      <div className="grid">
        <div className="card">
          <div className="h1">Top estudiantes</div>
          <ol>
            {rows.students.map((s,i)=>(
              <li key={i}>{i+1}. {s.full_name} <small>({s.classroom})</small> � {s.points_total} pts</li>
            ))}
          </ol>
        </div>
        <div className="card">
          <div className="h1">Top salones</div>
          <ol>
            {rows.classrooms.map((c,i)=>(
              <li key={i}>{i+1}. {c.name} � {c.points_total} pts</li>
            ))}
          </ol>
        </div>
      </div>
      <div className="footer">Se cierra solo tras 60s sin interacci�n.</div>
    </div>
  );
}

export default function App(){
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home/>}/>
        <Route path="/quiz" element={<Quiz/>}/>
        <Route path="/code" element={<CodeEntry/>}/>
        <Route path="/thanks" element={<Thanks/>}/>
        <Route path="/rankings" element={<Rankings/>}/>
      </Routes>
    </BrowserRouter>
  );
}