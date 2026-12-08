import React, { useEffect, useState, useRef } from 'react';
import { NavLink, useNavigate, useLocation } from 'react-router-dom';
import logoVigiaa from '/logos/logo.svg';
import './NavBar.css';

const NavBar = () => {
  const [showModal, setShowModal] = useState(false);
  const [showMenu, setShowMenu] = useState(false);
  const [isLogged, setIsLogged] = useState(false);
  const [municipios, setMunicipios] = useState([]);
  const [municipioAtivo, setMunicipioAtivo] = useState(null);
  const [menuPos, setMenuPos] = useState({ top: 60, left: 0 });

  const modalRef = useRef(null);
  const navigate = useNavigate();
  const location = useLocation();

  const toggleModal = () => {
    if (!showModal && modalRef.current) {
      const rect = modalRef.current.getBoundingClientRect();
      setMenuPos({
        top: rect.bottom + 12,
        left: rect.left + rect.width / 2,
      });
    }
    setShowModal((prev) => !prev);
  };

  const toggleMenu = () => setShowMenu((prev) => !prev);

  // Fecha dropdown ao clicar fora
  useEffect(() => {
    function handleClickOutside(event) {
      if (modalRef.current && !modalRef.current.contains(event.target)) {
        setShowModal(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Checa login e busca municípios permitidos em /api/casos/me/
  useEffect(() => {
    const token = localStorage.getItem('access') || localStorage.getItem('token');
    if (!token) {
      setIsLogged(false);
      setMunicipios([]);
      setMunicipioAtivo(null);
      localStorage.removeItem('municipio_ativo');
      return;
    }

    setIsLogged(true);

    fetch('/api/casos/me/', {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })
      .then((res) => {
        if (!res.ok) throw new Error('Não autenticado');
        return res.json();
      })
      .then((data) => {
        const lista = data.municipios || [];
        setMunicipios(lista);

        if (lista.length > 0) {
          const salvo = JSON.parse(localStorage.getItem('municipio_ativo') || 'null');
          const valido = lista.find((m) => m.id === salvo?.id) || lista[0];
          setMunicipioAtivo(valido);
          localStorage.setItem('municipio_ativo', JSON.stringify(valido));
          window.dispatchEvent(new CustomEvent('municipioAlterado', { detail: valido }));
        }
      })
      .catch(() => {
        setMunicipios([]);
      });
  }, [location.pathname]);

  const handleTrocaMunicipio = (e) => {
    const idSelecionado = Number(e.target.value);
    const selecionado = municipios.find((m) => m.id === idSelecionado);
    if (!selecionado) return;

    setMunicipioAtivo(selecionado);
    localStorage.setItem('municipio_ativo', JSON.stringify(selecionado));
    window.dispatchEvent(new CustomEvent('municipioAlterado', { detail: selecionado }));
  };

  // Função de logout
  const handleLogout = async () => {
    localStorage.removeItem('access');
    localStorage.removeItem('refresh');
    localStorage.removeItem('token');
    localStorage.removeItem('municipio_ativo');
    sessionStorage.clear();

    try {
      await fetch('/api/casos/logout/', {
        method: 'POST',
        credentials: 'include',
      });
    } catch (e) {
      // Ignora erro
    }

    setIsLogged(false);
    setMunicipios([]);
    setMunicipioAtivo(null);
    setShowMenu(false);
    navigate('/');
  };

  return (
    <div className="navbar">
      <div className="NavTitle">
        <NavLink to="/" className="logo">
          <img
            src={logoVigiaa}
            alt="Logo VigiAA"
            className="logoNav"
          />
        </NavLink>
      </div>

      <button
        className="hamburger-menu"
        onClick={toggleMenu}
        aria-label={showMenu ? 'Fechar Menu' : 'Abrir Menu'}
      >
        {showMenu ? '✕' : '☰'}
      </button>

      <div className={`NavButtons ${showMenu ? 'show' : ''}`}>
        <NavLink
          to="/"
          className={({ isActive }) => (isActive ? 'active' : '')}
          onClick={() => setShowMenu(false)}
        >
          Home
        </NavLink>

        <NavLink
          to="/Participantes"
          className={({ isActive }) => (isActive ? 'active' : '')}
          onClick={() => setShowMenu(false)}
        >
          Participantes
        </NavLink>

        <NavLink
          to={isLogged ? '/UploadPlanilhas' : '/Login'}
          className={({ isActive }) => (isActive ? 'active' : '')}
          onClick={() => setShowMenu(false)}
        >
          Importar dados
        </NavLink>

        <div ref={modalRef} style={{ position: 'relative' }}>
          <button
            type="button"
            className="projetosBtn"
            onClick={toggleModal}
          >
            Projetos
          </button>

          {showModal && (
            <div
              className="projetosModal"
              style={{ top: `${menuPos.top}px`, left: `${menuPos.left}px` }}
            >
              <NavLink
                to="/Sobre"
                onClick={() => {
                  setShowModal(false);
                  setShowMenu(false);
                }}
              >
                VigiAA
              </NavLink>
              <NavLink
                to="/SobreApp"
                onClick={() => {
                  setShowModal(false);
                  setShowMenu(false);
                }}
              >
                VigiAA App
              </NavLink>
              <NavLink
                to="/Educação"
                onClick={() => {
                  setShowModal(false);
                  setShowMenu(false);
                }}
              >
                Educação
              </NavLink>
              <NavLink
                to="/Estação-meteorologica"
                onClick={() => {
                  setShowModal(false);
                  setShowMenu(false);
                }}
              >
                Estação Meteorológica
              </NavLink>
            </div>
          )}
        </div>

        <NavLink
          to="/Noticias"
          className={({ isActive }) => (isActive ? 'active' : '')}
          onClick={() => setShowMenu(false)}
        >
          Notícias
        </NavLink>

        <NavLink
          to="/Publicações"
          className={({ isActive }) => (isActive ? 'active' : '')}
          onClick={() => setShowMenu(false)}
        >
          Publicações
        </NavLink>

        {isLogged && municipios.length > 0 && (
          <select
            value={municipioAtivo?.id || ''}
            onChange={handleTrocaMunicipio}
            disabled={municipios.length === 1}
            aria-label="Selecionar município"
            style={{
              backgroundColor: 'rgba(255, 255, 255, 0.12)',
              color: '#fff',
              border: '1px solid rgba(255, 255, 255, 0.3)',
              borderRadius: '6px',
              padding: '6px 10px',
              fontSize: '0.9rem',
              cursor: municipios.length > 1 ? 'pointer' : 'default',
            }}
          >
            {municipios.map((m) => (
              <option key={m.id} value={m.id} style={{ color: '#111' }}>
                {m.nome}
              </option>
            ))}
          </select>
        )}

        {isLogged && (
          <button
            type="button"
            className="projetosBtn"
            onClick={handleLogout}
            style={{ color: '#ff7878' }}
          >
            Sair
          </button>
        )}
      </div>
    </div>
  );
};

export default NavBar;