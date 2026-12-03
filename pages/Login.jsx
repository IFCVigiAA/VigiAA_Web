import { useState } from "react";
import "./Login.css";
import { FiArrowLeft } from "react-icons/fi";
import { useNavigate, useSearchParams } from 'react-router-dom';

export default function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const nextUrl = searchParams.get('next') || '/UploadPlanilhas';

  async function handleLogin(e) {
    e.preventDefault();
    setError("");

    try {
      const response = await fetch("/api/token/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ username, password })
      });

      if (!response.ok) {
        throw new Error("Credenciais inválidas");
      }

      const data = await response.json();
      localStorage.setItem("access", data.access);
      localStorage.setItem("refresh", data.refresh);

      navigate(nextUrl, { replace: true });
    } catch (err) {
      setError("Usuário ou senha incorretos");
    }
  }

  return (
    <div className="login-container">
      {/* Botão flutuante no canto superior esquerdo */}
      <button className="voltarBtn" onClick={() => window.history.back()}>
        <FiArrowLeft size={28} className="setaVoltar"/>
      </button>

      <form className="login-box" onSubmit={handleLogin}>
        <h2>Login Vigiaa</h2>

        <input
          type="text"
          placeholder="Usuário"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          required
        />

        <input
          type="password"
          placeholder="Senha"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />

        {error && <span className="error">{error}</span>}

        <button type="submit">Entrar</button>
      </form>
    </div>
  );
}