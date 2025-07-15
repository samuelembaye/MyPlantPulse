import { Outlet } from "react-router-dom";
import AuthProvider from "./context/AuthContext.tsx";
import { PlantDataProvider } from "./context/PlantDataContext.tsx";
import "./styles/App.css";

import Navbar from "./components/Header.tsx";
import Footer from "./components/Footer.tsx";

function App() {
  return (
    <AuthProvider>
      <div className="flex flex-col min-h-screen">
        <header className="p-4 mb-4">
          <Navbar />
        </header>
        <main className="flex-grow mb-4">
          <PlantDataProvider>
            <Outlet />
          </PlantDataProvider>
        </main>
        <footer className="p-4 mt-auto">
          <Footer />
        </footer>
      </div>
    </AuthProvider>
  );
}

export default App;
