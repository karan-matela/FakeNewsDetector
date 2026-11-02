import { BrowserRouter, Link, NavLink, Route, Routes } from "react-router-dom";
import Home from "./pages/Home";
import History from "./pages/History";
import About from "./pages/About";

function App() {
  return (
    <BrowserRouter>
      <nav className="app-navbar">
        <div className="app-navbar-inner">
          <Link className="app-brand" to="/">
            Fake News Detector
          </Link>
          <div className="app-nav-links">
            <NavLink className="app-nav-link" to="/" end>
              Home
            </NavLink>
            <NavLink className="app-nav-link" to="/history">
              History
            </NavLink>
            <NavLink className="app-nav-link" to="/about">
              About
            </NavLink>
          </div>
        </div>
      </nav>

      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/history" element={<History />} />
        <Route path="/about" element={<About />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;