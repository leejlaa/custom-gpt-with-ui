import { useState, useRef } from "react";

export default function Home() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [transcript, setTranscript] = useState("");

  // Metadata states
  const [caseId, setCaseId] = useState("");
  const [clientName, setClientName] = useState("");
  const [role, setRole] = useState("Suspect");

  const [isRecording, setIsRecording] = useState(false);
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);

  // --- Ask GPT with text input ---
  const ask = async () => {
    const res = await fetch("http://localhost:8000/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await res.json();
    setAnswer(data.answer);
  };

  // --- Start recording ---
  const startRecording = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorderRef.current = new MediaRecorder(stream);
    chunksRef.current = [];

    mediaRecorderRef.current.ondataavailable = (e) => {
      if (e.data.size > 0) chunksRef.current.push(e.data);
    };

    mediaRecorderRef.current.onstop = async () => {
      const blob = new Blob(chunksRef.current, { type: "audio/webm" });

      const formData = new FormData();
      formData.append("file", blob, "recording.webm");
      formData.append("case_id", caseId || "CASE_UNKNOWN");
      formData.append("client_name", clientName || "Unknown Client");
      formData.append("role", role);

      const res = await fetch("http://localhost:8000/transcribe", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();
      setTranscript(data.full_text || "");
      setAnswer("Transcript processed ✅ — You can now ask questions.");
    };

    mediaRecorderRef.current.start();
    setIsRecording(true);
  };

  // --- Stop recording ---
  const stopRecording = () => {
    if (mediaRecorderRef.current) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  return (
    <main style={{ padding: 20, fontFamily: "sans-serif" }}>
      <h1>Police Interview Assistant 🎤</h1>

      {/* --- Metadata form --- */}
      <section style={{ marginBottom: 30 }}>
        <h2>Case Metadata</h2>
        <input
          type="text"
          placeholder="Case ID"
          value={caseId}
          onChange={(e) => setCaseId(e.target.value)}
          style={{ marginBottom: 10, display: "block", width: "100%" }}
        />
        <input
          type="text"
          placeholder="Client Name"
          value={clientName}
          onChange={(e) => setClientName(e.target.value)}
          style={{ marginBottom: 10, display: "block", width: "100%" }}
        />
        <select
          value={role}
          onChange={(e) => setRole(e.target.value)}
          style={{ marginBottom: 10, display: "block" }}
        >
          <option value="Suspect">Suspect</option>
          <option value="Witness">Witness</option>
          <option value="Officer">Officer</option>
        </select>
      </section>

      {/* --- Text Q&A --- */}
      <section style={{ marginBottom: 30 }}>
        <h2>Ask by Text</h2>
        <textarea
          rows="3"
          style={{ width: "100%", marginBottom: 10 }}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Type a question (e.g., Summarize the interviews)"
        />
        <br />
        <button onClick={ask}>Send</button>
      </section>

      {/* --- Voice Recording --- */}
      <section style={{ marginBottom: 30 }}>
        <h2>Ask by Voice</h2>
        {!isRecording ? (
          <button onClick={startRecording}>🎤 Start Recording</button>
        ) : (
          <button
            onClick={stopRecording}
            style={{ background: "red", color: "white" }}
          >
            ⏹ Stop Recording
          </button>
        )}
        <p>
          <strong>Transcript:</strong>
        </p>
        <pre
          style={{
            background: "#f9f9f9",
            padding: 10,
            border: "1px solid #ddd",
            whiteSpace: "pre-wrap",
          }}
        >
          {transcript}
        </pre>
      </section>

      {/* --- Answer --- */}
      <section>
        <h2>Answer</h2>
        <div
          style={{
            border: "1px solid #ddd",
            padding: 10,
            minHeight: 50,
            whiteSpace: "pre-wrap",
          }}
        >
          {answer}
        </div>
      </section>
    </main>
  );
}
