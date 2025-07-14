import { Outlet } from "react-router-dom";
import { PlantProvider } from "./context/PlantContext.tsx";
import "./styles/App.css";

import Navbar from "./components/Header.tsx";
import Footer from "./components/Footer.tsx";

function App() {
  return (
    <div className="flex flex-col min-h-screen">
      <header className="p-4 mb-4">
        <Navbar />
      </header>
      <main className="flex-grow mb-4">
        <PlantProvider>
          <Outlet />
        </PlantProvider>
      </main>
      <footer className="p-4 mt-auto">
        <Footer />
      </footer>
    </div>
  );
}

export default App;
