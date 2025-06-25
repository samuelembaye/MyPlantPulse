import { Outlet } from 'react-router-dom';
import './styles/App.css';

function App() {
  return (
    <div>
      {/*Add Navbar*/}
      <Outlet />
      {/*Add Footer*/}
    </div>
  );
}

export default App;