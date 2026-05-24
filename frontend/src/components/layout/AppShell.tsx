import { NavLink, Outlet } from "react-router-dom";
import "../../styles/layout.css";

export function AppShell() {
  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="container app-header-inner">
          <NavLink to="/" className="app-logo">
            Quiz Platform
          </NavLink>
          <nav className="app-nav" aria-label="Main navigation">
            <NavLink to="/quiz/start">Take Quiz</NavLink>
            <NavLink to="/attempts">My Attempts</NavLink>
            <NavLink to="/admin/questions">Admin</NavLink>
          </nav>
        </div>
      </header>
      <main className="app-main" id="main-content">
        <div className="container">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
